# Changelog

A projekt fontosabb változásainak összefoglalója.

## [1.1.0] - 2026-12-02

### Changed

- A Windows- és Linux-csomag Python 3.15.2-t tartalmaz; a forrásból
  telepítés Python 3.15.x-et igényel. A PyQt6 és a Qt verziója változatlan.
- A Linux CI Ubuntu 26.04-es runnerre váltott. A csomag továbbra is Ubuntu
  24.04-en készül, és külön, friss 24.04-es konténerben ellenőrizzük az indulását.

### Fixed

- A Tier Board átméretezésekor a kártyák nem válnak átmenetileg önálló
  ablakokká; csak a rácson belüli helyük változik.
- A Tier Board sorai függőleges görgetősáv mellett is kitöltik a látható
  szélességet. A képexport a teljes táblát másolja, a görgetősáv nélkül.

- A Windows natív crash-supervisor a delegált gyermekfolyamatokat is követi,
  így a virtuális környezet Python-indítóján keresztül futó interpreter
  összeomlásáról is készülhet minidump. A gyökérfolyamat kilépési kódja megmarad.

## [1.0.1] - 2026-11-01

### Added

- README-jelvények a stabil kiadáshoz, platformtámogatáshoz, HU/EN felülethez,
  GPL-3.0-only licenchez és platformonkénti alkalmazásletöltésekhez.
- Napi GitHub-oldali letöltési pillanatképek és verziónkénti/platformonkénti
  grafikon, a desktop alkalmazás módosítása vagy használati telemetria nélkül.

### Fixed

- A nyelvváltó és az Offline/Online gomb jelképeit Qt-ikon rajzolja szöveges
  Unicode-jelek helyett, elkerülve a Windows indulásakor lassú szimbólum-
  betűtípusos méretbecslést. A feliratok, nyelvváltás és keresési módok megmaradnak.
- Az eredménytáblázat szűk függőleges helyen görgethető marad, nem fed rá
  a részletes adatok másolása gombra. A felső eredménykártya kompakt
  megjelenítése és a táblázat kétsoros alap-sormagassága megmarad.
  A panel és az eredménykártya térközei kisebbek, így több hely jut a táblázatnak.
  Az egységes kétsoros táblázatsorok extra függőleges ráhagyása is kisebb,
  változatlan betűmérettel.
  Bőséges hely esetén a táblázat az utolsó sornál véget ér, a maradék hely
  a táblázat fölött marad. A táblázat alja az alsó másolásgombhoz igazodik,
  így elegendő hely esetén a változó eredményszöveg nem mozgatja a táblázatot.
  Az eredmény képmásolás gombja közvetlenül a táblázat fölé igazodik,
  így elegendő helyen ez sem mozdul el a cím és pontszámok változásakor.
- Hosszú cím törlése után az eredménykártya visszazsugorodik a rövid tartalomhoz;
  korábbi tartalom magassága nem marad beragadva a táblázat rovására.

## [1.0.0] - 2026-10-19

Az Akihabarai Score első stabil kiadása. A `0.23.0` óta végzett munka az
alkalmazás üzleti logikájának, desktop felületének, csomagolásának és
diagnosztikájának release-szintű lezárására összpontosított.

### Added

- Az AniList keresési hibák a beviteli panel stabil szélességű információs
  sávjában jelennek meg; az Offline mód továbbra is használható, az új
  keresések pedig normál módon újrapróbálják az online szolgáltatást.
- Python-, startup- és natív összeomlásokhoz helyi crash-diagnosztika készült
  build-, platform- és runtime-metaadatokkal, Windows minidump-, illetve Linux
  core-dump támogatással.
- A Windows és Linux csomagolt alkalmazás hiteles startup smoke, mesterséges
  natív crash és portable-layout ellenőrzést kapott.
- Elkészült a GPLv3 release-compliance lánc: Python SBOM, natív runtime
  inventory, harmadik féltől származó licencek, ellenőrzött Qt-forrásarchívumok
  és forráselérhetőségi dokumentáció.

### Changed

- Az alkalmazás GPL-3.0-only licenc alatt jelenik meg, a portable csomag pedig
  elkülönített `legal/` és platformdokumentációs könyvtárakat használ.
- A Windows portable csomagból kikerültek a nem szükséges Qt modulok és a
  Windows által biztosított rendszer-runtime másolatai; a Linux build a
  dokumentált rendszerkönyvtárakra támaszkodik.
- A fő workflow-k UI-független alkalmazásmagot és célzott service/widget
  határokat használnak; a Qt felület kliensként kezeli az üzleti állapotot.
- A pontozási összefoglaló tényszerű „Legmagasabb pontszámok” és
  „Legalacsonyabb pontszám” megfogalmazást használ, azonos értékeknél rövid,
  természetes összefoglalóval.
- A felhasználói README a stabil 1.0 működést időtálló módon írja le; a
  projekttervek, architektúra és megfelelőségi bizonyítékok külön dokumentációs
  struktúrába kerültek.
- A Linux CI explicit Ubuntu 24.04 runneren marad, így az `ubuntu-latest`
  változása nem módosítja észrevétlenül az 1.0.0 buildkörnyezetét.

### Fixed

- A profilválasztás és a profil-mix állapot nyelvváltáskor és módváltáskor is
  megmarad; a teljes felhasználói profil-workflow regressziós tesztet kapott.
- Az AniList autocomplete kézzel beillesztett pontos egyezésnél is lefut, a
  debounce közben érkező kiválasztás pedig nem veszhet el.
- A Tier lista képexportja scrollbar és eltérő megjelenítési DPI mellett is a
  mátrix külső vonalán vág, és nem jeleníti meg az aktív szerkesztés kék
  kijelölését.
- A hosszú magyar és angol dimenziónevek az eredménytáblában stabil sormagasság
  mellett törnek, a felület pedig AniList hibaüzenet megjelenésekor nem ugrál.
- A fatal diagnosztikai buffer futás közben nem jelenik meg félrevezető kész
  összeomlási naplóként.
- Az alkalmazás induló mérete és pozíciója vegyes DPI-jű, eltérő felbontású
  többmonitoros környezetben az elsődleges képernyő használható geometriájához
  igazodik.
- A Tier kártyák event filterei törlés előtt leválnak, így megszűntek a törölt
  widgetekhez kötődő késői események.

### Documentation

- Naprakésszé vált az AniList adat-életciklus, beleértve a keresési hibákat,
  runtime-only találatokat és borítókat, valamint a logmegőrzési szabályokat.
- Dokumentáltuk a desktop adapterhatárokat, lokalizációt, logging boundary-ket,
  crash-diagnosztikát, GPLv3 megfelelőséget és release-forráselérhetőséget.
- Létrejött a desktop-first roadmap és a részletes, verzióhoz rendelhető
  planrendszer.

### Technical

- A release-függőségek pontos lockot használnak, amelyet a CI telepítés után
  ellenőriz és CycloneDX SBOM formátumban rögzít.
- A PyInstaller spec közös, auditált Windows és Linux buildbemenet lett.
- A regressziós tesztkészlet unit-, low-level-, Qt workflow-, csomagolt startup-
  és natív crash tesztekkel bővült.

## [0.23.0] - 2026-07-31

### Added

- Futás közbeni magyar/angol nyelvváltás került az alkalmazásba egyetlen `HU → EN` / `EN → HU` gombbal.
- Teljes angol nyelvi katalógus készült a statikus felülethez, eredményekhez, exportokhoz, Tier-kártyákhoz és dialógusokhoz.
- A kiválasztott nyelvet felhasználói JSON-preferencia őrzi meg, és az alkalmazás a következő indításkor visszaállítja.
- A nyelvváltás frontend- és lokalizációs eseményei közös request ID-val, katalógusbetöltési és preference-mentési eredménnyel kerülnek a diagnosztikai logba.

### Changed

- A profilok, dimenziók, profil-mix módok és alkalmazásmódok belső működése stabil, nyelvfüggetlen azonosítókat használ.
- A már megjelenített eredmény, részletes vágólaptartalom, képexport és Tier lista azonnal az aktív nyelvre vált újraszámolás nélkül.
- A dinamikus Tier-kártyák feliratai helyben újrafordulnak, a sorrend, kártyaoldal és szerkesztési állapot megőrzésével.
- A magyar maradt az alapértelmezett és fallback nyelv; hiányzó angol kulcs esetén magyar szöveg jelenik meg.
- Az AniList-címek, felhasználói adatok és más külső tartalmak nyelvváltáskor változatlanok maradnak.

### Fixed

- A nyelvváltás nem indít AniList-keresést, nem vált ki nem szándékos Qt signalokat, és nem módosítja a pontozási vagy Tier Board domainállapotot.
- A kártyaszerkesztési jelvény és az offline mód ikonja mindkét nyelven konzisztensen jelenik meg.
- Hibás, hiányzó vagy ismeretlen nyelvpreferencia biztonságosan magyar indulásra esik vissza; mentési hiba nem akadályozza az aktuális nyelvváltást.

### Documentation

- Frissült a lokalizációs architektúra, a nyelvpreferencia és a portable katalógusok dokumentációja.
- Az AniList adat-életciklus dokumentációja rögzíti, hogy a nyelvpreferencia alkalmazássaját UI-beállítás, és nem módosítja az AniList runtime-only szabályát.
- A README kiegészült a nyelvváltás használatával és a preference-fájlok helyével.

### Technical

- A Qt-független lokalizációs szolgáltatás runtime katalógustulajdonlást, magyar fallbacket és egyszer naplózott hiányzókulcs-figyelmeztetést kapott.
- A felhasználói preference atomikusan íródik, megőrzi az ismeretlen jövőbeli mezőket, és Qt-tól független storage-réteget használ.
- A Windows és Linux CI ellenőrzi a két katalógust, és a portable elrendezésből indítja az alkalmazást; a platformcsomagok publikálása továbbra is a tagelt kiadások része.
- A regressziós tesztkészlet 509 sikeres tesztre bővült.

## [0.22.0] - 2026-07-25

### Changed

- Az alkalmazás működése változatlan Qt felület mellett UI-független alkalmazásmagba került, előkészítve a későbbi WebUI és futásidejű nyelvváltás megvalósítását.
- A magyar felületi szövegek stabil fordítási kulcsokat és külön nyelvi katalógust használnak; a magyar maradt az alapértelmezett és fallback nyelv.
- A diagnosztikai logger részletesebben követi a felhasználói műveleteket, a frontend és az alkalmazásmag közötti állapotátadásokat, valamint a műveletek sikeres, megszakított vagy hibás kimenetelét.
- A helyi diagnosztikai logok a hibák reprodukálhatóságához címeket, keresőkifejezéseket, AniList-metaadatokat és borító-URL-eket is tartalmazhatnak; automatikus feltöltés nem történik, a megőrzési idő továbbra is legfeljebb 14 nap.

### Fixed

- Adatvezérelt módba visszatérve a korábban pontozott kártyák ismét a pontszámuknak megfelelő tierbe és sorrendbe kerülnek.
- Adatvezérelt módba visszaváltáskor nem indul kéretlen AniList-keresés, és nem nyílik le automatikusan az autocomplete találati lista.
- Egyetlen kártyakattintás nem indít több párhuzamos szerkesztési munkamenetet.
- A logger fájlírási hibája nem szakíthatja meg a felhasználó által végzett műveletet.
- A kártyaszerkesztés mentési, megszakítási, törlési és teljes listatörlési életciklusa következetesen lezárja az aktív szerkesztési állapotot.

### Documentation

- Az AniList adat-életciklus dokumentációja frissült a keresési állapot, a runtime borítókezelés, a diagnosztikai logadatok és a 14 napos megőrzés szabályaival.
- Új dokumentáció készült a Qt desktop adapterhatárokról, a lokalizációs alapokról és a frontend/core logging konvencióról.
- Elkészült az UI-független core refaktor stabilizációs és lezárási jegyzőkönyve, valamint a későbbi teljes tracing feature tervezett határainak összefoglalója.

### Technical

- A profilkeverés, a 100%-os súlyszabály, a pontozási munkamenet, az alkalmazásmódok és a strukturált pontozási eredmények Qt-független modellekbe és service-ekbe kerültek.
- A Tier Board kártyái, sorai, duplikációellenőrzése, törlése, mozgatása, tieren belüli sorrendje és score-alapú visszarendezése UI-független domainmodellt használ.
- A pontozott kártyák szerkesztése UI-független munkamenet-állapotot, eredeti snapshotot és explicit lezárási okokat kapott.
- Az AniList keresési értékállapot, a borítóképek byte-alapú letöltése és a Qt `QPixmap` dekódolása külön rétegekbe került.
- Az eredmény- és exporttartalom generálása levált a vágólap-, képrenderelési, natív URL- és dialógusműveletekről.
- A `MainWindow` már nem elsődleges üzletiállapot-tároló; a Qt felület az UI-független `ApplicationSessionState` munkamenethez delegál.
- A Qt-független alkalmazásmag importját külön architekturális teszt ellenőrzi blokkolt `PyQt6` mellett.
- A regressziós tesztkészlet 485 sikeres tesztre bővült; a Windows és Linux CI külön teszteli, csomagolja és indítási smoke teszttel ellenőrzi az alkalmazást.

## [0.21.0] - 2026-07-21

### Added

- A Tier listához adott adatvezérelt kártyák kattintással újra megnyithatók és szerkeszthetők.
- A szerkesztő visszatölti a kártyához mentett profil-mix módot, profilokat, súlyokat és dimenzióértékeket.
- A szerkesztett kártyát erős kék keret és `SZERK.` jelvény azonosítja; a művelet menthető vagy megszakítható.

### Changed

- Szerkesztés mentésekor az eredeti kártya frissül, megőrzi belső azonosítóját, és nem keletkezik belőle másolat.
- A szerkesztés alatt álló kártya továbbra is megfordítható, de az egyedi törlési gombja a munkamenet lezárásáig rejtve marad.
- Szabadkezes módban az adatvezérelt kártyákra kattintás kizárólag a mozgatási folyamat része; nem nyit szerkesztést és nem vált vissza adatvezérelt módba.

### Fixed

- A teljes Tier lista megerősített törlése szabályosan lezárja az aktív kártyaszerkesztést, így a felület nem marad nem létező kártyához tartozó mentési vagy megszakítási állapotban.
- A kártya más törlési útvonalon történő megszűnése is automatikusan felszabadítja a szerkesztési állapotot.
- A Tier lista törlése megtartja az aktuális Adatvezérelt vagy Szabadkezes alkalmazásmódot.

### Documentation

- Az AniList runtime- és adat-életciklus dokumentációja kiegészült a szerkeszthető adatvezérelt kártyák session-only bemeneti snapshotjával, runtime borítókezelésével és szerkesztési állapotának lezárásával.

### Technical

- A `TierCardData` opcionális, sorosítható pontozási bemeneti snapshotot kapott; a borítóképek továbbra is kizárólag runtime `QPixmap` állapotban maradnak.
- A kártyaszerkesztést, a szabadkezes módhatárt és a törlési védőhálót kibővített automata regressziós tesztek ellenőrzik.

## [0.20.0] - 2026-07-18

### Added

- Kísérleti Linux x86_64 kiadás került a GitHub Releases csomagjai közé.
- A Linux build automatikus tesztelést, PyInstaller-csomagolást és grafikus környezetben végzett indítási smoke tesztet kapott.

### Changed

- Kikapcsolt AniList integráció esetén az „Összes kártya megfordítása” gomb nem jelenik meg; a Tier lista törlési és képmásolási műveletei változatlanul elérhetők maradnak.
- A GitHub Actions workflow-k támogatott, Node.js 24-alapú action-verziókra frissültek.

### Documentation

- A README kiegészült a Linux kiadás elérhetőségével és támogatási szintjével.

### Technical

- Az alkalmazásindítás platformfüggő Windows-integrációja Linuxon biztonságosan kihagyásra kerül.
- A Windows és Linux buildet, teszteket, indítási smoke teszteket és platformonkénti csomagolást külön GitHub Actions workflow-k ellenőrzik.

## [0.19.1] - 2026-07-17

### Fixed

- Javítva a GitHub #8 hiba: Szabadkezes módban a kártyák teljes felülete használható beszúrási célként; a kártya bal felére ejtés elé, a jobb felére ejtés mögé helyezi az áthúzott kártyát.

## [0.19.0] - 2026-07-16

### Added

- Új kétállású Adatvezérelt / Szabadkezes módváltó.
- Szabadkezes módban offline címmel vagy AniList-borítóval is létrehozhatók pontszám nélküli Tier kártyák.
- A Szabadkezes mód élő, pontszám nélküli kártya-preview-t biztosít.
- A mentett kártyák Szabadkezes módban drag & drop módszerrel mozgathatók a tierek között és tieren belül.
- Húzás közbeni cél-tier- és beszúrási pozíció-jelölés, automatikus lista-scroll, valamint sikeres és elutasított drop-visszajelzés került a felületre.

### Changed

- Szabadkezes módban a pontozási vezérlők letiltásra, az Eredmény panel elrejtésre kerül, a Tier lista pedig kitölti a felszabaduló helyet.
- A score, flip vezérlők és pontozáshoz kötött műveletek Szabadkezes módban nem jelennek meg vagy nem használhatók.
- Adatvezérelt módba visszaváltva a score-os kártyák a konfigurált tierhatárok szerint visszarendeződnek, tieren belül csökkenő pontszámsorrendben.
- A pontszám nélküli manuális kártyák módváltáskor a felhasználó által választott tierben maradnak, a score-os kártyák után.
- Az utolsó adatvezérelt szerkesztési állapot — cím, online/offline mód, AniList-kiválasztás és runtime borító — munkameneten belül visszaáll.
- A Reset megtartja az aktuális alkalmazásmódot és nem törli a Tier listát.
- A Tier lista módváltáskor és scrollbar-megjelenéskor újratördeli a kártyákat a ténylegesen látható terület alapján.

### Fixed

- Javítva a GitHub #7 hiba: üres AniList keresési eredménynél nem marad nyitva üres autocomplete lista.
- A Tier lista scrollbarja nem takarja el többé a jobb szélső kártyák vezérlőit.
- Adatvezérelt módba visszatérve nem keveredik a Freehandben utoljára megadott cím a korábbi pontozási értékekkel.

### Documentation

- Az AniList adat-életciklus dokumentáció kiegészült a Freehand runtime snapshot és autocomplete-popup kezelésével.
- A README új Freehand mód fejezetet és frissített Tier lista funkcióleírást kapott.

### Technical

- Bevezetésre került a UI-független `TierCardData` kártyamodell; az AniList képek továbbra is kizárólag runtime widgetállapotban maradnak.
- A módváltás, drag & drop, sorrendezés, autoscroll, visszarendezés és AniList üres találati lista viselkedését új automata tesztek védik.
- A Freehand műveletek és módváltási állapotok strukturált logger-integrációt kaptak.

## [0.18.0] - 2026-07-12

### Changed

- A főablak működése kisebb, célzott service- és widget-modulokba lett kiszervezve.
- A pontozási, profilkeverési, címkezelési, eredménymegjelenítési, Tier lista és alkalmazásindítási útvonalak karbantarthatóbb belső szerkezetet kaptak.
- Az AniList integráció opcionális feature-határai egyértelműbbek lettek, a kikapcsolt állapothoz tartozó címkezelési útvonal védettebb lett.

### Fixed

- Javítva a „Tempó / epizódritmus” dimenzió hibás írásmódja a profilkonfigurációban és a dokumentációban.
- A Tier lista preview kártya nem fordul vissza automatikusan pontszámváltozáskor, ha a felhasználó előtte a hátoldalra fordította.
- Az Eredmény panel táblázata és gombelrendezése visszakapta a korábbi, 0.17.2-ben látott tördelést és scrollbar nélküli megjelenést.

### Documentation

- Új AniList adat-életciklus dokumentáció készült a feature opcionális jellegéről, adatkezelési határairól és kikapcsolási pontjairól.

### Technical

- A `main.py` mérete jelentősen csökkent, a főablak logikája tesztelhetőbb modulokra lett bontva.
- Új és frissített automata tesztek védik a magyar UI-feliratokat, a refaktorált főablak-delegálásokat, a Tier preview flip viselkedést és a verzió-metadata szinkront.
- A `pyproject.toml` csomagverziója szinkronba került az alkalmazás `APP_VERSION` értékével.

## [0.17.2] - 2026-06-25

### Changed

- A „Hozzáadás Tier listához” gomb csak megadott cím esetén aktív.

### Technical

- Új automata teszt ellenőrzi a Tier lista hozzáadás gomb címhez kötött állapotát.

## [0.17.1] - 2026-06-25

### Fixed

- Az AniList online címválasztás kezeli az API-ból érkező záró szóközöket, így az érintett címeknél is betöltődik a borítókép.

## [0.17.0] - 2026-06-24

### Added

- Új „Minden kártya törlése” funkció a Tier listához.
- Megerősítő ablak az összes mentett Tier kártya törlése előtt.

### Changed

- Az alsó akciógombok rendezettebb, következetesebb sorrendet kaptak.
- Az ablak alapértelmezett és minimum mérete a `config/ui.json` konfigurációba került.
- A „Minden kártya törlése” megerősítő ablak magyar szövegezése pontosabb lett.
- Az „Összes kártya megfordítása” gomb csak akkor aktív, ha van mentett, megfordítható Tier kártya.

### Fixed

- A Tier lista képként másolása nem indul el üres mentett lista esetén.
- A szöveges, borító nélküli Tier kártyák nem számítanak többé megfordítható kártyának.

### Technical

- Duplikált profile mix helper definíció eltávolítva.
- Új és frissített automata tesztek a Tier lista törlés, export, gombállapot és ablakméret konfiguráció viselkedéséhez.

## [0.16.0] - 2026-06-09

### Changed

- Az erősség/gyengeség összefoglaló most intelligensebben kezeli a szélsőséges értékeléseket.
- Ha minden dimenzió maximális pontszámot kap, a rendszer nem jelenít meg mesterséges „Gyengeség” elemet.
- Ha minden dimenzió minimális pontszámot kap, a rendszer nem jelenít meg mesterséges „Erősség” elemet.

### Tests

- Új automata tesztek az erősség/gyengeség edge case viselkedés ellenőrzésére.

## [0.15.0] - 2026-06-04

### Added

- GitHub Releases alapú automatikus verzióellenőrzés alkalmazásindításkor.
- Verzió gomb az alsó kezelősávban.
- Új verzió esetén piros, feltűnő vizuális jelzés a verziógombon.
- Kattintásra megnyíló GitHub Releases oldal.
- Új automata tesztek a verzióellenőrzéshez és a verziógomb működéséhez.

### Changed

- A „Részletes adatok másolása vágólapra” gomb átkerült az Eredmény panelbe, a részletes táblázat alá.
- Az alsó gombsor tisztább, feature-központú elrendezést kapott.

### Technical

- Új `update_check_service.py` service a GitHub Releases API lekérdezéséhez.
- A verzió-összehasonlítás `vX.Y.Z` / `X.Y.Z` formátumot kezel, tuple-alapú összehasonlítással.
- A verzióellenőrzés nem használ cache-t, és hiba vagy internetkapcsolat hiánya esetén nem akadályozza az alkalmazás indulását.
- Az alkalmazás továbbra sem tölt le automatikusan frissítéseket.
