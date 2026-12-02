# 1.1.0 környezetfrissítés — végrehajtási checklist

- Parent plan: [PLAN-011](synchronized_python_runtime_upgrade.md)
- Status: lezárva; a publikált 1.1.0 kézi átvétele elfogadva
- Target release: `1.1.0` (Score); a webprojekt saját kiadása külön döntés
- Created / Last reviewed: `2026-11-30` / `2026-12-02`
- Roadmap: [ROADMAP.md](../../ROADMAP.md)

## Release-előkészítés — 2026-12-02

A `v1.1.0` megjelent a `7cee8fd` commitról. Mindkét tagelt build sikeres,
a tulajdonos a publikált csomagot kipróbálta és elfogadta. Az alábbi
munkajegyzetek történeti állapotokat is őriznek; a lezárási eredmény a
[PLAN-011](synchronized_python_runtime_upgrade.md) elején található.

- Score 1.1.0: a tulajdonos a csomagot végigpróbálta és elfogadta.
  A `ca6b886` release commiton 657 helyi teszt, Windows CI `46847541984`
  és Linux CI `46847542072` sikeres. A kiadási dátum 2026-12-02.
  Új teljesítménykövetelmény vagy optimalizálási feladat nem release-feltétel.

- Score: `4a6d094`, Windows CI `46836523662`, Linux CI `46836523528`
  (Ubuntu 26.04 runner, 24.04 build és külön 24.04 startup). A Tier Board
  görgetősáv-javítását a tulajdonos kézzel elfogadta.
- Web: `v0.1.3`, stabil deploy-manifest `f0cd64b`; a VM újraindítása után
  a Python 3.15.2-es konténer egészséges, az API és a liveness LAN-ról válaszol.
- PC: mindkét projekt kézzel indult a globális 3.15.2-vel. A 3.10.5 és 3.11.9
  jóváhagyott eltávolítása sikeres; a próba-venv a Lomtárba került. A launcher
  csak 3.15.2-t listáz; a `pip check`, 657 Score- és 6 backendteszt zöld.
- Következő elfogadott minor scope: 1.2.0 desktop onboarding. A Score 1.1.0
  verziómetaadatainak előkészítése nem main-merge, tag vagy publikáció.

Ez a PLAN-011 végrehajtási melléklete, nem új feature vagy önálló terv.
A checkboxok végrehajtási bizonyítékot jelentenek, nem puszta szándékot.
Az első felmérés read-only volt; az alábbi napló már a jóváhagyott ideiglenes
tesztkörnyezet létrehozását is tartalmazza. A későbbi jóváhagyott
eltávolítást és webdeployt a fenti összefoglaló rögzíti.

## Végleges helyi állapot — tulajdonosi követelmény

A folyamat végén egyetlen helyi Python-telepítés és egy globális környezet
maradhat. A venv-ek csak átmeneti bizonyítási eszközök: eltávolításuk külön
lezárási feltétel. Függőségütközést nem fedhetünk el véglegesen hátrahagyott
környezetekkel. A web Docker-runtime-ja nem PC-s tesztvenv, továbbra is külön
üzemeltetési egység. A régi Pythonokat csak minden fogyasztó igazolása után töröljük.

## 1. Ellenőrzött kiinduló állapot — 2026-11-30

| Terület | Megfigyelt állapot | Bizonyíték / korlát |
| --- | --- | --- |
| Score | `main`, `0503239`, app 1.0.1, tiszta worktree | pyproject és git |
| Score helyi Python | 3.11.9, globális telepítés, nem venv | `sys.prefix == sys.base_prefix` |
| Másik helyi Python | 3.10.5 x64 | `py -0p`, `py -3.10 --version` |
| Parancsfeloldás | python és pip a Python311 telepítésre, py a Windows launcherre mutat | `Get-Command` |
| Score CI | Python 3.11.9; Linux Ubuntu 24.04 | mindkét build + download-metrics workflow |
| Score runtime lock | PyQt6 6.11.0, Qt 6.11.1, sip 13.11.1, requests 2.34.2 | requirements-release.txt; helyi verziók egyeznek |
| Build/test lock | PyInstaller 6.21.0, hooks 2026.6, pytest 9.1.1; pip 26.2 és setuptools 79.0.1 külön a CI-ben | requirements-build.txt és workflow-k |
| Web checkout | `D:\Akihabarai-Konyvespolc-Weboldal`, main, `8285f63`, tiszta | csak olvasva; nincs módosítás |
| Web runtime | `python:3.13-alpine`, digest `399babc8b49529dabfd9c922f2b5eea81d611e4512e3ed250d75bd2e7683f4b0` | Dockerfile; nem bizonyítja a tényleges deploymentet |
| Web függőségek | FastAPI 0.141.1, uvicorn 0.52.1, pydantic 2.13.4 / core 2.46.4 | backend requirements és lock |
| Web CI | Python 3.13, ubuntu-latest; külön frontend/browser/container jobok | quality.yml, container-image.yml |
| VM host | Debian 13.6 (trixie), Python 3.13.5 | működő, szigorú hostkey-ellenőrzésű SSH |
| Docker / Compose | Docker service aktív; Compose v5.4.0 | systemctl és compose version; Engine-verzió nem olvasható |
| Futó web health | helyi 8080 porton `/healthz`: ok; `/api/health`: status ok, service akihabarai-konyvespolc, apiVersion 0.1 | SSH-n futtatott curl; nem teljes UI- vagy LAN-teszt |
| Konténer runtime / image | még nem igazolt | docker API permission denied; nincs Engine-verzió, aktív digest vagy konténeren belüli Python-bizonyíték |
| VS Code / venv-ek | teljes leltár még nincs | a célzott fájlkeresés nem talált projektbeállítást; ez nem bizonyítja, hogy nincs máshol |

A Debian host Pythonját nem cseréljük. A web runtime konténeres;
a host Python 3.13.5 verziója most igazolt, de nem azonos a konténer
Python-verziójával. A user-szintű csomagok régi leírása nem teljes aktuális
leltár. Más helyi projektek fogyasztói sem felmértek.

### VM-kapcsolat helyreállítása

Az `akihabarai-vm` Windows OpenSSH-alias frissítve, a VM termináljában
ellenőrzött ED25519-ujjlenyomat egyezik a korábban megbízható kulccsal.
A kapcsolódás `BatchMode=yes`, `StrictHostKeyChecking=yes` mellett sikeres.
Az aktuális IP kizárólag a helyi SSH-konfigurációban marad, nem a repositoryban.
Nem történt hostkey-ellenőrzés megkerülése, sudo vagy VM-szolgáltatásmódosítás.
A jelenlegi SSH-user nem tagja a docker csoportnak; a Docker sockethez
hozzáférést nem bővítettük. A docker csoportba felvétel nem szükséges automatikus
következő lépés: előbb jóváhagyott, célzott read-only ellenőrzési mód kell.

## 2. Céljelöltek és kötelező döntési kapuk

- A hivatalos [Python kiadási lista](https://www.python.org/downloads/source/)
  és [3.15.2 release](https://www.python.org/downloads/release/python-3152/)
  alapján a mostani jelölt **3.15.2**. Ez nem végleges lock: a tényleges
  migráció napján a legfrissebb stabil 3.15.x-et újra ellenőrizzük.
- Standard GIL-es x64 CPython; free-threaded, prerelease, ARM és ABI-váltási
  kísérlet nem scope. Azonos feature-vonal a két projektben; eltérő patch
  csak dokumentált kompatibilitási indokkal és tulajdonosi döntéssel.
- [Ubuntu 26.04 runner GA](https://github.com/actions/runner-images/issues/14747):
  explicit `ubuntu-26.04` a cél, nem mozgó `ubuntu-latest`.
- **Linux kapu:** a jelenlegi termékszerződés Ubuntu 24.04 x64. Újabb buildhost
  glibc/ABI-követelménye nem maradhat rejtett. Megvizsgálandó a 26.04 CI-host
  mellett megőrzött 24.04 buildkörnyezet, külön 24.04 runtime smoke-kal.
  Ha csak 26.04 minimum mellett működik, az támogatásszűkítés: külön owner-
  döntés kell, nem automatikus következmény. A Debian VM-próba ezt nem helyettesíti.
- **Windows kapu:** a [PyInstaller changelog](https://www.pyinstaller.org/en/latest/CHANGES.html)
  2026-11-30-i állapotában a Python 3.15 `python3t.dll` / `abi3.abi3t`
  gyűjtési javítás még „Next Release” alatt van. A PyPI-n elérhető legfrissebb
  kiadás 6.22.3, a lock 6.21.0. Nem állítjuk, hogy a javítás kiadott vagy
  nálunk biztosan szükséges; a választott PyQt/sip wheel-ekkel külön EXE-próba
  szükséges. Nem oldjuk fel a kaput nem kiadott toolchain vak használatával.
- A PyPI-metaadat szerint most PyQt6 6.12.1, sip 13.13.1 és pydantic_core
  2.50.5 érhető el; siphez van cp315 Windows/Linux, core-hoz musllinux x64
  wheel is. Ez nem a jelenlegi lockok kompatibilitási bizonyítéka. Abi3 és
  pure-Python wheel is lehet megfelelő; a cp315 fájlnév hiánya önmagában nem hiba.
  A teljes függőségi gráfot célplatformon kell feloldani és importálni.

## 3. Végrehajtási sorrend és kilépési feltételek

### A — Baseline és visszaállási pont, minden változtatás előtt

- [x] Score/web repository és a PC alap Pythonjainak read-only felmérése.
- [ ] Friss git/CI-állapot, Score v1.0.1 csomag és SHA-256, web aktív és utolsó
  működő image-digest, valamint deployment-állapot biztonságos rögzítése.
- [ ] PC Python/PATH/launcher/VS Code/venv/ütemezett feladatok fogyasztói leltára;
  más projektek ellenőrzése csak egyeztetett könyvtárakban, titkok kiolvasása nélkül.
- [x] VM SSH-elérés és hostkey igazolva; host OS/Python, Compose és Docker
  szolgáltatásállapot ellenőrizve; web liveness/API-health válaszol.
- [ ] Jóváhagyott hozzáféréssel Docker Engine, aktív/utolsó működő image-digest,
  konténer Python/Alpine/OpenSSL és telepített backend-függőségek leltára.
  A teljes docker inspect és .env/credential tartalom kiolvasása nem szükséges;
  csak célzott mezők, titkok nélkül. Jelenleg socket-jogosultság hiányzik.
- [x] Score Python 3.11.9 baseline: **657 passed in 33.90s**, offscreen, 2026-11-30.
- [ ] Web saját baseline tesztjei.

### B — Scope és kompatibilitási próba

- [ ] Tulajdonossal kiválasztott pontos Python/toolchain és Linux runtime-stratégia.
- [x] A tulajdonos jóváhagyásával a friss `main` (`0503239`) alapján létrejött
  a `release/1.1.0` integrációs ág; az előkészítő dokumentáció ezen folytatódik.
- [x] Megnyílt a `feature/1.1.0/python-runtime-upgrade` a `b8838a7` release-
  alapból; mainen nincs runtime-fejlesztés.
  A Linux-rész külön release-feature ágra is bontható, csak a Python-rész
  release-integrációja után. A web saját repositoryszabályai és jóváhagyása szerint indul.
- [x] Python 3.15.2 standard x64 side-by-side telepítve, hivatalos telepítő
  SHA-256 és érvényes PSF Authenticode-aláírás ellenőrizve. PATH, pip és a régi
  Pythonok változatlanok. A launcher alapértelmezése helyi `py.ini`-vel
  átmenetileg 3.11-re rögzítve, hogy az új regisztráció ne váltson váratlanul.
- [x] Ideiglenes Score venv: `build/runtime-1.1.0/venv`, system-site-packages nélkül.
- [ ] Webes tesztkörnyezet külön létrehozása; a meglévő runtime még változatlan.
- [ ] Teljes dependency resolve és `python -m pip check`, QtCore/Gui/Widgets,
  HTTPS/SSL, PyInstaller, FastAPI/pydantic import az adott célkörnyezetben.
  Windows, Linux glibc és Alpine musl bizonyíték külön szükséges.
- [ ] Hiányzó wheel vagy DLL-hiba esetén megállás és tervpontosítás;
  nincs véletlen source-build, timeoutemelés vagy tesztkikapcsolás.

### C — Score implementáció és platformbizonyíték

- [ ] Minimum szükséges dependency-frissítések és lockok, pyproject deklarált
  Python-támogatása, minden Python-pin (a metrikaworkflow is), tooling pin-ek.
  Nem állítunk támogatottnak régi Pythont pusztán a régi `>=3.11` alapján.
- [ ] SBOM generálás és installed-lock validáció; runtime/source manifestek,
  forrásarchívumok/hash-ek, licenc/notices és Windows runtime provenance
  felülvizsgálata. Történeti baseline-bizonyítékot nem írunk át új mérésnek.
- [ ] Ubuntu csomaglista, spec/audit és portable validator felülvizsgálata;
  a támogatott runtime-hoz helyes fájlnevek, csomagolás és dokumentáció.
- [ ] Teljes `QT_QPA_PLATFORM=offscreen` pytest, köztük a teljes felhasználói
  workflow-k; a régi tesztszám nem célérték, a tesztkészlet nem szűkülhet.
- [ ] Windows/Linux onefile build, portable/legal validáció, startup-readiness
  és mesterséges natív crash teszt. Windows három indulás, változatlan 15 s
  kapu; a supervisor és crash-evidence nem kerülhető meg.
- [ ] Új környezetben ellenőrizhető import-/startup workflow regresszió helyben
  a push előtt; utána platform-CI. Valódi AniList helyett mock/fake a CI-ben.
- [ ] Kézi csomagpróba: HU/EN, pontozás/profilmix, Online/Offline, kártyák,
  szerkesztés, képexport, másolás, mixed-DPI és táblázatstabilitás.

### D — Webprojekt külön változtatása

- [ ] Saját célverzió/scope és branch jóváhagyása; nincs Score-integráció vagy
  frontend stack-váltás e karbantartás ürügyén. Node-frissítés nem automatikus scope.
- [ ] Backend dependency/test lock, Python CI és Docker base tag + ellenőrzött
  digest összehangolása. `pydantic_core` Alpine/musl külön kapu.
- [ ] Backend coverage, frontend/browser tesztek, konténer build és nem-root
  startup; `/`, `/score`, `/api/health`, `/healthz` és Docker health ellenőrzés.
- [ ] Saját CI zöld, majd külön jóváhagyott explicit digestes VM-próba és LAN
  kézi elérés. A CI nem deployol SSH-val, nincs `latest`-re támaszkodás.

### E — PC végleges átállítása, utolsó lépésként

- [ ] Új VS Code interpreterek, venv-ek és indítók bekötése; friss terminálban
  `python --version`, `py -0p`, `python -m pip --version`, `sys.executable`
  és `Get-Command` ellenőrzés. A pip ugyanahhoz az interpreterhez tartozzon.
- [ ] Mindkét projekt és minden feltárt régi-Python-fogyasztó igazoltan működik.
- [ ] Régi 3.10/3.11 eltávolítás előtt pontos uninstall-célok és visszaállás
  tulajdonosi jóváhagyása. Nem törlünk kézzel általános Python-könyvtárakat.
- [ ] Eltávolítás után új terminál/VS Code és ismételt projektindítás;
  Python311-be mutató elavult PATH/launcher/indító nem marad.
- [ ] Ideiglenes venv és tesztanyagok ellenőrzött takarítása; a helyi `py.ini`
  3.11-rögzítésének rendezése. Végállapot: egy telepítés, egy globális környezet.

### F — Integráció és lezárás

- [ ] Feature-szintű helyi tesztek és CI után owner által jóváhagyott integráció
  a release ágba; ott ismét teljes releváns regresszió és platform-CI.
- [ ] Konkrét commitok, verziók/digestek, teszt- és buildriportok, kézi átvétel
  a PLAN-011-ben rögzítve. Következő minor terve: meglévő 1.2.0 onboarding.
- [ ] Csak release-előkészítéskor végleges 1.1.0 verzió; changelog addig
  Unreleased. Main-merge/push, tag, release és web deployment külön engedély.

## 4. Megállás és visszaállítás

### Supervisor-javítás — az alábbi korábbi hibamegfigyelés lezárása

A Windows venv redirector `CreateProcess`-szel delegál; a korábbi
`DEBUG_ONLY_THIS_PROCESS` ezért csak az indítót figyelte.
[CPython forrás](https://github.com/python/cpython/blob/v3.15.2/PC/venvlauncher.c),
[Windows process creation flags](https://learn.microsoft.com/en-us/windows/win32/procthread/process-creation-flags).
A javítás `DEBUG_PROCESS` folyamatfa-követés, PID-enkénti handle-kezeléssel;
a gyökérfolyamat returncode-ja megmarad. A crashing/healthy delegált gyermek
és a tiszta kilépés külön regressziót kapott. Teljes offscreen tesztek:
Python 3.15.2 **659 passed in 34.26s**, Python 3.11.9 **659 passed in 31.68s**.
A korábbi hibás teszt változatlan elvárással sikeres. Csomagolt és CI-próba
eredménye még külön rögzítendő. Az EXE első újraépítése a régi tesztfájl
felülírásánál WinError 5 hibát adott; a javított build külön `fixed-dist` célba készül.

A javított `fixed-dist` build elkészült; friss naplókönyvtáras offscreen
packaged startup és native crash workflow **PASS** (JSON-ok:
`build/runtime-1.1.0/fixed-startup.json`, `fixed-native-crash.json`).
A régi smoke-ból megmaradt, pontos teszt-EXE útvonalra szűrt folyamatokat
leállítottuk; más felhasználói apphoz nem nyúltunk. CI a feature-push után fut.

Utólagos bizonyíték: `703ccaa` feature Windows-CI `46416681426` és Linux-CI
`46416681653` sikeres. A tulajdonos VS Code-ból a 3.15-ös venv launcherével
indítást igazolt, majd a supervisor-javítás release-integrációját jóváhagyta.
Ez nem teljes kézi funkcionális átvétel és nem az összes migrációs kapu lezárása.

### Új interpreteres Windows-próba — 2026-11-30

- Python 3.15.2 standard GIL-es x64, izolált venv. pip 26.2 és setuptools
  79.0.1 (CI-pin) sikeresen települt. A jelölt csomagok a régi locknak
  felelnek meg, sip 13.13.1 és MarkupSafe 3.0.4 kivételével.
- `pip check` és QtCore/Gui/Widgets, SSL, PyInstaller import sikeres.
- Teljes offscreen regresszió: **656 passed, 1 failed in 32.21s**.
  A `test_windows_native_fatal_fault_creates_minidump_in_isolated_process`
  külön ismétlésben is elbukik: a venv Python-indítón keresztül felügyelt
  folyamat access violationnel kilép, de a supervisor nem kap második esélyű
  kivételeseményt/dumpot. Ugyanaz az új base interpreter közvetlenül felügyelve
  helyes `0xC0000005` kódot és dumpot ad. Az indító/delegálás út külön vizsgálandó;
  a tesztet nem hagyjuk ki és nem állítjuk teljesen zöldnek a migrációt.
- A meglévő spec alapján PyInstaller 6.21.0-val külön onefile EXE épült;
  offscreen packaged readiness és packaged native crash workflow **PASS**.
  Ez egy helyi startup-próba, nem három CI-futás vagy kézi GUI-átvétel.
- Helyi anyagok: `build/runtime-1.1.0/` (installer/log, venv, pyinstaller,
  dist, startup.json, native-crash.json). A korábbi dist csomag nem felülírt.
- Következő kapu: a venv-es supervisor regresszió oka és javítása, majd teljes
  tesztismétlés. A repo lockok és CI még nem frissültek, nincs migrációs CI-push.

Első Windows x64 Python 3.15 binary-only pip dry-run: a régi lockban sip
13.11.1 és MarkupSafe 3.0.3 nem oldható fel. Memóriabeli jelöltcserével sip
13.13.1 és MarkupSafe 3.0.4 mellett a teljes készlet feloldható, a többi
lock megtartásával. Ez elérhetőségi próba, nem működési bizonyíték; Qt/PyQt
frissítés szükségességét nem igazolja. A CI setuptools-pinjét külön vizsgáljuk.
Következő lépés az izolált interpreter és toolchain-próba, a régi globális
környezet érintése nélkül. A Linux- és webkapuk továbbra is nyitottak.

Baseline teszthiba esetén előbb annak oka tisztázandó. Python/wheel/toolchain
inkompatibilitásnál a régi környezet és kiadott csomag marad használható;
nem választunk csendben régebbi célvonalat vagy gyengébb Linux-támogatást.
Webnél az aktív és utolsó működő digest megmarad; rollback külön jóváhagyott
művelet. PC-n a régi interpreter csak E után távolítható el. Törlés után
visszaálláshoz újratelepítés és régi lockból új környezet szükséges, nem puszta PATH-csere.

## 5. Következő tulajdonosi döntések

1. A cél Python pontos verziója a végrehajtás napján és a Windows toolchain kapu.
2. Ubuntu 24.04 runtime megőrzése 26.04 CI-host mellett, vagy külön jóváhagyott
   minimumváltás. Az előbbi a kompatibilitást őrző első vizsgálandó út.
3. Webprojektes kiadás és deployment időpontja; jóváhagyott Docker read-only
   ellenőrzés a hiányzó konténer/runtime/digest bizonyítékhoz.
4. PC telepítési/eltávolítási időablak és más Python-fogyasztók vizsgálati köre.
