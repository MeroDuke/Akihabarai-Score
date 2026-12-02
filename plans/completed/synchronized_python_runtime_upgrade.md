# Szinkronizált Python runtime-frissítés

- Plan ID: `PLAN-011`
- Status: `completed`
- Target release: `1.1.0`
- Type: `reliability`
- Priority: `medium`
- Created: `2026-09-29`
- Last reviewed: `2026-12-02`
- Roadmap: [`ROADMAP.md`](../../ROADMAP.md)

## Lezárás — 2026-12-02

- Score: [v1.1.0](https://github.com/MeroDuke/Akihabarai-Score/releases/tag/v1.1.0),
  commit `7cee8fd`. 657 helyi teszt, sikeres tagelt Windows CI
  `46877310611` és Linux CI `46877310481`, köztük Ubuntu 24.04 indítási próba.
  A tulajdonos a publikált csomagot letöltötte, kipróbálta és elfogadta.
- Web: stabil `v0.1.3` Python 3.15.2-vel, sikeres CI és VM-újraindítási próba.
- PC: egyetlen globális Python 3.15.2; 3.10/3.11 eltávolítva, próba-venv
  a Lomtárban. A Score és a web backend helyi tesztjei zöldek.
- Nem vezettünk be új teljesítménycélt; a Linux runner 26.04, a build és a
  referencia-indítás 24.04 maradt. A részletes bizonyítékokat a checklist őrzi.

## Probléma

Az Akihabarai Score fejlesztői és CI baseline-ja Python 3.11.9. A fejlesztői
gépen Python 3.11 és 3.10 található. A kapcsolódó Akihabarai Könyvespolc
webprojekt Docker runtime-ja jelenleg Python 3.13 Alpine. A különböző
baseline-ok idővel növelik a kompatibilitási és karbantartási költséget.

Az `1.0.0` után mindkét projektet és a fejlesztői PC-t ugyanarra a bizonyított,
akkor legfrissebb stabil Python-vonalra kell frissíteni.

## Cél

- A Score CI, helyi fejlesztői környezet és csomagolt runtime egységesítése.
- A webprojekt Python runtime-jának összehangolt frissítése külön, saját
  repository-változtatásban.
- A fejlesztői gép Python-verziójának csak a projektkompatibilitás bizonyítása
  után történő frissítése.
- A PC alapértelmezett interpreterének, PATH-jának, launcherének, pipjének és
  VS Code környezeteinek összehangolása; a régi Pythonok végső eltávolítása.

## Nem cél

- Python prerelease használata.
- A Python frissítése az `1.0.0` előtt.
- Egy ma ismert patch-verzió előre történő beégetése.
- A régi helyi Python-verziók eltávolítása az új környezet bizonyítása előtt.

## Jelenlegi állapot és várható cél

2026. október 19-i ellenőrzés: a PC alapértelmezett Pythonja 3.11.9, mellette
3.10.5 is telepítve van. A Score CI-je pontosan 3.11.9-et és explicit Ubuntu
24.04-et használ. A webprojekt Docker-alapja digesttel rögzített
`python:3.13-alpine`, a Python CI-je 3.13; runnerjei `ubuntu-latest` címkét
használnak. A VM SSH-n nem volt elérhető, ezért a ténylegesen futó konténer
patch- és Alpine-verziója még ellenőrzendő.

A Python 3.10 támogatása 2026-10-01-én lejárt; a 3.11-é 2027 októberéig,
a 3.13-é 2029 októberéig tart. Az ág támogatása nem teszi naprakésszé a régi
3.11.9 javítóverziót. A Python 3.15.0 végleges kiadása 2026-10-09-én jelent
meg, majd körülbelül kéthavonta hibajavító kiadások várhatók:

- <https://devguide.python.org/versions/>
- <https://www.python.org/downloads/release/python-3119/>
- <https://peps.python.org/pep-0790/>

Az `1.0.0` 2026-10-19-én megjelent; tulajdonosi döntés alapján az `1.1.0`
tartalma ez a környezetfrissítés. A javasolt célablak 2026 december–2027 január,
nem merev kiadási határidő. A migráció várható célvonala
**Python 3.15 legfrissebb akkori stabil patch kiadása**. A pontos verziót a
végrehajtás napján kell kiválasztani; nem szabad most `3.15.0`-ra vagy egy
feltételezett patch-számra rögzíteni.

Az `ubuntu-latest` 26.04-re átirányítása 2026-10-19 és 2026-11-19 között
nem a 24.04 runner megszüntetése. Az Ubuntu 24.04 normál biztonsági támogatása
2029 májusáig tart; ez nem garantál azonos GitHub runner-élettartamot.

- <https://github.com/actions/runner-images/issues/14748>
- <https://ubuntu.com/about/release-cycle>

A PyInstaller 6.21.0 óta hivatalosan támogatja a Python 3.15-öt:
<https://pyinstaller.org/en/latest/CHANGES.html>

Ez szükséges, de nem elégséges bizonyíték: a lockolt PyQt6, Qt, sip,
teszteszközök és mindkét projekt összes runtime-függőségének kompatibilitását a
migrációkor külön ellenőrizni kell.

## Tervezett megoldás

Részletes, kapuzott végrehajtási sorrend és a 2026-11-30-i read-only felmérés:
[1.1.0 migrációs checklist](release_1_1_0_execution_checklist.md).
A végrehajtás a tulajdonos kérésére megkezdődött. A korábbi felmérés nem
telepítési, eltávolítási, VM-deployment vagy release-engedély. A checklist jelenlegi
céljelöltje Python 3.15.2 (standard, GIL-es x64); végrehajtáskor újraellenőrzendő.

1. A végrehajtáskor újra meghatározzuk a legfrissebb stabil CPython-kiadást és
   ellenőrizzük a függőségi támogatást.
2. Az új Pythont a PC-n először side-by-side telepítjük; a 3.11 környezet
   megmarad visszaállási pontnak.
3. Frissítjük és újrageneráljuk a Score dependency lockokat, SBOM-ot,
   provenance- és compliance-adatokat.
4. Lefuttatjuk a teljes helyi teszt-, build-, startup- és crash workflow-t.
5. A Score Windows CI-jét az új pontos verzióra, Linux CI-jét pedig az új
   pontos verzióval kompatibilis explicit Ubuntu 26.04 runnerre rögzítjük.
6. A webprojekt külön változtatásban ugyanarra a Python feature-vonalra és
   kompatibilis patchre áll át, beleértve a Docker base image digestjét.
7. Újralétrehozzuk az érintett virtuális környezeteket, beállítjuk a VS Code
   interpreterét és ellenőrizzük a `python`, `py`, `pip`, PATH és indítók
   feloldását új terminálból is.
8. Felmérjük a régi interpreterek más helyi fogyasztóit. Mindkét projekt és az
   érintett eszközök bizonyítása után eltávolítjuk a régi 3.10 és 3.11
   telepítéseket, majd ismét ellenőrizzük az indítást. A Debian host
   rendszer-Pythonját nem cseréljük: a webalkalmazás runtime-ja konténeres.

## Platform- és kompatibilitási szempontok

- Windows: python.org telepítő/launcher, PyQt és PyInstaller wheel-ek,
  Microsoft runtime provenance.
- Linux: GitHub runner, PyInstaller build, Qt rendszerkönyvtárak.
- Ubuntu 26.04-en buildelt bináris indítása a támogatott Linux referencia-
  környezetben; a magasabb build-baseline nem szűkítheti észrevétlenül a támogatást.
- Web: Alpine/musl wheel- és buildkompatibilitás, Docker image digest.
- A Score és a webprojekt összehangolt célvonalat kap, de külön repositoryban,
  külön teszt- és rollback-bizonyítékkal változik.

## Tesztstratégia

- Az összes unit, low-level és end-user workflow teszt az új interpreterrel.
- Windows és Linux PyInstaller build, native inventory és portable validáció.
- Csomagolt startup smoke és mesterséges natív crash workflow mindkét platformon.
- A webprojekt teljes backend tesztje és konténeres startup/healthcheck tesztje.
- Side-by-side helyi manuális indítás, mielőtt a gép alapértelmezett Pythonja
  megváltozik.

## Elfogadási feltételek

- [ ] A kiválasztott verzió a migráció napján stabil, nem prerelease Python.
- [ ] A Score összes közvetlen és csomagolt függősége támogatja.
- [ ] A Windows és Linux onefile build, startup és crash diagnosztika sikeres.
- [ ] A webprojekt kompatibilis runtime-ra frissült és saját CI-je zöld.
- [ ] A fejlesztői PC side-by-side frissítése és manuális ellenőrzése sikeres.
- [ ] A `python`, `py`, `pip`, VS Code és projektindítók az új környezetet használják.
- [ ] A régi helyi Pythonok fogyasztóit felmértük, a 3.10/3.11 eltávolítása után
  mindkét projekt és az érintett eszközök ellenőrzése sikeres.
- [ ] Az Ubuntu 26.04 CI és a csomagolt Linux build referencia-környezeti próbája sikeres.
- [ ] A releváns helyi tesztek sikeresek.
- [ ] A releváns CI/CD workflow-k sikeresek.
- [ ] A dokumentáció és a roadmap frissült.

## Kockázatok és visszaállítás

Hiányzó bináris wheel, PyInstaller hook-regresszió, Qt plugineltérés vagy Alpine
musl inkompatibilitás jelentkezhet. A 3.11-es Score és a webprojekt korábbi
Docker digestje visszaállási pont marad, amíg az új baseline mindkét projektben
nem bizonyított.

## Nyitott kérdések

- Pontosan melyik 3.15.x kiadás lesz stabil a végrehajtás napján?
- Azonos patch-verzió szükséges-e a desktop CI-ben és az Alpine image-ben, vagy
  elegendő az azonos 3.15 feature-vonal?
- Mikor változzon meg a PC `py` launcherének alapértelmezett interpretere?

## Döntési napló

| Dátum | Döntés | Indoklás |
| --- | --- | --- |
| 2026-09-29 | A migráció csak az 1.0.0 után indul. | Az 1.0.0 stabil baseline-ját nem terheljük interpreterváltással. |
| 2026-09-29 | A várható cél Python 3.15 legfrissebb stabil patch kiadása. | 2027 tavaszán ez lesz a legfrissebb stabil feature-vonal; a patch-számot végrehajtáskor kell rögzíteni. |
| 2026-09-29 | A Score, a webprojekt és a PC összehangoltan, de bizonyítékvezérelten frissül. | A közös baseline csökkenti a környezeti eltérést, a külön rollback megőrzi a biztonságot. |
| 2026-10-07 | Az Ubuntu 26.04 Linux runnerre váltás ennek a tervnek a része lett. | Az image nem biztosítja a jelenlegi, rögzített Python 3.11.9-et; az 1.0.0 ezért explicit Ubuntu 24.04-en marad, a két baseline együtt frissül. |
| 2026-10-19 | A terv elfogadva az `1.1.0` tartalmaként. | A környezetkarbantartás megelőzi a tracinget; javasolt célablak 2026 december–2027 január. |
| 2026-10-19 | A PC eszközbekötése és a régi Pythonok végső eltávolítása a scope része. | Nem elég a repositoryk verziószámait átírni; működő és rendezett fejlesztői gép is szükséges. |

## Megvalósítási napló

2026-12-02: az `a896917` Python 3.15.2-es CI-átállás tulajdonosi
jóváhagyással az integrációs ágba került. Feature-CI: Windows
`46827006140`, Linux `46827006149`, letöltési metrikák `46827006065`,
mind sikeres. Az Ubuntu runner továbbra is 24.04.

2026-12-02: a `feature/1.1.0/python315-ci` ágon a Windows/Linux build és
a letöltésimetrika-workflow Python 3.15.2-re rögzítve. Az Actions
python-versions manifestben a standard x64 build Windows és Ubuntu 24.04
célra is megtalálható. Az Ubuntu runner és az alkalmazásverzió változatlan;
az Ubuntu-váltás külön lépés, a 24.04 runtime ellenőrzésével.

2026-11-30: a tulajdonos jóváhagyásával az `ed9de40` Tier Board-javítás
és az alapjául szolgáló `80d5d50` lockfrissítés integrálva a `release/1.1.0`
ágba. A fix commit Windows- és Linux-CI-je sikeres. A CI Python- és
Ubuntu-baseline-ja egyelőre változatlan.

A Tier Board reflow javítása a frissített sip 13.13.1 és MarkupSafe 3.0.4
lockokra épül. Átméretezésnél a kártyák Qt-szülője változatlan marad;
a regressziós teszt az új tördelést és a szülőváltás hiányát is ellenőrzi.
A korábbi Linux segfault megszűnését ismételt Linux CI igazolhatja.

2026-11-30: külön `feature/1.1.0/python315-dependencies` ág a `16bb55c`
release-alapból. Csak sip 13.13.1 és MarkupSafe 3.0.4 lockolása, runtime-leltár
és aktuális compliance-leírások összehangolása. A sip wheel BSD-2-Clause
metaadata/licencfájlja ellenőrzött; történeti 0.23.0 audit nem átírva.
Új lockkal Python 3.15 teljes offscreen regresszió **659 passed in 30.87s**,
installed-lock/SBOM validáció sikeres. Python/Ubuntu CI-pin még nem változott.
Párhuzamosan a release `46417668824` Linux-CI-je a régi függőségekkel
segfaultolt a `TierBoardWidget._refresh_tier_row` hívásnál, pytest-qt esemény-
feldolgozás közben. Ez nem a dependency-ág eredménye; az ok még nem bizonyított,
nem tekintjük a függőségfrissítéssel automatikusan javítottnak.

2026-11-30: a `703ccaa` supervisor-javítás feature-CI-je sikeres:
[Windows](https://github.com/MeroDuke/Akihabarai-Score/actions/runs/46416681426),
[Linux](https://github.com/MeroDuke/Akihabarai-Score/actions/runs/46416681653).
A tulajdonos a Python 3.15 tesztkörnyezettel VS Code-ból indította az appot,
sikeres indulást igazolt és jóváhagyta a release-integrációt. A javítás
`release/1.1.0`-ba merge-elve; ez nem a teljes Python-/Linux-/web-/PC-migráció
lezárása. Main és alkalmazásverzió változatlan.
A `276342d` release-merge után teljes Python 3.15 offscreen regresszió:
**659 passed in 30.45s**, verzióvalidáció sikeres (alkalmazás továbbra is 1.0.1).
Release-CI a push után külön ellenőrzés.

2026-11-30: a venv-supervisor hiba javítva: `DEBUG_PROCESS` teljes folyamatfa,
PID-enkénti process handle, gyökérfolyamat kilépési kódjának megőrzése.
CPython venvlauncher forrása igazolja a delegált CreateProcess indítást.
A korábban hibás teszt és két új delegálási regresszió zöld;
teljes offscreen teszt Python 3.15.2 alatt **659 passed in 34.26s**,
Python 3.11.9 alatt **659 passed in 31.68s**. A csomagolt újrapróba és CI
eredménye külön kerül rögzítésre; tesztet nem kapcsoltunk ki.

A javított Python 3.15.2 EXE helyi startup- és natív crash-workflow-ja PASS;
a minidump és summary létrejött. Feature-CI a zöld lokális próbák után indul.

2026-11-30: tulajdonosi engedéllyel Python 3.15.2 és ideiglenes izolált Score
venv létrejött, régi globális környezet megtartva. Végállapotként egy helyi
telepítés és egy globális környezet kötelező; az ideiglenes venv-ek törlendők.
Importok és pip check sikeres; regresszió 656 passed / 1 failed (venv-es
Windows natív supervisor), külön EXE-build és packaged startup/crash PASS.
Részletek és reprodukálható bizonyítékhatár a checklistben; nincs teljes
zöld migráció, lock/CI-váltás vagy régi interpreter eltávolítás.

2026-11-30: végrehajtás megkezdve; ág `feature/1.1.0/python-runtime-upgrade`,
a `b8838a7` release-alapból. Python 3.11.9 offscreen baseline:
**657 passed in 33.90s**. Python 3.15 Windows x64 binary-only dry-runban
a jelenlegi lock sip 13.11.1-nél, majd MarkupSafe 3.0.3-nál elakad.
Csak memóriabeli jelöltcserével (sip 13.13.1, MarkupSafe 3.0.4) a teljes
runtime/build csomagkészlet feloldható. Ez nem interpreteres/EXE-bizonyíték;
lock, telepítések és CI változatlan. A probe új setuptools-t választott,
a CI 79.0.1 pinjét külön ellenőrizni kell.

2026-11-30: tulajdonosi jóváhagyással létrejött a `release/1.1.0` integrációs
ág a friss stabil mainből (`0503239`). A fejlesztési ágak innen nyílnak és
ide integrálódnak. A végleges 1.1.0 verzió csak release-előkészítéskor kerül
be; main-merge és publikálás külön jóváhagyás marad. A terv `accepted`,
runtime-implementáció még nem indult.

2026-11-30: read-only repo-/PC-felmérés és hivatalos kiadási források
ellenőrzése kész; részletek a kapcsolt checklistben. A kezdeti timeout után
az SSH-alias a tulajdonos által megadott új DHCP-címre frissítve, a hostkey
igazolva; Debian 13.6, host Python 3.13.5, Compose 5.4.0, aktív Docker service
és válaszoló web health endpointok ellenőrizve. Docker socket-jogosultság
hiányában a konténer Pythonja, aktív image-digestje és az Engine-verzió még
nem igazolt. Implementáció nem indult, alkalmazás-runtime és telepítések
nem változtak; kizárólag a helyi SSH-kapcsolat konfigurációja frissült.
