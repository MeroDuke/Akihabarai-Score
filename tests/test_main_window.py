import importlib
from types import SimpleNamespace

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPixmap
from PyQt6.QtWidgets import QApplication, QLabel, QMessageBox

import app.main as main_module
import app.services.result_recompute_service as result_recompute_service
import app.services.tier_clear_service as tier_clear_service
import app.services.tier_image_export_service as tier_image_export_service
from app.core.models import (
    AnimeSearchResult,
    ScoredDimension,
    ScoringInput,
    ScoringResult,
    ScoringSummary,
)
from app.config.profiles_config import load_profiles_config
from app.services.selection_id_service import current_identifier
from app.services.user_preferences_service import JsonPreferenceStore


@pytest.fixture
def valid_profiles_config():
    dimensions = [
        "Story",
        "Characters",
        "World",
        "Visuals",
        "Music",
        "Pacing",
        "Emotion",
        "Originality",
    ]
    profiles = {
        "Balanced": [1.0] * 8,
        "Story-heavy": [1.2, 1.0, 1.0, 0.8, 0.8, 1.0, 1.0, 1.0],
        "Visual-heavy": [0.8, 0.9, 0.9, 1.3, 1.1, 0.9, 0.9, 1.0],
    }
    tier_thresholds = {
        "S": 9.0,
        "A": 8.0,
        "B": 7.0,
        "C": 6.0,
        "D": 5.0,
    }
    return dimensions, profiles, tier_thresholds, None


@pytest.fixture
def valid_ui_config():
    return {"dummy": True}, None


@pytest.fixture(autouse=True)
def disable_real_update_check(monkeypatch):
    monkeypatch.setattr(
        main_module,
        "check_for_update",
        lambda version: SimpleNamespace(
            ok=True,
            update_available=False,
            local_version="v0.14.1",
            latest_version="v0.14.1",
            error="",
        ),
    )


def _make_window(monkeypatch, qtbot, profiles_cfg, ui_cfg, **window_kwargs):
    monkeypatch.setattr(main_module, "load_profiles_config", lambda: profiles_cfg)
    monkeypatch.setattr(main_module, "load_ui_config", lambda: ui_cfg)
    monkeypatch.setattr(main_module, "log_info", lambda *args, **kwargs: None)
    monkeypatch.setattr(main_module, "log_warning", lambda *args, **kwargs: None)
    monkeypatch.setattr(main_module, "log_debug", lambda *args, **kwargs: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *args, **kwargs: None)

    window = main_module.MainWindow(**window_kwargs)
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)
    return window


def _click_combo_identifier(qtbot, combo, identifier: str) -> None:
    """Choose a combo item through its popup like an end user would."""
    index = combo.findData(identifier)
    assert index >= 0, f"Missing combo identifier: {identifier}"

    combo.showPopup()
    view = combo.view()
    qtbot.waitUntil(view.isVisible)
    item_rect = view.visualRect(view.model().index(index, 0))
    qtbot.mouseClick(
        view.viewport(),
        Qt.MouseButton.LeftButton,
        pos=item_rect.center(),
    )
    qtbot.waitUntil(lambda: current_identifier(combo) == identifier)


def test_result_table_resize_language_and_details_copy_workflow(monkeypatch, qtbot):
    ui_config = {"features": {"anilist_enabled": False}}
    window = _make_window(
        monkeypatch, qtbot, load_profiles_config(), (ui_config, None)
    )
    qtbot.keyClicks(window.title_edit, "Layout regression")
    spin = window.spin_widgets[0]
    spin.setFocus()
    qtbot.keyClick(spin, Qt.Key.Key_Up)
    qtbot.keyClick(spin, Qt.Key.Key_Tab)
    qtbot.waitUntil(lambda: window.table.item(0, 1).text() == "5.1")

    for width, height in [(1600, 700), (1400, 600), (1800, 950)]:
        window.setFixedSize(width, height)
        for _ in range(2):
            qtbot.mouseClick(window.language_btn, Qt.MouseButton.LeftButton)
            QApplication.processEvents()
            panel = window.result_panel
            assert panel.table.geometry().bottom() < panel.copy_btn.geometry().top()
            assert panel.copy_btn.geometry().bottom() < panel.height()
            if panel.table.verticalScrollBar().maximum() == 0:
                assert panel.table.viewport().height() == sum(
                    panel.table.rowHeight(row) for row in range(8)
                )
            panel.table.scrollToBottom()
            QApplication.processEvents()
            last_cell = panel.table.visualItemRect(panel.table.item(7, 0))
            assert last_cell.top() >= 0
            assert last_cell.bottom() < panel.table.viewport().height()

            QApplication.clipboard().clear()
            copy_label = window.copy_btn.text()
            qtbot.mouseClick(window.copy_btn, Qt.MouseButton.LeftButton)
            copied = QApplication.clipboard().text()
            assert "Layout regression" in copied
            assert "5.1" in copied
            # Let the real transient feedback finish before destroying its button.
            qtbot.waitUntil(lambda: window.copy_btn.text() == copy_label)


def test_result_geometry_returns_to_initial_after_long_title_and_reset(monkeypatch, qtbot):
    window = _make_window(
        monkeypatch, qtbot, load_profiles_config(),
        ({"features": {"anilist_enabled": False}}, None),
    )
    window.setFixedSize(1600, 900)
    qtbot.wait(50)
    initial_height = window.result_card.height()
    initial_table_top = window.table.geometry().top()
    initial_table_bottom = window.table.geometry().bottom()
    initial_copy_top = window.copy_btn.geometry().top()
    initial_image_copy_top = window.copy_img_btn.geometry().top()
    qtbot.keyClicks(window.title_edit, "Sekai Saikyou no Majo, Hajimemashita")
    qtbot.wait(50)
    assert window.table.geometry().top() == initial_table_top
    assert window.table.geometry().bottom() == initial_table_bottom
    assert window.copy_btn.geometry().top() == initial_copy_top
    assert window.copy_img_btn.geometry().top() == initial_image_copy_top
    assert (
        window.table.geometry().top() - window.copy_img_btn.geometry().bottom() - 1
        == window.result_panel.layout().spacing()
    )
    window.title_edit.selectAll()
    qtbot.keyClick(window.title_edit, Qt.Key.Key_Backspace)
    qtbot.mouseClick(window.reset_btn, Qt.MouseButton.LeftButton)
    qtbot.wait(50)
    assert window.result_card.height() == initial_height
    assert window.table.geometry().top() == initial_table_top
    assert window.copy_img_btn.geometry().top() == initial_image_copy_top
    for _ in range(3):
        qtbot.mouseClick(window.language_btn, Qt.MouseButton.LeftButton)
        qtbot.mouseClick(window.language_btn, Qt.MouseButton.LeftButton)
        qtbot.wait(20)
        assert window.result_card.height() == initial_height
        assert window.table.geometry().top() == initial_table_top
        assert window.copy_img_btn.geometry().top() == initial_image_copy_top


def test_main_window_builds_with_valid_config(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert window.windowTitle()
    assert len(window.states) == 8
    assert len(window.slider_widgets) == 8
    assert len(window.spin_widgets) == 8
    assert len(window.profile_combos) == 3
    assert len(window.weight_spins) == 3
    assert window.states is window.application_state.dimension_states
    assert (
        window.profile_selection_memory
        is window.application_state.profile_selection_memory
    )
    assert window.app_mode_state is window.application_state.app_mode
    assert window.tier_card_edit_state is window.application_state.tier_card_edit
    assert window.top_inputs_panel.title_label.text() == "Anime / szezon cím:"
    assert window.title_edit.placeholderText() == "pl. Re:Zero S3"
    assert window.top_inputs_panel.mix_label.text() == "Profil-mix mód:"
    assert window.mix_combo.count() > 0
    assert window.profile_mix_panel.title() == "Profil konfiguráció"
    profile_mix_layout = window.profile_mix_panel.layout()
    assert profile_mix_layout.itemAtPosition(0, 1).widget().text() == "Profil"
    assert profile_mix_layout.itemAtPosition(0, 3).widget().text() == "Súly (0-100)"
    assert [
        label.text()
        for label in window.profile_mix_panel.profile_labels
    ] == ["Profil 1:", "Profil 2:", "Profil 3:"]
    assert window.dimensions_panel.title() == "Dimenziók"
    assert window.dimensions_panel.header_name.text() == "Dimenzió"
    assert window.dimensions_panel.header_value.text() == "Pont (1-10)"
    assert window.version_btn.text().startswith("Verzió: v")
    assert window.mode_btn.text() == "Mód: Adatvezérelt"
    assert window.mode_btn.toolTip() == "Váltás Szabadkezes módra"
    assert window.reset_btn.text() == "Alaphelyzet (5.0)"
    assert window.add_tier_btn.text() == "Hozzáadás Tier listához"
    assert window.table.columnCount() == 4
    assert window.right_box.title() == "Eredmény"
    assert window.copy_img_btn.text() == "Eredmény képként másolása"
    assert [
        window.table.horizontalHeaderItem(column).text()
        for column in range(window.table.columnCount())
    ] == ["Dimenzió", "Pont", "Relevancia", "Hozzájárulás"]
    assert window.copy_btn.text() == "Részletes adatok másolása vágólapra"
    assert window.tier_box.title() == "Tier lista"
    assert window.flip_all_tier_cards_btn.text() == "Összes kártya megfordítása"
    assert window.clear_all_tier_cards_btn.text() == "Minden kártya törlése"
    assert window.copy_tier_btn.text() == "Tier lista képként másolása"


def test_mode_button_toggles_label_and_reset_preserves_current_mode(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)

    assert window.current_mode == "freehand"
    assert window.mode_btn.text() == "Mód: Szabadkezes"
    assert window.mode_btn.toolTip() == "Váltás Adatvezérelt módra"
    assert window.title_edit.isEnabled() is True
    assert window.title_mode_btn.isEnabled() is True
    assert window.mix_combo.isEnabled() is False
    assert window.profile_mix_panel.isEnabled() is False
    assert window.dimensions_panel.isEnabled() is False
    assert window.add_tier_btn.isEnabled() is False
    assert window.copy_img_btn.isEnabled() is False
    assert window.copy_btn.isEnabled() is False
    assert window.result_panel.isHidden() is True
    assert [window.main_layout.stretch(index) for index in range(3)] == [4, 0, 5]

    window.title_edit.setText("Frieren")

    assert window.add_tier_btn.isEnabled() is True

    qtbot.mouseClick(window.reset_btn, Qt.MouseButton.LeftButton)

    assert window.current_mode == "freehand"
    assert window.mode_btn.text() == "Mód: Szabadkezes"

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)

    assert window.current_mode == "scored"
    assert window.mode_btn.text() == "Mód: Adatvezérelt"
    assert window.mix_combo.isEnabled() is True
    assert window.profile_mix_panel.isEnabled() is True
    assert window.dimensions_panel.isEnabled() is True
    assert window.copy_img_btn.isEnabled() is True
    assert window.copy_btn.isEnabled() is True
    assert window.result_panel.isHidden() is False
    assert [window.main_layout.stretch(index) for index in range(3)] == [4, 2, 3]


def test_freehand_add_creates_scoreless_manual_card_in_c_tier(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)
    window.title_edit.setText("Frieren")

    preview = window.tier_board.current_entry
    assert preview is not None
    assert preview.is_preview is True
    assert preview.is_manual is True
    assert preview.score is None
    assert window.tier_board.current_tier == "C"

    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)

    assert window.tier_board.saved_entry_count() == 1
    entry = window.tier_board.saved_entries_by_tier["C"][0]
    assert entry.raw_title == "Frieren"
    assert entry.score is None
    assert entry.is_manual is True
    assert entry.is_flippable is False
    assert entry.flip_button.isHidden() is True
    assert entry.findChildren(QLabel, "detailsScoreLabel") == []


def test_saved_scored_card_can_be_reopened_edited_and_updated(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(monkeypatch, qtbot, valid_profiles_config, valid_ui_config)
    window.title_edit.setText("Editable anime")
    window.spin_widgets[0].setValue(7.0)
    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)
    entry = next(
        entry
        for entries in window.tier_board.saved_entries_by_tier.values()
        for entry in entries
        if entry.raw_title == "Editable anime"
    )
    card_id = entry.card_data.card_id
    assert entry.card_data.input_snapshot is not None

    window.spin_widgets[0].setValue(2.0)
    entry.edit_requested.emit(entry)

    assert window.editing_tier_entry is entry
    assert window.spin_widgets[0].value() == 7.0
    assert window.add_tier_btn.text() == "Szerkesztés mentése"
    assert window.cancel_edit_btn.isHidden() is False
    assert window.mode_btn.isEnabled() is False

    window.title_edit.setText("Edited anime")
    window.spin_widgets[0].setValue(9.0)
    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)

    edited = next(
        entry
        for entries in window.tier_board.saved_entries_by_tier.values()
        for entry in entries
        if entry.raw_title == "Edited anime"
    )
    assert window.tier_board.saved_entry_count() == 1
    assert edited.card_data.card_id == card_id
    assert edited.card_data.input_snapshot.dimension_values[0] == 9.0
    assert window.editing_tier_entry is None
    assert window.add_tier_btn.text() == "Hozzáadás Tier listához"
    assert window.cancel_edit_btn.isHidden() is True
    assert window.mode_btn.isEnabled() is True
    assert window.tier_card_edit_state.is_active is False
    assert window.tier_card_edit_state.last_finish_reason == "saved"


def test_scored_card_click_in_freehand_mode_only_keeps_move_workflow(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(monkeypatch, qtbot, valid_profiles_config, valid_ui_config)
    window.title_edit.setText("Move-only anime")
    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)
    entry = next(
        entry
        for entries in window.tier_board.saved_entries_by_tier.values()
        for entry in entries
        if entry.raw_title == "Move-only anime"
    )

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)
    assert window.current_mode == "freehand"
    assert window.tier_board.drag_enabled is True

    entry.edit_requested.emit(entry)

    assert window.current_mode == "freehand"
    assert window.editing_tier_entry is None
    assert window.tier_board.editing_entry is None
    assert window.add_tier_btn.text() == "Hozzáadás Tier listához"


def test_confirmed_clear_all_closes_active_edit_without_changing_mode(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(monkeypatch, qtbot, valid_profiles_config, valid_ui_config)
    window.title_edit.setText("Editing anime")
    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)
    entry = next(
        entry
        for entries in window.tier_board.saved_entries_by_tier.values()
        for entry in entries
        if entry.raw_title == "Editing anime"
    )
    entry.edit_requested.emit(entry)
    monkeypatch.setattr(
        window, "_ask_clear_all_tier_cards_confirmation", lambda: True
    )

    window.clear_all_tier_cards()

    assert window.current_mode == "scored"
    assert window.tier_board.saved_entry_count() == 0
    assert window.editing_tier_entry is None
    assert window.tier_board.editing_entry is None
    assert window.add_tier_btn.text() == "Hozzáadás Tier listához"
    assert window.cancel_edit_btn.isHidden() is True
    assert window.mode_btn.isEnabled() is True
    assert window.tier_card_edit_state.last_finish_reason == "board_cleared"


def test_cancel_and_card_deletion_close_edit_session_with_distinct_reasons(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(monkeypatch, qtbot, valid_profiles_config, valid_ui_config)
    window.title_edit.setText("Editable session")
    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)
    entry = next(
        item
        for entries in window.tier_board.saved_entries_by_tier.values()
        for item in entries
        if item.raw_title == "Editable session"
    )

    entry.edit_requested.emit(entry)
    qtbot.mouseClick(window.cancel_edit_btn, Qt.MouseButton.LeftButton)
    assert window.tier_card_edit_state.last_finish_reason == "cancelled"

    entry.edit_requested.emit(entry)
    window.tier_board._remove_saved_entry(entry)
    assert window.tier_card_edit_state.last_finish_reason == "card_deleted"
    assert window.editing_tier_entry is None


def test_clear_all_in_freehand_mode_does_not_switch_to_scored(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(monkeypatch, qtbot, valid_profiles_config, valid_ui_config)
    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)
    window.title_edit.setText("Manual anime")
    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)
    monkeypatch.setattr(
        window, "_ask_clear_all_tier_cards_confirmation", lambda: True
    )

    window.clear_all_tier_cards()

    assert window.current_mode == "freehand"
    assert window.tier_board.saved_entry_count() == 0
    assert window.editing_tier_entry is None


def test_freehand_preview_refreshes_with_selected_runtime_cover(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)
    window.title_edit.setText("Frieren")
    cover = QPixmap(10, 10)
    cover.fill()
    window.selected_cover_pixmap = cover

    window.recompute()

    preview = window.tier_board.current_entry
    assert preview is not None
    assert preview.is_manual is True
    assert preview.has_cover is True
    assert preview.score is None
    assert window.tier_board.saved_entry_count() == 0


def test_mode_cycle_preserves_saved_tier_cards_and_restores_flip_state(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    cover = QPixmap(10, 10)
    cover.fill()
    assert window.tier_board.add_saved_entry(
        "Cover anime", 8.0, "A", cover_pixmap=cover
    ) is True
    assert window.tier_board.add_saved_entry(
        "Text anime", 7.0, "B"
    ) is True
    cover_entry = window.tier_board.saved_entries_by_tier["A"][0]
    text_entry = window.tier_board.saved_entries_by_tier["B"][0]
    cover_entry.set_flipped(True)
    saved_titles_before = set(window.tier_board.saved_titles)
    window.title_edit.setText("Scored editor title")

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)

    assert window.tier_board.saved_entry_count() == 2
    assert window.tier_board.saved_entries_by_tier["A"][0] is cover_entry
    assert window.tier_board.saved_entries_by_tier["B"][0] is text_entry
    assert window.tier_board.saved_titles == saved_titles_before
    assert cover_entry.card_side == cover_entry.SIDE_COVER
    assert text_entry.card_side == text_entry.SIDE_DETAILS
    assert all(
        label.isHidden()
        for label in text_entry.findChildren(QLabel, "detailsScoreLabel")
    )
    assert cover_entry.flip_button.isHidden() is True
    assert window.flip_all_tier_cards_btn.isEnabled() is False
    assert window.clear_all_tier_cards_btn.isEnabled() is True
    assert window.copy_tier_btn.isEnabled() is True
    window.title_edit.setText("Freehand-only title")

    assert window.tier_board.move_saved_entry_to_tier(
        cover_entry.card_data.card_id, "C"
    ) is True
    assert window.tier_board.move_saved_entry_to_tier(
        text_entry.card_data.card_id, "A"
    ) is True
    assert window.tier_board.saved_entries_by_tier["C"] == [cover_entry]
    assert window.tier_board.saved_entries_by_tier["A"] == [text_entry]

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)

    assert window.tier_board.saved_entry_count() == 2
    assert window.tier_board.saved_entries_by_tier["A"][0] is cover_entry
    assert window.tier_board.saved_entries_by_tier["B"][0] is text_entry
    assert cover_entry.card_side == cover_entry.SIDE_COVER
    assert cover_entry.flip_button.isHidden() is False
    assert all(
        not label.isHidden()
        for label in text_entry.findChildren(QLabel, "detailsScoreLabel")
    )
    assert window.flip_all_tier_cards_btn.isEnabled() is True
    assert window.clear_all_tier_cards_btn.isEnabled() is True
    assert window.copy_tier_btn.isEnabled() is True
    assert window.title_edit.text() == "Scored editor title"
    assert "Scored editor title" in window.summary_label.text()


def test_scored_preview_added_in_freehand_returns_to_score_tier_after_move(
    monkeypatch,
    qtbot,
    valid_profiles_config,
    valid_ui_config,
):
    window = _make_window(
        monkeypatch,
        qtbot,
        valid_profiles_config,
        valid_ui_config,
    )
    window.title_edit.setText("Maximum score anime")
    for spin in window.spin_widgets:
        spin.setValue(10.0)
    window.recompute()

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)
    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)

    assert len(window.tier_board.saved_entries_by_tier["S"]) == 1
    entry = window.tier_board.saved_entries_by_tier["S"][0]
    assert entry.card_data.score == pytest.approx(10.0)
    assert entry.card_data.score_tier == "S"
    assert entry.card_data.card_type == entry.card_data.TYPE_SCORED

    assert window.tier_board.move_saved_entry_to_tier(
        entry.card_data.card_id,
        "F",
    )
    assert entry.card_data.current_tier == "F"

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)
    qtbot.wait(20)

    assert window.tier_board.saved_entries_by_tier["S"] == [entry]
    assert window.tier_board.saved_entries_by_tier["F"] == []
    assert entry.card_data.current_tier == "S"
    assert entry.card_data.score_tier == "S"


def test_changed_freehand_title_is_added_as_manual_after_scored_preview(
    monkeypatch,
    qtbot,
    valid_profiles_config,
    valid_ui_config,
):
    window = _make_window(
        monkeypatch,
        qtbot,
        valid_profiles_config,
        valid_ui_config,
    )
    window.title_edit.setText("Scored title")
    for spin in window.spin_widgets:
        spin.setValue(10.0)
    window.recompute()

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)
    window.title_edit.setText("Freehand title")
    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)

    entry = window.tier_board.saved_entries_by_tier["C"][0]
    assert entry.card_data.card_type == entry.card_data.TYPE_MANUAL
    assert entry.card_data.score is None
    assert entry.card_data.score_tier is None


def test_mode_cycle_is_safe_with_empty_tier_board(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)
    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)

    assert window.current_mode == "scored"
    assert window.tier_board.saved_entry_count() == 0
    assert window.flip_all_tier_cards_btn.isEnabled() is False
    assert window.clear_all_tier_cards_btn.isEnabled() is False
    assert window.copy_tier_btn.isEnabled() is False


def test_mode_change_debug_log_reports_integrated_ui_state(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    debug_messages = []
    monkeypatch.setattr(
        main_module,
        "log_debug",
        lambda component, message: debug_messages.append((component, message)),
    )

    qtbot.mouseClick(window.mode_btn, Qt.MouseButton.LeftButton)

    mode_messages = [
        message
        for component, message in debug_messages
        if component == "ui" and message.startswith("app_mode_ui_applied:")
    ]
    assert len(mode_messages) == 1
    assert "mode='freehand'" in mode_messages[0]
    assert "result_panel_visible=False" in mode_messages[0]
    assert "tier_flip=False" in mode_messages[0]
    assert "tier_preview_visible=False" in mode_messages[0]


def test_window_size_uses_ui_config(
    monkeypatch, qtbot, valid_profiles_config
):
    ui_cfg = {
        "window": {
            "default_width": 1600,
            "default_height": 720,
            "minimum_width": 1280,
            "minimum_height": 720,
        }
    }, None

    window = _make_window(monkeypatch, qtbot, valid_profiles_config, ui_cfg)

    assert window.get_default_window_size() == (1600, 720)
    assert window.get_minimum_window_size() == (1280, 720)


def test_window_size_falls_back_when_window_config_is_missing(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert window.get_default_window_size() == (
        window.DEFAULT_WINDOW_WIDTH,
        window.DEFAULT_WINDOW_HEIGHT,
    )
    assert window.get_minimum_window_size() == (
        window.DEFAULT_MINIMUM_WINDOW_WIDTH,
        window.DEFAULT_MINIMUM_WINDOW_HEIGHT,
    )


def test_window_size_falls_back_when_window_config_values_are_invalid(
    monkeypatch, qtbot, valid_profiles_config
):
    ui_cfg = {
        "window": {
            "default_width": False,
            "default_height": "invalid",
            "minimum_width": 0,
            "minimum_height": -1,
        }
    }, None

    window = _make_window(monkeypatch, qtbot, valid_profiles_config, ui_cfg)

    assert window.get_default_window_size() == (
        window.DEFAULT_WINDOW_WIDTH,
        window.DEFAULT_WINDOW_HEIGHT,
    )
    assert window.get_minimum_window_size() == (
        window.DEFAULT_MINIMUM_WINDOW_WIDTH,
        window.DEFAULT_MINIMUM_WINDOW_HEIGHT,
    )


def test_main_window_raises_runtime_error_on_invalid_profiles_config(
    monkeypatch, qtbot, valid_ui_config
):
    bad_profiles_cfg = (None, None, None, "Broken profiles config")

    monkeypatch.setattr(main_module, "load_profiles_config", lambda: bad_profiles_cfg)
    monkeypatch.setattr(main_module, "load_ui_config", lambda: valid_ui_config)
    monkeypatch.setattr(main_module, "log_info", lambda *args, **kwargs: None)
    monkeypatch.setattr(main_module, "log_warning", lambda *args, **kwargs: None)
    monkeypatch.setattr(main_module, "log_debug", lambda *args, **kwargs: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *args, **kwargs: None)

    with pytest.raises(RuntimeError, match="Broken profiles config"):
        main_module.MainWindow()


def test_on_mix_changed_two_profiles_mode_enables_first_two_only(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    target_index = window.mix_combo.findText("2 profil")
    if target_index == -1:
        pytest.skip("A '2 profil' mix mód nem található a MIX_MODES alapján.")

    window.mix_combo.setCurrentIndex(target_index)
    qtbot.wait(50)

    assert window.profile_combos[0].isEnabled() is True
    assert window.profile_combos[1].isEnabled() is True
    assert window.profile_combos[2].isEnabled() is False

    assert window.weight_spins[0].isEnabled() is True
    assert window.weight_spins[1].isEnabled() is True
    assert window.weight_spins[2].isEnabled() is False

    active_weight_sum = window.weight_spins[0].value() + window.weight_spins[1].value()
    assert active_weight_sum == main_module.TOTAL_WEIGHT
    assert window.weight_spins[2].value() == 0

def test_mix_mode_change_preserves_profile_selections(
    monkeypatch, qtbot, valid_ui_config
):
    dimensions = [
        "Story",
        "Characters",
        "World",
        "Visuals",
        "Music",
        "Pacing",
        "Emotion",
        "Originality",
    ]
    profiles = {
        "Balanced": [1.0] * 8,
        "Story-heavy": [1.2, 1.0, 1.0, 0.8, 0.8, 1.0, 1.0, 1.0],
        "Visual-heavy": [0.8, 0.9, 0.9, 1.3, 1.1, 0.9, 0.9, 1.0],
        "Drama-heavy": [1.1, 1.2, 1.0, 0.8, 0.8, 1.0, 1.3, 0.9],
        "Action-heavy": [0.9, 1.0, 0.9, 1.2, 1.1, 1.2, 0.9, 0.8],
    }
    tier_thresholds = {
        "S": 9.0,
        "A": 8.0,
        "B": 7.0,
        "C": 6.0,
        "D": 5.0,
    }
    profiles_cfg = (dimensions, profiles, tier_thresholds, None)

    window = _make_window(monkeypatch, qtbot, profiles_cfg, valid_ui_config)

    three_profile_index = window.mix_combo.findText("3 profil")
    one_profile_index = window.mix_combo.findText("1 profil")

    if three_profile_index == -1 or one_profile_index == -1:
        pytest.skip("A szükséges mix módok nem találhatók a MIX_MODES alapján.")

    window.mix_combo.setCurrentIndex(three_profile_index)
    qtbot.wait(20)

    window.profile_combos[0].setCurrentText("Drama-heavy")
    window.profile_combos[1].setCurrentText("Action-heavy")
    window.profile_combos[2].setCurrentText("Visual-heavy")
    qtbot.wait(20)

    assert window.profile_combos[0].currentText() == "Drama-heavy"
    assert window.profile_combos[1].currentText() == "Action-heavy"
    assert window.profile_combos[2].currentText() == "Visual-heavy"

    window.mix_combo.setCurrentIndex(one_profile_index)
    qtbot.wait(20)

    assert window.profile_combos[0].currentText() == "Drama-heavy"
    assert window.profile_combos[1].currentText() == "—"
    assert window.profile_combos[2].currentText() == "—"

    window.mix_combo.setCurrentIndex(three_profile_index)
    qtbot.wait(20)

    assert window.profile_combos[0].currentText() == "Drama-heavy"
    assert window.profile_combos[1].currentText() == "Action-heavy"
    assert window.profile_combos[2].currentText() == "Visual-heavy"


def test_end_user_can_select_localized_profile_from_dropdown(
    monkeypatch, qtbot, valid_ui_config
):
    profiles_cfg = load_profiles_config()
    window = _make_window(monkeypatch, qtbot, profiles_cfg, valid_ui_config)

    _click_combo_identifier(qtbot, window.profile_combos[0], "action")

    assert current_identifier(window.profile_combos[0]) == "action"
    assert window.profile_combos[0].currentText() == "Akció"
    assert window.profile_selection_memory[0] == "action"
    assert window.latest_result.input.selected_profiles == ("action",)


def test_end_user_profile_choices_survive_mix_mode_round_trip(
    monkeypatch, qtbot, valid_ui_config
):
    profiles_cfg = load_profiles_config()
    window = _make_window(monkeypatch, qtbot, profiles_cfg, valid_ui_config)

    _click_combo_identifier(qtbot, window.mix_combo, "triple")
    _click_combo_identifier(qtbot, window.profile_combos[0], "action")
    _click_combo_identifier(qtbot, window.profile_combos[1], "drama")
    _click_combo_identifier(qtbot, window.profile_combos[2], "romance")
    _click_combo_identifier(qtbot, window.mix_combo, "single")
    _click_combo_identifier(qtbot, window.mix_combo, "triple")

    assert [current_identifier(combo) for combo in window.profile_combos] == [
        "action",
        "drama",
        "romance",
    ]
    assert [combo.currentText() for combo in window.profile_combos] == [
        "Akció",
        "Dráma",
        "Romantika",
    ]


def test_end_user_language_switch_preserves_profile_workflow_state(
    monkeypatch, qtbot, valid_ui_config
):
    profiles_cfg = load_profiles_config()
    window = _make_window(monkeypatch, qtbot, profiles_cfg, valid_ui_config)

    _click_combo_identifier(qtbot, window.mix_combo, "triple")
    _click_combo_identifier(qtbot, window.profile_combos[0], "action")
    _click_combo_identifier(qtbot, window.profile_combos[1], "drama")
    _click_combo_identifier(qtbot, window.profile_combos[2], "romance")
    qtbot.mouseClick(window.language_btn, Qt.MouseButton.LeftButton)

    assert [current_identifier(combo) for combo in window.profile_combos] == [
        "action",
        "drama",
        "romance",
    ]
    assert [combo.currentText() for combo in window.profile_combos] == [
        "Action",
        "Drama",
        "Romance",
    ]
    assert current_identifier(window.mix_combo) == "triple"
    assert window.mix_combo.currentText() == "3 profiles"

    qtbot.mouseClick(window.language_btn, Qt.MouseButton.LeftButton)

    assert [combo.currentText() for combo in window.profile_combos] == [
        "Akció",
        "Dráma",
        "Romantika",
    ]
def test_slider_change_updates_spin_and_state(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    window.slider_widgets[0].setValue(87)
    qtbot.wait(20)

    assert window.states[0].value == 8.7
    assert window.spin_widgets[0].value() == pytest.approx(8.7)


def test_spin_change_updates_slider_and_state(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    window.spin_widgets[1].setValue(6.4)
    qtbot.wait(20)

    assert window.states[1].value == pytest.approx(6.4)
    assert window.slider_widgets[1].value() == 64


def test_recompute_updates_labels_and_table(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    dimensions = tuple(
        ScoredDimension(name, 5.0)
        for name in (
            "Story",
            "Characters",
            "World",
            "Visuals",
            "Music",
            "Pacing",
            "Emotion",
            "Originality",
        )
    )
    stub_result = ScoringResult(
        score=8.34,
        display_score=8.3,
        tier="A",
        input=ScoringInput(
            title="",
            selected_profiles=("Balanced",),
            profile_ratios=(1.0,),
            dimensions=dimensions,
        ),
        relevances=(1.0,) * 8,
        contributions=(0.5,) * 8,
        summary=ScoringSummary(
            strengths=dimensions[:2],
            weakness=dimensions[-1],
        ),
    )

    monkeypatch.setattr(main_module, "load_profiles_config", lambda: valid_profiles_config)
    monkeypatch.setattr(main_module, "load_ui_config", lambda: valid_ui_config)
    monkeypatch.setattr(main_module, "build_result_payload", lambda **kwargs: stub_result)
    monkeypatch.setattr(
        result_recompute_service,
        "build_result_summary_html",
        lambda result, ui_cfg: "<b>Stub summary</b>",
    )
    monkeypatch.setattr(main_module, "log_info", lambda *args, **kwargs: None)
    monkeypatch.setattr(main_module, "log_warning", lambda *args, **kwargs: None)
    monkeypatch.setattr(main_module, "log_debug", lambda *args, **kwargs: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *args, **kwargs: None)

    window = main_module.MainWindow()
    qtbot.addWidget(window)

    window.recompute()

    assert window.score_label.text() == "8.3 / 10"
    assert window.tier_label.text() == "Tier: A"
    assert window.summary_label.text() == "<b>Stub summary</b>"
    assert window.table.rowCount() == 8
    assert window.table.item(0, 0).text() == "Story"
    assert window.table.item(0, 1).text() == "5"
    assert window.table.item(0, 2).text() == "1.00"
    assert window.table.item(0, 3).text() == "0.50"


def test_equal_scores_use_neutral_summary_then_rank_changed_dimensions(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert (
        "Minden pontszám azonos (5)."
        in window.summary_label.text()
    )
    assert "Legmagasabb pontszám:" not in window.summary_label.text()
    assert "Legalacsonyabb pontszám:" not in window.summary_label.text()

    window.spin_widgets[0].setValue(6.0)
    qtbot.wait(20)

    assert "Legmagasabb pontszám: Story (6)" in window.summary_label.text()
    assert (
        "Legalacsonyabb pontszám: 5 (7 helyen)"
        in window.summary_label.text()
    )


def test_summary_does_not_put_tied_score_in_both_rank_groups(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    for spin in window.spin_widgets:
        spin.setValue(1.0)
    window.spin_widgets[-1].setValue(1.1)
    qtbot.wait(20)

    summary = window.summary_label.text()
    assert "Legmagasabb pontszám: Originality (1.1)" in summary
    assert "Legalacsonyabb pontszám: 1 (7 helyen)" in summary
    assert "Story (1)" not in summary


def test_reset_values_restores_dimensions_title_and_profile_defaults(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    target_index = window.mix_combo.findText("3 profil")
    if target_index == -1:
        pytest.skip("A '3 profil' mix mód nem található a MIX_MODES alapján.")

    window.title_edit.setText("Teszt cím")
    window.mix_combo.setCurrentIndex(target_index)
    qtbot.wait(20)

    window.profile_combos[0].setCurrentText("Story-heavy")
    window.profile_combos[1].setCurrentText("Visual-heavy")
    window.weight_spins[0].setValue(20)
    window.weight_spins[1].setValue(30)
    window.weight_spins[2].setValue(50)
    window.slider_widgets[0].setValue(91)
    window.spin_widgets[1].setValue(3.2)
    qtbot.wait(20)

    window.reset_values()
    qtbot.wait(20)

    for state in window.states:
        assert state.value == pytest.approx(5.0)

    for slider in window.slider_widgets:
        assert slider.value() == 50

    for spin in window.spin_widgets:
        assert spin.value() == pytest.approx(5.0)

    assert window.title_edit.text() == ""
    assert window.mix_combo.currentIndex() == 0

    assert window.profile_combos[0].isEnabled() is True
    assert window.profile_combos[1].isEnabled() is False
    assert window.profile_combos[2].isEnabled() is False

    assert window.weight_spins[0].isEnabled() is True
    assert window.weight_spins[1].isEnabled() is False
    assert window.weight_spins[2].isEnabled() is False

    assert window.profile_combos[0].currentText() == "Balanced"
    assert window.profile_combos[1].currentText() == "—"
    assert window.profile_combos[2].currentText() == "—"

    assert window.weight_spins[0].value() == main_module.TOTAL_WEIGHT
    assert window.weight_spins[1].value() == 0
    assert window.weight_spins[2].value() == 0


def test_add_tier_button_requires_title(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert not window.add_tier_btn.isEnabled()

    window.title_edit.setText("Cowboy Bebop")
    qtbot.wait(20)

    assert window.add_tier_btn.isEnabled()

    window.title_edit.setText("   ")
    qtbot.wait(20)

    assert not window.add_tier_btn.isEnabled()

    window.title_edit.setText("Cowboy Bebop")
    qtbot.wait(20)

    window.reset_values()

    assert not window.add_tier_btn.isEnabled()


def test_title_input_mode_toggle_switches_button_placeholder_and_logs(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    log_messages = []

    monkeypatch.setattr(main_module, "load_profiles_config", lambda: valid_profiles_config)
    monkeypatch.setattr(main_module, "load_ui_config", lambda: valid_ui_config)
    monkeypatch.setattr(main_module, "log_info", lambda component, message: log_messages.append((component, message)))
    monkeypatch.setattr(main_module, "log_warning", lambda *args, **kwargs: None)
    monkeypatch.setattr(main_module, "log_debug", lambda *args, **kwargs: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *args, **kwargs: None)

    window = main_module.MainWindow()
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    assert window.anilist_integration_enabled is True
    assert window.title_input_mode == window.TITLE_INPUT_MODE_OFFLINE
    assert window.title_mode_btn.isVisible() is True
    assert window.title_mode_btn.text() == "Offline"
    assert not window.title_mode_btn.icon().isNull()
    assert window.title_edit.placeholderText() == window.title_placeholder_offline

    qtbot.mouseClick(window.title_mode_btn, Qt.MouseButton.LeftButton)
    qtbot.wait(20)

    assert window.title_input_mode == window.TITLE_INPUT_MODE_ONLINE
    assert window.title_mode_btn.text() == "Online"
    assert not window.title_mode_btn.icon().isNull()
    assert window.title_edit.placeholderText() == window.title_placeholder_online
    assert ("ui", "title_input_mode_changed: mode='online'") in log_messages

    qtbot.mouseClick(window.title_mode_btn, Qt.MouseButton.LeftButton)
    qtbot.wait(20)

    assert window.title_input_mode == window.TITLE_INPUT_MODE_OFFLINE
    assert window.title_mode_btn.text() == "Offline"
    assert window.title_edit.placeholderText() == window.title_placeholder_offline
    assert ("ui", "title_input_mode_changed: mode='offline'") in log_messages


def test_online_search_http_error_is_shown_inline_and_offline_mode_clears_it(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    from app.services.anilist_api_provider import AniListApiSearchResponse

    monkeypatch.setattr(
        "app.controllers.anilist_title_search_controller.search_anime_online_response",
        lambda _query: AniListApiSearchResponse(
            results=[],
            error="api_request_failed",
            error_detail="403 Client Error: Forbidden",
            http_status=403,
        ),
    )
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert window.top_inputs_panel.title_search_info.isHidden()
    qtbot.mouseClick(window.title_mode_btn, Qt.MouseButton.LeftButton)
    widths_before_error = (
        window.left_box.width(),
        window.result_panel.width(),
        window.tier_panel.width(),
        window.title_edit.width(),
    )
    qtbot.keyClicks(window.title_edit, "re")
    qtbot.waitUntil(
        lambda: window.top_inputs_panel.title_search_info.isVisible(),
        timeout=2500,
    )

    assert window.title_input_mode == window.TITLE_INPUT_MODE_ONLINE
    assert (
        window.left_box.width(),
        window.result_panel.width(),
        window.tier_panel.width(),
        window.title_edit.width(),
    ) == widths_before_error
    assert window.top_inputs_panel.title_search_info.text() == (
        "⚠ AniList-hiba (HTTP 403): Az online keresés nem érhető el. "
        "Az Offline mód használható."
    )

    qtbot.mouseClick(window.language_btn, Qt.MouseButton.LeftButton)

    assert window.top_inputs_panel.title_search_info.text() == (
        "⚠ AniList error (HTTP 403): Online search is unavailable. "
        "Offline mode remains available."
    )

    qtbot.mouseClick(window.title_mode_btn, Qt.MouseButton.LeftButton)

    assert window.title_input_mode == window.TITLE_INPUT_MODE_OFFLINE
    assert window.top_inputs_panel.title_search_info.isHidden()


def test_pasted_online_exact_match_opens_result_and_can_be_selected(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    from app.services.anilist_api_provider import AniListApiSearchResponse

    exact_title = "Grand Blue Season 3"
    expected = AnimeSearchResult(
        anilist_id=199111,
        title_romaji=exact_title,
        title_english="Grand Blue Dreaming Season 3",
        title_native=None,
        cover_url=None,
        season_year=2026,
    )
    queries = []

    def fake_search(query):
        queries.append(query)
        return AniListApiSearchResponse(results=[expected])

    monkeypatch.setattr(
        "app.controllers.anilist_title_search_controller.search_anime_online_response",
        fake_search,
    )
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    qtbot.mouseClick(window.title_mode_btn, Qt.MouseButton.LeftButton)
    window.title_search_controller.title_search_timer.setInterval(250)
    QApplication.clipboard().setText(exact_title)

    window.title_edit.setFocus()
    qtbot.keyClick(
        window.title_edit,
        Qt.Key.Key_V,
        modifier=Qt.KeyboardModifier.ControlModifier,
    )

    popup = window.title_completer.popup()
    qtbot.waitUntil(popup.isVisible, timeout=2000)
    assert window.title_completer_model.stringList() == [exact_title]
    assert window.selected_anime_result is None

    # Reproduce a second edit while the result popup is still open. Selecting
    # the already displayed match must cancel this pending debounce instead of
    # letting it reopen the popup after the selection.
    window.title_search_controller.handle_title_text_edited(exact_title)
    assert window.title_search_controller.title_search_timer.isActive()

    item_rect = popup.visualRect(popup.model().index(0, 0))
    qtbot.mouseClick(
        popup.viewport(),
        Qt.MouseButton.LeftButton,
        pos=item_rect.center(),
    )
    qtbot.waitUntil(lambda: window.selected_anime_result is not None)
    qtbot.wait(350)

    assert window.selected_anime_result.anilist_id == 199111
    assert window.title_edit.text() == exact_title
    assert window.title_search_controller.title_search_timer.isActive() is False
    assert popup.isVisible() is False
    assert queries == [exact_title]


def test_title_input_mode_button_can_be_hidden_by_feature_flag(
    monkeypatch, qtbot, valid_profiles_config
):
    ui_cfg = {"features": {"anilist_enabled": False}}, None

    window = _make_window(monkeypatch, qtbot, valid_profiles_config, ui_cfg)

    assert window.anilist_integration_enabled is False
    assert window.title_input_mode == window.TITLE_INPUT_MODE_OFFLINE
    assert window.title_mode_btn.isVisible() is False
    assert window.flip_all_tier_cards_btn.isVisible() is False
    assert window.clear_all_tier_cards_btn.isVisible() is True
    assert window.copy_tier_btn.isVisible() is True
    assert window.title_edit.placeholderText() == window.title_placeholder_offline
    assert window.title_search_controller is None
    assert window.title_completer is None
    assert window.title_completer_model is None
    assert window.pending_title_search_query == ""
    assert window.title_search_timer is None

    window.toggle_title_input_mode()

    assert window.title_input_mode == window.TITLE_INPUT_MODE_OFFLINE
    assert window.title_edit.placeholderText() == window.title_placeholder_offline
    assert window.title_search_controller is None

    window._schedule_online_title_search("Frieren")
    window._run_debounced_title_search()

    assert window._find_anime_result_by_title("Frieren") is None


def test_title_autocomplete_selection_stores_runtime_anime_result(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert window.selected_anime_result is None

    window.on_title_autocomplete_selected("86 Eighty-Six")

    assert window.selected_anime_result is not None
    assert window.selected_anime_result.anilist_id == 116589
    assert window.selected_anime_result.title_romaji == "86 Eighty-Six"
    assert window.selected_anime_result.cover_url is not None


def test_manual_title_edit_clears_selected_anime_result(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    window.on_title_autocomplete_selected("Sousou no Frieren")
    assert window.selected_anime_result is not None

    window.on_title_search_text_changed("Manual title")

    assert window.selected_anime_result is None


def test_reset_values_clears_selected_anime_result(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    window.on_title_autocomplete_selected("Sousou no Frieren")
    assert window.selected_anime_result is not None

    window.reset_values()

    assert window.selected_anime_result is None


def test_version_button_shows_current_version(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    monkeypatch.setattr(main_module, "APP_VERSION", "0.14.1")

    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert window.version_btn.text() == "Verzió: v0.14.1"
    assert window.version_btn.styleSheet() == ""


def test_version_button_adds_v_prefix_only_when_missing(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    monkeypatch.setattr(main_module, "APP_VERSION", "v0.14.1")

    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert window.version_btn.text() == "Verzió: v0.14.1"


def test_version_button_click_opens_github_releases_page(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    opened_urls = []
    monkeypatch.setattr(
        main_module,
        "open_native_url",
        lambda url: opened_urls.append(url.toString()),
    )

    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    qtbot.mouseClick(window.version_btn, Qt.MouseButton.LeftButton)

    assert opened_urls == [window.GITHUB_RELEASES_URL]


def test_check_for_updates_marks_version_button_when_update_available(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    monkeypatch.setattr(
        main_module,
        "check_for_update",
        lambda version: SimpleNamespace(
            ok=True,
            update_available=True,
            local_version="v0.14.1",
            latest_version="v0.15.0",
            error="",
        ),
    )

    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    window.check_for_updates()

    assert window.version_btn.text() == "Frissítés elérhető: v0.15.0"
    assert "background-color" in window.version_btn.styleSheet()
    assert "font-weight" in window.version_btn.styleSheet()


def test_check_for_updates_keeps_default_version_button_when_no_update(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    monkeypatch.setattr(
        main_module,
        "check_for_update",
        lambda version: SimpleNamespace(
            ok=True,
            update_available=False,
            local_version="v0.14.1",
            latest_version="v0.14.1",
            error="",
        ),
    )

    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    window.version_btn.setText("Frissítés elérhető: v0.15.0")
    window.version_btn.setStyleSheet("background-color: red; font-weight: bold;")

    window.check_for_updates()

    assert window.version_btn.text() == window._build_version_button_text()
    assert window.version_btn.styleSheet() == ""


def test_check_for_updates_keeps_default_version_button_on_error(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    monkeypatch.setattr(
        main_module,
        "check_for_update",
        lambda version: SimpleNamespace(
            ok=False,
            update_available=False,
            local_version="",
            latest_version="",
            error="network timeout",
        ),
    )

    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    window.check_for_updates()

    assert window.version_btn.text() == window._build_version_button_text()
    assert window.version_btn.styleSheet() == ""



def test_tier_flip_all_button_only_enables_when_flippable_card_exists(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert window.flip_all_tier_cards_btn.text() == "Összes kártya megfordítása"
    assert window.clear_all_tier_cards_btn.text() == "Minden kártya törlése"
    assert window.flip_all_tier_cards_btn.isEnabled() is False
    assert window.clear_all_tier_cards_btn.isEnabled() is False
    assert window.copy_tier_btn.isEnabled() is False

    assert window.tier_board.add_saved_entry("Szöveges anime", 8.0, "A") is True
    qtbot.wait(20)

    assert window.flip_all_tier_cards_btn.isEnabled() is False
    assert window.clear_all_tier_cards_btn.isEnabled() is True
    assert window.copy_tier_btn.isEnabled() is True

    cover = QPixmap(10, 10)
    cover.fill()
    assert window.tier_board.add_saved_entry(
        "Borítós anime",
        8.5,
        "S",
        cover_pixmap=cover,
    ) is True
    qtbot.wait(20)

    assert window.flip_all_tier_cards_btn.isEnabled() is True
    assert window.clear_all_tier_cards_btn.isEnabled() is True
    assert window.copy_tier_btn.isEnabled() is True

    cover_entry = window.tier_board.saved_entries_by_tier["S"][0]
    cover_entry.remove_requested.emit(cover_entry)
    qtbot.wait(20)

    assert window.flip_all_tier_cards_btn.isEnabled() is False
    assert window.clear_all_tier_cards_btn.isEnabled() is True
    assert window.copy_tier_btn.isEnabled() is True

    text_entry = window.tier_board.saved_entries_by_tier["A"][0]
    text_entry.remove_requested.emit(text_entry)
    qtbot.wait(20)

    assert window.flip_all_tier_cards_btn.isEnabled() is False
    assert window.clear_all_tier_cards_btn.isEnabled() is False
    assert window.copy_tier_btn.isEnabled() is False


def test_tier_flip_all_button_click_calls_tier_board_toggle_when_flippable_exists(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    calls = []
    monkeypatch.setattr(
        window.tier_board,
        "has_flippable_entries",
        lambda: True,
    )
    monkeypatch.setattr(
        window.tier_board,
        "toggle_all_saved_cards",
        lambda: calls.append(True),
    )

    window.flip_all_tier_cards_btn.setEnabled(True)
    qtbot.mouseClick(window.flip_all_tier_cards_btn, Qt.MouseButton.LeftButton)

    assert calls == [True]


def test_tier_flip_all_button_click_is_skipped_when_no_flippable_card_exists(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    calls = []
    monkeypatch.setattr(
        window.tier_board,
        "has_flippable_entries",
        lambda: False,
    )
    monkeypatch.setattr(
        window.tier_board,
        "toggle_all_saved_cards",
        lambda: calls.append(True),
    )

    window.flip_all_tier_cards_btn.setEnabled(True)
    qtbot.mouseClick(window.flip_all_tier_cards_btn, Qt.MouseButton.LeftButton)

    assert calls == []
    assert window.flip_all_tier_cards_btn.isEnabled() is False




def test_tier_clear_all_button_click_calls_tier_board_clear_after_confirmation(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    calls = []
    log_messages = []
    monkeypatch.setattr(
        main_module,
        "log_info",
        lambda component, message: log_messages.append((component, message)),
    )
    monkeypatch.setattr(
        tier_clear_service,
        "log_info",
        lambda component, message: log_messages.append((component, message)),
    )
    monkeypatch.setattr(
        window,
        "_ask_clear_all_tier_cards_confirmation",
        lambda: True,
    )
    monkeypatch.setattr(
        window.tier_board,
        "saved_entry_count",
        lambda: 1,
    )
    monkeypatch.setattr(
        window.tier_board,
        "clear_all_saved_entries",
        lambda: calls.append(True) or 1,
    )

    window.clear_all_tier_cards_btn.setEnabled(True)
    qtbot.mouseClick(window.clear_all_tier_cards_btn, Qt.MouseButton.LeftButton)

    assert calls == [True]
    assert (
        "core",
        "clear_confirmation_received: decision='yes'",
    ) in log_messages


def test_tier_clear_all_button_cancel_does_not_clear(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    calls = []
    log_messages = []
    monkeypatch.setattr(
        main_module,
        "log_info",
        lambda component, message: log_messages.append((component, message)),
    )
    monkeypatch.setattr(
        tier_clear_service,
        "log_info",
        lambda component, message: log_messages.append((component, message)),
    )
    monkeypatch.setattr(
        window,
        "_ask_clear_all_tier_cards_confirmation",
        lambda: False,
    )
    monkeypatch.setattr(
        window.tier_board,
        "saved_entry_count",
        lambda: 1,
    )
    monkeypatch.setattr(
        window.tier_board,
        "clear_all_saved_entries",
        lambda: calls.append(True) or 1,
    )

    window.clear_all_tier_cards_btn.setEnabled(True)
    qtbot.mouseClick(window.clear_all_tier_cards_btn, Qt.MouseButton.LeftButton)

    assert calls == []
    assert (
        "core",
        "clear_confirmation_received: decision='no'",
    ) in log_messages
    assert ("core", "clear_entries_cancelled") in log_messages


def test_tier_copy_button_click_is_skipped_when_tier_board_is_empty(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    calls = []
    monkeypatch.setattr(
        window.tier_board,
        "prepare_export_mode",
        lambda enabled: calls.append(enabled),
    )

    window.copy_tier_btn.setEnabled(True)
    qtbot.mouseClick(window.copy_tier_btn, Qt.MouseButton.LeftButton)

    assert calls == []
    assert window.copy_tier_btn.isEnabled() is False


def test_tier_rows_and_copy_fill_the_viewport_with_scrollbar_visible(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    clipboard_pixmaps = []
    clipboard = SimpleNamespace(setPixmap=clipboard_pixmaps.append)
    monkeypatch.setattr(
        tier_image_export_service,
        "desktop_clipboard",
        lambda: clipboard,
    )

    cover = QPixmap(20, 20)
    cover.fill()
    for index, tier in enumerate(window.tier_board.TIERS):
        assert window.tier_board.add_saved_entry(
            f"Scrollable anime {index}",
            5.0,
            tier,
            cover_pixmap=cover,
        ) is True

    scrollbar = window.tier_scroll_area.verticalScrollBar()
    qtbot.waitUntil(scrollbar.isVisible)
    board = window.tier_board
    viewport = window.tier_scroll_area.viewport()
    qtbot.waitUntil(lambda: board.width() == viewport.width())
    for index in range(board.root_layout.count()):
        row = board.root_layout.itemAt(index).widget()
        assert row.geometry().right() == board.contentsRect().right()
    full_pixmap = window.tier_board.grab()

    qtbot.mouseClick(window.copy_tier_btn, Qt.MouseButton.LeftButton)

    assert len(clipboard_pixmaps) == 1
    assert clipboard_pixmaps[0].width() == full_pixmap.width()
    assert clipboard_pixmaps[0].height() == full_pixmap.height()
    qtbot.waitUntil(
        lambda: window.copy_tier_btn.text()
        == "Tier lista képként másolása",
        timeout=2000,
    )


def test_tier_copy_hides_active_edit_selection_from_export_and_keeps_editing(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    clipboard_pixmaps = []
    clipboard = SimpleNamespace(setPixmap=clipboard_pixmaps.append)
    monkeypatch.setattr(
        tier_image_export_service,
        "desktop_clipboard",
        lambda: clipboard,
    )

    window.title_edit.setText("Editable export")
    qtbot.mouseClick(window.add_tier_btn, Qt.MouseButton.LeftButton)
    entry = next(
        item
        for entries in window.tier_board.saved_entries_by_tier.values()
        for item in entries
        if item.raw_title == "Editable export"
    )
    entry.edit_requested.emit(entry)

    assert window.editing_tier_entry is entry
    assert entry.property("selectedForEdit") is True

    qtbot.mouseClick(window.copy_tier_btn, Qt.MouseButton.LeftButton)

    assert len(clipboard_pixmaps) == 1
    image = clipboard_pixmaps[0].toImage()
    edit_blue = QColor("#147dcc").rgba()
    assert all(
        image.pixel(x, y) != edit_blue
        for y in range(image.height())
        for x in range(image.width())
    )
    assert window.editing_tier_entry is entry
    assert window.tier_board.editing_entry is entry
    assert entry.property("selectedForEdit") is True
    assert entry.property("exportMode") is False
    assert entry.edit_badge.isHidden() is False
    qtbot.waitUntil(
        lambda: window.copy_tier_btn.text()
        == "Tier lista képként másolása",
        timeout=2000,
    )


def test_runtime_language_button_switches_early_ui_slice(
    monkeypatch,
    qtbot,
    valid_profiles_config,
    valid_ui_config,
):
    window = _make_window(
        monkeypatch,
        qtbot,
        valid_profiles_config,
        valid_ui_config,
    )

    assert window.localization_service.active_language == "hu"
    assert window.language_btn.text() == "HU → EN"
    assert not window.language_btn.icon().isNull()
    assert window.left_box.title() == "Bevitel"
    original_mix_index = window.mix_combo.currentIndex()
    original_profile_index = window.profile_combos[0].currentIndex()
    mix_signal_count = []
    profile_signal_count = []
    window.mix_combo.currentIndexChanged.connect(
        lambda *_: mix_signal_count.append(True)
    )
    window.profile_combos[0].currentIndexChanged.connect(
        lambda *_: profile_signal_count.append(True)
    )
    latest_result = window.latest_result
    recompute_calls = []
    original_recompute = window.recompute
    window.recompute = lambda: recompute_calls.append(True)

    window.language_btn.click()

    assert window.localization_service.active_language == "en"
    assert window.language_btn.text() == "EN → HU"
    assert not window.language_btn.icon().isNull()
    assert window.left_box.title() == "Input"
    assert window.result_panel.title() == "Result"
    assert window.tier_panel.title() == "Tier List"
    assert window.top_inputs_panel.title_label.text() == "Anime / season title:"
    assert window.top_inputs_panel.mix_label.text() == "Profile mix mode:"
    assert window.mix_combo.currentText() == "1 profile"
    assert window.profile_mix_panel.title() == "Profile configuration"
    assert window.profile_mix_panel.header_profile.text() == "Profile"
    assert window.profile_mix_panel.header_weight.text() == "Weight (0-100)"
    assert window.profile_mix_panel.profile_labels[0].text() == "Profile 1:"
    assert window.dimensions_panel.title() == "Dimensions"
    assert window.dimensions_panel.header_name.text() == "Dimension"
    assert window.dimensions_panel.header_value.text() == "Score (1-10)"
    assert window.reset_btn.text() == "Reset (5.0)"
    assert window.mode_btn.text() == "Mode: Data-driven"
    assert window.copy_img_btn.text() == "Copy result as image"
    assert window.copy_btn.text() == "Copy detailed data to clipboard"
    assert window.flip_all_tier_cards_btn.text() == "Flip all cards"
    assert window.clear_all_tier_cards_btn.text() == "Remove all cards"
    assert window.copy_tier_btn.text() == "Copy Tier List as image"
    assert window.table.horizontalHeaderItem(0).text() == "Dimension"
    assert window.table.horizontalHeaderItem(3).text() == "Contribution"
    assert window.mix_combo.currentIndex() == original_mix_index
    assert window.profile_combos[0].currentIndex() == original_profile_index
    assert mix_signal_count == []
    assert profile_signal_count == []
    assert recompute_calls == []
    assert window.latest_result is latest_result
    assert (
        "All scores are equal (5)."
        in window.summary_label.text()
    )

    window.toggle_title_input_mode()
    assert window.title_edit.placeholderText() == "Search AniList..."
    assert window.title_mode_btn.text() == "Online"

    window.toggle_app_mode()
    assert window.mode_btn.text() == "Mode: Freehand"
    assert window.mode_btn.toolTip() == "Switch to Data-driven mode"
    window.recompute = original_recompute

    window.language_btn.click()

    assert window.localization_service.active_language == "hu"
    assert window.left_box.title() == "Bevitel"


def test_repository_profile_and_dimension_labels_switch_to_english(
    monkeypatch,
    qtbot,
):
    monkeypatch.setattr(main_module, "log_info", lambda *args, **kwargs: None)
    monkeypatch.setattr(main_module, "log_warning", lambda *args, **kwargs: None)
    monkeypatch.setattr(main_module, "log_debug", lambda *args, **kwargs: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *args, **kwargs: None)
    window = main_module.MainWindow()
    qtbot.addWidget(window)

    mystery_index = window.profile_combos[0].findData("mystery")
    window.profile_combos[0].blockSignals(True)
    window.profile_combos[0].setCurrentIndex(mystery_index)
    window.profile_combos[0].blockSignals(False)
    window.language_btn.click()

    assert window.profile_combos[0].currentData() == "mystery"
    assert window.profile_combos[0].currentText() == "Mystery"
    assert window.dimensions_panel.dimension_labels[0].text() == "Story / plot"
    assert (
        window.dimensions_panel.dimension_labels[3].text()
        == "Direction & visual storytelling"
    )


def test_language_switch_retranslates_live_tier_cards_without_changing_state(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )
    assert window.tier_board.add_saved_entry(
        "Cowboy Bebop",
        8.0,
        "A",
        show_cover_placeholder=True,
    )
    saved_entry = window.tier_board.saved_entries_by_tier["A"][0]
    saved_entry.set_edit_selected(True)
    window.tier_board.update_current_entry("", 5.0, "C")
    preview_entry = window.tier_board.current_entry
    original_card_data = saved_entry.card_data
    original_order = list(window.tier_board.saved_entries_by_tier["A"])

    assert saved_entry.edit_badge.text() == "SZERK."
    assert saved_entry.cover_label.text() == "NINCS\nKÉP"
    assert preview_entry._display_title() == "(nincs cím)"

    window.language_btn.click()

    assert saved_entry.edit_badge.text() == "EDIT"
    assert saved_entry.cover_label.text() == "NO\nIMAGE"
    assert preview_entry._display_title() == "(untitled)"
    assert saved_entry.property("selectedForEdit") is True
    assert saved_entry.card_data is original_card_data
    assert window.tier_board.saved_entries_by_tier["A"] == original_order
    assert window.tier_board.current_entry is preview_entry
    assert saved_entry.raw_title == "Cowboy Bebop"

    window.language_btn.click()

    assert saved_entry.edit_badge.text() == "SZERK."
    assert saved_entry.cover_label.text() == "NINCS\nKÉP"
    assert preview_entry._display_title() == "(nincs cím)"


def test_language_preference_is_restored_by_a_new_window(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config, tmp_path
):
    store = JsonPreferenceStore(tmp_path / "preferences.json")
    first_window = _make_window(
        monkeypatch,
        qtbot,
        valid_profiles_config,
        valid_ui_config,
        preference_store=store,
    )
    first_window.language_btn.click()
    assert first_window.localization_service.active_language == "en"
    first_window.close()

    second_window = _make_window(
        monkeypatch,
        qtbot,
        valid_profiles_config,
        valid_ui_config,
        preference_store=store,
    )

    assert second_window.localization_service.active_language == "en"
    assert second_window.left_box.title() == "Input"
    assert second_window.language_btn.text() == "EN → HU"


def test_preference_save_failure_does_not_block_runtime_language_switch(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config, tmp_path
):
    blocking_file = tmp_path / "not-a-directory"
    blocking_file.write_text("blocked", encoding="utf-8")
    store = JsonPreferenceStore(blocking_file / "preferences.json")
    window = _make_window(
        monkeypatch,
        qtbot,
        valid_profiles_config,
        valid_ui_config,
        preference_store=store,
    )

    window.language_btn.click()

    assert window.localization_service.active_language == "en"
    assert window.left_box.title() == "Input"


def test_tier_copy_button_enables_when_card_is_added_and_disables_when_removed(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    assert window.copy_tier_btn.isEnabled() is False

    assert window.tier_board.add_saved_entry("Teszt anime", 8.0, "A") is True
    qtbot.wait(20)

    assert window.copy_tier_btn.isEnabled() is True

    entry = window.tier_board.saved_entries_by_tier["A"][0]
    entry.remove_requested.emit(entry)
    qtbot.wait(20)

    assert window.copy_tier_btn.isEnabled() is False


def test_tier_action_buttons_are_in_same_bottom_row(
    monkeypatch, qtbot, valid_profiles_config, valid_ui_config
):
    window = _make_window(
        monkeypatch, qtbot, valid_profiles_config, valid_ui_config
    )

    tier_layout = window.tier_box.layout()
    bottom_item = tier_layout.itemAt(tier_layout.count() - 1)
    button_row = bottom_item.layout()

    assert button_row is not None
    assert button_row.itemAt(0).widget() is window.flip_all_tier_cards_btn
    assert button_row.itemAt(1).widget() is window.clear_all_tier_cards_btn
    assert button_row.itemAt(2).widget() is window.copy_tier_btn
