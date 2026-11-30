import datetime as dt
import subprocess
import sys
from pathlib import Path

import pytest

from app import launcher


def test_run_application_executes_loaded_main_without_crash_log(tmp_path):
    calls = []

    launcher.run_application(
        load_main=lambda: lambda: calls.append("main"),
        crash_log_directory=tmp_path,
    )

    assert calls == ["main"]
    assert list(tmp_path.iterdir()) == []


def test_run_application_writes_startup_crash_log_and_exits_nonzero(tmp_path):
    def failing_main():
        raise ImportError("QtCore DLL load failed")

    with pytest.raises(SystemExit) as exit_info:
        launcher.run_application(
            load_main=lambda: failing_main,
            crash_log_directory=tmp_path,
        )

    assert exit_info.value.code == 1
    crash_log = next(tmp_path.glob("crash-*.log"))
    contents = crash_log.read_text(encoding="utf-8")
    assert "Akihabarai Score startup crash" in contents
    assert "ImportError: QtCore DLL load failed" in contents


def test_run_application_preserves_normal_system_exit(tmp_path):
    def normal_exit():
        raise SystemExit(0)

    with pytest.raises(SystemExit) as exit_info:
        launcher.run_application(
            load_main=lambda: normal_exit,
            crash_log_directory=tmp_path,
        )

    assert exit_info.value.code == 0
    assert list(tmp_path.iterdir()) == []


def test_startup_crash_log_has_deterministic_name_and_diagnostics(tmp_path):
    error = RuntimeError("startup failed")

    path = launcher.write_startup_crash_log(
        error,
        log_directory=tmp_path,
        now_func=lambda: dt.datetime(2026, 9, 28, 12, 34, 56),
    )

    assert path == tmp_path / "crash-2026-09-28_12-34-56.log"
    contents = path.read_text(encoding="utf-8")
    assert "timestamp: 2026-09-28T12:34:56" in contents
    assert "application_version: " in contents
    assert "phase: run_application" in contents
    assert "architecture: " in contents
    assert "executable: " in contents
    assert "working_directory: " in contents
    assert "failure_kind: python_exception" in contents
    assert "build_commit: " in contents
    assert "process_id: " in contents


def test_startup_watchdog_is_opt_in_and_cancelled(monkeypatch, tmp_path):
    events = []
    monkeypatch.setattr(launcher.faulthandler, "is_enabled", lambda: False)
    monkeypatch.setattr(launcher.faulthandler, "enable", lambda **kwargs: None)
    monkeypatch.setattr(launcher.faulthandler, "dump_traceback_later", lambda seconds, **kw: events.append(seconds))
    monkeypatch.setattr(launcher.faulthandler, "cancel_dump_traceback_later", lambda: events.append("cancel"))
    monkeypatch.setenv("AKIHABARAI_STARTUP_WATCHDOG_SECONDS", "2.5")
    guard = launcher.enable_fatal_fault_log(log_directory=tmp_path)
    assert guard.startup_watchdog_armed
    guard.close(remove_if_clean=True)
    assert events == [2.5, "cancel"]


def test_slow_startup_workflow_writes_stack_without_crashing(tmp_path):
    script = (
        "import os,time; from pathlib import Path; "
        "os.environ['AKIHABARAI_STARTUP_WATCHDOG_SECONDS']='0.1'; "
        "from app.launcher import enable_fatal_fault_log; "
        f"guard=enable_fatal_fault_log(log_directory=Path({str(tmp_path)!r})); "
        "time.sleep(0.3); guard.close(remove_if_clean=True)"
    )
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, timeout=10)
    assert result.returncode == 0
    evidence = next(tmp_path.glob("diagnostic-buffer-*.tmp")).read_text(errors="replace")
    assert "Timeout" in evidence
    assert "<string>" in evidence
    assert not list(tmp_path.glob("crash-*.log"))


def test_fatal_fault_log_is_removed_after_clean_shutdown(monkeypatch, tmp_path):
    observed = {}
    monkeypatch.setattr(launcher.faulthandler, "is_enabled", lambda: False)
    monkeypatch.setattr(launcher.faulthandler, "enable", lambda **kwargs: None)
    monkeypatch.setattr(launcher.faulthandler, "disable", lambda: None)

    def inspect_active_diagnostics():
        buffers = list(tmp_path.glob("diagnostic-buffer-*.tmp"))
        observed["count"] = len(buffers)
        observed["contents"] = buffers[0].read_text(encoding="utf-8")
        observed["fatal_files"] = list(tmp_path.glob("fatal-*"))

    launcher.run_application(
        load_main=lambda: inspect_active_diagnostics,
        crash_log_directory=tmp_path,
    )

    assert observed["count"] == 1
    assert observed["fatal_files"] == []
    assert "Akihabarai Score armed fault diagnostics" in observed["contents"]
    assert "diagnostic_state: armed" in observed["contents"]
    assert "failure_kind: native_fatal_fault" not in observed["contents"]
    assert list(tmp_path.glob("diagnostic-buffer-*.tmp")) == []
    assert list(tmp_path.glob("fatal-*.log")) == []


def test_native_fatal_fault_is_captured_in_isolated_child_process(tmp_path):
    root = Path(__file__).parents[1]
    script = (
        "from pathlib import Path; "
        "from app.launcher import enable_fatal_fault_log; "
        "import faulthandler, sys; "
        "guard = enable_fatal_fault_log(log_directory=Path(sys.argv[1])); "
        "assert guard is not None; "
        "faulthandler._sigsegv()"
    )

    result = subprocess.run(
        [sys.executable, "-c", script, str(tmp_path)],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )

    assert result.returncode != 0
    fatal_log = next(tmp_path.glob("diagnostic-buffer-*.tmp"))
    contents = fatal_log.read_text(encoding="utf-8", errors="replace")
    assert "Akihabarai Score armed fault diagnostics" in contents
    assert "application_version: " in contents
    assert "phase: launcher" in contents
    assert "diagnostic_state: armed" in contents
    assert "Fatal Python error" in contents
    if sys.platform.startswith("linux"):
        assert "linux_core_limit_soft: " in contents
        assert "linux_core_pattern: " in contents


@pytest.mark.skipif(sys.platform != "win32", reason="Windows minidump workflow")
def test_windows_native_fatal_fault_creates_minidump_in_isolated_process(tmp_path):
    script = (
        "from pathlib import Path; "
        "from app.launcher import enable_fatal_fault_log; "
        "import ctypes, sys, time; "
        "guard=enable_fatal_fault_log(log_directory=Path(sys.argv[1])); "
        "kernel32=ctypes.WinDLL('kernel32'); "
        "kernel32.CreateThread.restype=ctypes.c_void_p; "
        "kernel32.CreateThread(None,0,None,None,0,None); "
        "time.sleep(5)"
    )

    result = launcher.supervise_windows_process(
        [sys.executable, "-c", script, str(tmp_path)],
        dump_path=tmp_path / "native-test.dmp",
    )

    assert result.returncode != 0
    assert result.exception_code == 0xC0000005
    dump = result.dump_path
    assert dump is not None
    assert dump.stat().st_size > 0
    assert next(tmp_path.glob("diagnostic-buffer-*.tmp")).stat().st_size > 0


@pytest.mark.skipif(sys.platform != "win32", reason="Windows process-tree debugging")
def test_windows_supervisor_captures_delegated_crash_and_preserves_root_exit(tmp_path):
    crash_script = (
        "import ctypes,time; k=ctypes.WinDLL('kernel32'); "
        "k.CreateThread.restype=ctypes.c_void_p; "
        "k.CreateThread(None,0,None,None,0,None); time.sleep(5)"
    )
    # The root waits for a healthy sibling and a crashing delegated process,
    # then exits with its own code. Neither child's exit may end supervision.
    parent_script = (
        "import subprocess,sys; "
        "subprocess.run([sys.executable,'-c','pass'],check=True); "
        f"subprocess.run([sys.executable,'-c',{crash_script!r}]); "
        "sys.exit(17)"
    )
    result = launcher.supervise_windows_process(
        [sys.executable, "-c", parent_script],
        dump_path=tmp_path / "delegated.dmp",
    )
    assert result.returncode == 17
    assert result.exception_code == 0xC0000005
    assert result.dump_path == tmp_path / "delegated.dmp"
    assert result.dump_path.stat().st_size > 0


@pytest.mark.skipif(sys.platform != "win32", reason="Windows process-tree debugging")
def test_windows_supervisor_clean_delegation_does_not_create_dump(tmp_path):
    result = launcher.supervise_windows_process(
        [sys.executable, "-c",
         "import subprocess,sys; subprocess.run([sys.executable,'-c','pass'],check=True)"],
        dump_path=tmp_path / "unexpected.dmp",
    )
    assert result.returncode == 0
    assert result.exception_code is None
    assert result.dump_path is None
    assert not (tmp_path / "unexpected.dmp").exists()
