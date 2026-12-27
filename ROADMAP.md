# AETHER-FORGE — główna roadmapa Game Production Server

**Repozytorium:** `mojealterego/ai-game-builder`  
**Gałąź:** `main`  
**Cel produktu:** jedno środowisko do projektowania, generowania, walidowania, uruchamiania i wydawania gier 2D, 3D, Indie/AA i AAA.  
**Zasada nadrzędna:** AETHER-FORGE jest platformą produkcyjną i serwerem orkiestrującym. MCP jest jednym z adapterów wejścia/wyjścia, a nie granicą produktu.

> Ten plik jest planem realizacji i źródłem prawdy o stanie prac. **AEF-002 jest ukończony (2026-12-22). AEF-003 jest aktualnie realizowany.** Nie rozpoczynać kolejnych etapów przed pełną implementacją, uruchomieniem testów i zamknięciem bieżącego kroku.

## 0. Nadrzędny wymóg: pełna federacja ekosystemu tworzenia gier i aplikacji

**Wymóg produktowy obowiązujący całą roadmapę:** Game Builder / AETHER-FORGE ma integrować cały dostępny i możliwy do legalnego wykorzystania ekosystem tworzenia gier oraz aplikacji — nie tylko Unity, Unreal, Godot ani pozycje z jednej kolekcji. Zakres obejmuje równocześnie:

1. **Wszystkie nasze repozytoria i projekty** dotyczące tworzenia gier, aplikacji, edytorów, silników, generatorów, agentów programistycznych, automatyzacji, assetów, pipeline'ów build/test/release i infrastruktury developerskiej. Należy wykonać pełną inwentaryzację dostępnych repozytoriów użytkownika na GitHub, GitLab i innych dostępnych forge'ach, wyszukać zależności między nimi, ustalić ich aktualny stan, właściciela, licencje, aktywność, testy i rzeczywiste możliwości, a następnie przypisać każdy projekt do architektury AETHER-FORGE. Żaden istniejący projekt użytkownika nie może zostać pominięty tylko dlatego, że nie figuruje w jednej z poniższych kolekcji.
2. **Wszystkie silniki i środowiska tworzenia gier** — komercyjne, open source, zamknięte, historyczne, aktywne, archiwalne, specjalistyczne, edukacyjne i eksperymentalne; 2D, 2.5D, 3D, AAA, indie, casual, retro, web, mobile, desktop, konsole, XR/VR/AR, UGC, symulacje i narzędzia do gier sieciowych.
3. **Całe otoczenie technologiczne silników:** frameworki i biblioteki, renderery, API grafiki, silniki fizyki, ECS, animacja, audio/DSP, networking/multiplayer, synchronizacja, AI/NPC, nawigacja, proceduralne generowanie świata, edytory poziomów, visual scripting, systemy dialogów/narracji, UI, import/export, asset pipeline, DCC, modelowanie, rigging, teksturowanie, VFX, shader toolchains, kompresja i streaming danych.
4. **Narzędzia do budowania aplikacji:** natywne Android/iOS, desktop, web, cross-platform, aplikacje hybrydowe, UI/no-code/low-code, backend/BaaS, API, bazy danych, synchronizacja offline-first, pluginy, SDK, package managery, kompilatory, interpretery, debugery, IDE i systemy automatyzacji.
5. **Narzędzia produkcyjne i operacyjne:** agentowe projektowanie i kodowanie, generowanie grafiki/modeli/audio/wideo, motion capture i lip-sync, lokalizacja, zarządzanie projektami, VCS, code review, CI/CD, build farm, kontenery i sandboxy, testy jednostkowe/integracyjne/E2E, testy urządzeniowe, boty QA, fuzzing, profilery, benchmarki, observability, bezpieczeństwo, SBOM, provenance, podpisywanie, publikacja, dystrybucja, aktualizacje i rollback.
6. **Źródła i rejestry:** kolekcje i listy kuratorskie GitHub, publiczne i prywatne repozytoria, organizacje, GitHub/GitLab/Forgejo/Gitea i inne forge'y, package registries, marketplace'y, katalogi SDK, dokumentacja, archiwa oraz oficjalne katalogi producentów. Discovery ma być cykliczne i rozszerzalne, a nie ograniczone do zamkniętej listy nazw.

### 0.1 Obowiązkowe źródła początkowe

Poniższe źródła stanowią wymagane wejścia do discovery i normalizacji katalogu. Nie są listą zamkniętą ani dowodem, że wszystkie ich pozycje są silnikami:

- GitHub — JavaScript Game Engines: https://github.com/collections/javascript-game-engines
- redorav/public_source_engines: https://github.com/redorav/public_source_engines
- pauliver/Awesome-Games: https://github.com/pauliver/Awesome-Games
- GitHub Collections — katalog główny: https://github.com/collections/
- GitHub — Game Engines: https://github.com/collections/game-engines
- Wszystkie kolekcje i powiązane listy odkryte podczas przeglądu powyższych źródeł, w tym odnośniki do repozytoriów, organizacji, dokumentacji i alternatywnych list.


### 0.1.1 Wyniki odczytu wskazanych źródeł (2026-12-23)

Zapis poniżej jest snapshotem discovery, a nie deklaracją ukończonej integracji. Daty modyfikacji odnoszą się do odczytanych plików źródłowych:

| Źródło | Odczytane dane | Wstępny wynik | Uwagi |
|---|---|---:|---|
| GitHub `collections/javascript-game-engines` | `index.md`, zmodyfikowany 2026-01-27 | 24 unikalne wpisy | Lista obejmuje silniki i frameworki JavaScript/HTML5; wymaga klasyfikacji capability i stanu utrzymania. |
| GitHub `collections/game-engines` | `index.md`, zmodyfikowany 2026-11-16 | 64 wpisy / 63 unikalne repozytoria | `stride3d/stride` występuje dwa razy. Wszystkie 63 repozytoria są już ujęte w rejestrze submodułów wcześniejszej inwentaryzacji; nie dodawać duplikatów. |
| `redorav/public_source_engines` | `README.md`, zmodyfikowany 2026-08-23 | 73 wiersze kategorii: 20 Team Engines, 44 Solo Engines, 9 Rendering Engines | Źródło jawnie ostrzega, że public source nie oznacza open source/free ani prawa do dowolnego użycia. Rendererów nie klasyfikować jako pełnych silników. Wpisy obejmują m.in. Unreal, CRYENGINE, The Forge, Armory, NeoAxis, U3D, Dagor, Wicked Engine, Hazel, Spartan Engine, rbfx, Lumix, Ogre Next, bgfx, Diligent, Magnum, Veldrid i Nabla. |
| `pauliver/Awesome-Games` | `README.md`, zmodyfikowany 2021-01-19 | 33 ścieżki GitHub | To starsza lista mieszająca organizacje, platformy, middleware, firmy, archiwa i repozytoria; wymaga odświeżenia. Nie traktować każdego wpisu jako silnika ani bezpośredniej zależności źródłowej. Zawiera m.in. Epic Games, Unity Technologies, CRYTEK, AWS/Lumberyard, Defold, id Software, Cocos, Godot, GarageGames, Sony, Nintendo, Microsoft, Meta/Oculus, Magic Leap, SpatialOS i PlayFab. |
| GitHub `collections/` | aktualny listing API odczytany 2026-12-23 | 114 kolekcji tematycznych | To indeks kategorii, nie katalog wyłącznie game-dev. Do Game Buildera wybrano kategorie związane z produkcją gier/aplikacji i narzędziami deweloperskimi. |

**Kategorie z głównego indeksu Collections uwzględnione w discovery (32):** `ai-agents`, `ai-model-zoos`, `algorithms-and-data-structures`, `css-frameworks`, `demo-sources`, `design-essentials`, `devops-tools`, `devsecops`, `fantasy-consoles`, `front-end-javascript-frameworks`, `game-engines`, `github-copilot-sdk-contest-winners`, `internal-tools`, `javascript-game-engines`, `javascript-state-management`, `machine-learning`, `nextjs-blog-templates`, `open-source-mlops`, `opensource-testing`, `pixel-art-tools`, `platform-engineering`, `playdate-rust`, `programming-languages`, `productivity-tools`, `react-ui`, `software-development-tools`, `static-site-generators`, `text-editors`, `tools-for-open-source`, `voxel-editors`, `web-accessibility`, `web-games`.

**Konsekwencje dla rejestru:**
- każdy wpis z list ma być normalizowany do kanonicznego owner/repository, ale trzeba zachować wpisy będące samą organizacją, platformą, dokumentacją, grą demonstracyjną, usługą lub zewnętrznym URL jako odrębne typy rekordów;
- listy nie są źródłem praw do redystrybucji. W szczególności `public_source_engines` wyraźnie rozróżnia publiczną dostępność kodu od open-source i darmowego użycia; wymagane jest osobne sprawdzenie LICENSE, warunków komercyjnych, znaków towarowych i zależności;
- wpis z GitHub Collection nie gwarantuje aktualności, utrzymania ani buildowalności. Wymaga kontroli archiwizacji, ostatniej aktywności, release, toolchainu, submodułów, Git LFS i testów reprodukowalnego builda;
- źródła historyczne, archiwalne, prywatne lub wymagające akceptacji/licencji mogą pozostać w katalogu `CATALOG_ONLY`, `ARCHIVED` albo `BLOCKED`; nie wolno obchodzić ograniczeń dostępu ani kopiować ich kodu bez praw;
- powyższe liczby opisują odczytane listy i nie są liczbą zintegrowanych, sklonowanych, zbudowanych ani przetestowanych projektów.

Każde źródło należy odczytać z jego aktualnej gałęzi/rewizji, zapisać datę i commit/wersję, zachować oryginalny URL oraz przejść po odnośnikach do repozytoriów. Należy stronicować wyniki API, wykrywać duplikaty po kanonicznym owner/repository i uwzględniać aliasy, zmiany nazw, fork/fork-parent oraz repozytoria przeniesione. Nie wolno uznawać samego tytułu kolekcji ani opisu README za dowód możliwości technicznych.


### 0.6 Unreal Engine — pełny tor ekosystemu i adaptera

**Źródło wejściowe:** `Unreal_Ecosystem_AETHER_FORGE_PL.md`, przekazane 2026-12-23. Pełny dokument jest bazowym katalogiem źródeł i wymagań, a nie dowodem pobrania, uruchomienia lub integracji wymienionych pozycji. Wszystkie wpisy podlegają ponownej weryfikacji wersji, adresów, licencji, dostępności i zgodności w chwili realizacji.

#### 0.6.1 Oficjalne źródła Epic i Unreal

Obowiązkowo objąć rejestrem: Unreal Engine — https://www.unrealengine.com/; dokumentację https://dev.epicgames.com/documentation/en-us/unreal-engine; Epic Developer Community https://dev.epicgames.com/community/; repozytoria https://github.com/UnrealEngine/UnrealEngine i https://github.com/EpicGames/UnrealEngine; organizacje https://github.com/EpicGames, https://github.com/UnrealEngine i https://github.com/EpicGamesExt; procedurę dostępu https://www.unrealengine.com/ue-on-github; EULA https://www.unrealengine.com/eula; Fab https://www.fab.com/; stronę gier https://www.unrealengine.com/uses/games oraz funkcji https://www.unrealengine.com/features.

Dokument źródłowy wskazuje nowy model repozytorium UnrealEngine dla wersji UE 5.9+ oraz starszą ścieżkę EpicGames/UnrealEngine dla UE 5.8 i wcześniejszych. Traktować to jako informację źródłową do aktualnego potwierdzenia — nie zakładać jej prawdziwości dla przyszłych rewizji bez sprawdzenia oficjalnego dostępu i przekierowań. Dostęp autoryzowany/EULA-gated, open source, repozytoria przeniesione i archiwalne muszą być oznaczane osobno. Kod UE, plugin ani asset nie może być kopiowany lub redystrybuowany na założonej licencji MIT/Apache bez podstawy w aktualnych warunkach.

#### 0.6.2 Technologie renderingu, grafiki i świata

Rejestr Unreal ma obejmować co najmniej: Nanite (geometria wirtualizowana), Lumen (GI i odbicia), Virtual Shadow Maps, Path Tracer, Substrate i Material Editor, Niagara, Post Process, Movie Render Queue, Procedural Content Generation/PCG, Landscape, World Partition, One File Per Actor, Chaos Destruction i Chaos Physics. Dla każdej technologii zapisać powiązaną wersję Unreal, target platform, wymagania sprzętowe, zależności, ograniczenia i dowód testu; nie przenosić automatycznie capability desktop na Android.

#### 0.6.3 Postacie, animacja, motion capture i cinematics

Zakres: MetaHuman, MetaHuman w Unreal, MetaHuman Animator, MetaHuman DNA Calibration (https://github.com/EpicGames/MetaHuman-DNA-Calibration), MetaHuman for Maya/Fab, Control Rig, IK Rig, IK Retargeter, Motion Matching, Sequencer, Live Link oraz Take Recorder. Rejestr musi rozróżniać funkcję natywną, plugin, narzędzie zewnętrzne, usługę i sample; śledzić zgodność wersji, formaty, uprawnienia, warunki licencyjne postaci/głosu/nagrań i provenance materiału.

#### 0.6.4 Gameplay, AI i systemy świata

Uwzględnić Gameplay Framework (GameMode/GameState/Pawn/Controller/Actor), Gameplay Ability System (GAS) i Gameplay Abilities, Enhanced Input, Behavior Trees, Environment Query System (EQS), StateTree, Mass Entity, Smart Objects, Navigation System, Gameplay Tags oraz PCG Framework. Capability resolver ma dobierać rozwiązania według typu projektu, wersji i platformy, zamiast zakładać, że każdy projekt korzysta z całego zestawu.

#### 0.6.5 Fizyka, audio i interakcje

Uwzględnić Chaos Physics, Chaos Destruction, Chaos Vehicles, MetaSounds, Quartz, Audio Modulation, Audio Gameplay Volumes oraz Interaction/Traces. Adres dokumentacji Chaos Vehicles oznaczony w źródle jako wymagający potwierdzenia musi przejść kontrolę URL przed użyciem. Audio/DSP wymaga testów synchronizacji, latencji, jakości i działania w trybie offline.

#### 0.6.6 Multiplayer, usługi online i streaming

Zakres: Networking and Multiplayer, Replication, Iris Replication System, Online Subsystem, Online Services, Pixel Streaming, Pixel Streaming Infrastructure (https://github.com/EpicGames/PixelStreamingInfrastructure), WebRTC (https://webrtc.org/) oraz EOS (https://dev.epicgames.com/docs/epic-online-services). Iris jest wskazany przez źródło jako system eksperymentalny/opt-in wymagający osobnej oceny gotowości produkcyjnej. Dla Pixel Streaming należy sprawdzić aktualną organizację/kanoniczny upstream repozytorium. Usługi online są zależnościami zewnętrznymi i muszą mieć jawne statusy dostępności, kluczy, kosztów, limitów i regionu.

#### 0.6.7 Programowanie, API, edytor i automatyzacja

Zintegrować przez adaptery lub bezpieczne procesy: C++, Blueprints, Unreal Python API, Editor Scripting, Unreal Build Tool (UBT), Unreal Header Tool (UHT), Unreal Automation Tool (UAT), BuildGraph, Plugins, Modules, Command-Line Arguments, Unreal Insights i Gameplay Debugger. Operacje skryptowe i pluginy wymagają allowlisty, sandboxu, limitów zasobów, audytu, dry-run i jawnych uprawnień. Nie uruchamiać skryptów pobranego repozytorium na etapie samego discovery.

#### 0.6.8 Oficjalne repozytoria, sample i katalogi pluginów

Rejestr źródeł ma objąć:
- źródła Unreal Engine (nowe i starsze ścieżki dostępu), MetaHuman DNA Calibration, Pixel Streaming Infrastructure oraz katalogi repozytoriów organizacji EpicGames, UnrealEngine i EpicGamesExt;
- sample i projekty referencyjne: Lyra Starter Game, City Sample, Content Examples, Shooter Game sample, Stack O Bot oraz Cropout; każdy sample ma być klasyfikowany jako SAMPLE/REFERENCE_PROJECT, z mapą funkcji, wersją silnika, licencją i wymaganiami;
- katalogi społecznościowe: https://github.com/insthync/awesome-unreal, GitHub topics `unreal-engine`, `unreal`, `unrealengine`, `unreal-plugin`, wyszukiwanie pluginów i narzędzi oraz Fab (w tym https://www.fab.com/search?asset_types=plugins) i Epic Developer Community Learning;
- pełną paginację repozytoriów i wyników plugin discovery; zapisać datę, sortowanie, parametry wyszukiwania, stronę i liczbę wyników, aby inwentaryzacja była odtwarzalna.

#### 0.6.9 Zewnętrzny toolchain i zależności

Kandydaci do weryfikacji i rejestracji: Visual Studio, Clang, CMake, Git, Git LFS, Android Studio, Android NDK, Vulkan, DirectX Shader Compiler, Blender, USD/OpenUSD, OpenXR, OpenTelemetry i Docker. Każdy element otrzymuje wersję, platformy, licencję, sposób instalacji, hash/pochodzenie, capability i test kompatybilności. Nie włączać automatycznie wszystkich zależności do każdego profilu builda.

#### 0.6.10 Android jako osobna macierz targetów Unreal

Uwzględnić oficjalne materiały: Android Quick Start, Android Development, Packaging Android Projects, Android SDK/NDK setup, Android device setup, Android Vulkan i Android Performance. Unreal Adapter ma wykrywać możliwości urządzenia, CPU/GPU/RAM, termikę, sterowniki, API grafiki, SDK/NDK/JDK i rozmiar artefaktu; dobierać profil jakości, przeprowadzać build i test na urządzeniu. Nanite, Lumen, ray tracing, MetaHuman i ciężkie VFX wymagają osobnego dowodu działania oraz wydajności dla każdej klasy sprzętu. Nie deklarować ich dostępności na Androidzie wyłącznie na podstawie obsługi desktop.

#### 0.6.11 Testy, QA, build farm i profilowanie

Zintegrować Unreal Automation Tests C++, Run Automation Tests, Automation System User Guide, Functional Testing, Gauntlet, Unreal Insights, Horde i BuildGraph. Minimalna brama adaptera:
1. wykrycie wersji silnika, toolchainu, SDK i platformy docelowej;
2. walidacja licencji, zależności, pluginów i konfiguracji;
3. czysty, odtwarzalny build Development oraz Shipping dla deklarowanego targetu;
4. testy jednostkowe i integracyjne;
5. uruchomienie projektu i smoke test;
6. packaging i test instalacji/uruchomienia na docelowych platformach;
7. fault injection: offline, brak SDK, timeout, przerwany build, uszkodzony cache i retry;
8. idempotencja pipeline'u oraz bezpieczne anulowanie;
9. profilowanie p50/p95/p99 czasu zadań, pamięci i klatek oraz raport regresji;
10. komplet dowodów, checksumy i możliwość rollbacku.

#### 0.6.12 Kanoniczna architektura Unreal Adapter

Unreal pozostaje osobnym backendem/adapterem, nie jest scalany źródłowo z innymi silnikami. AETHER-FORGE udostępnia Project Model, Engine Registry, Capability Resolver, Build Orchestrator, Asset Pipeline, Test Orchestrator, Telemetry i License & Provenance Registry. Unreal Adapter ma oddzielne moduły: Version & Installation Discovery, Project Generator, C++/Blueprint Integration, Plugin Manager, UBT/UHT/UAT/BuildGraph, Asset Import & Validation, Cook/Package/Deploy, Automation/Gauntlet i Insights/Performance. Wykonanie realizują lokalne, izolowane workery z Toolchain Profiles, Offline Dependency Cache, Retry Queue, Artifact Store i Rollback Manager.

Obowiązkowy kontrakt adaptera:

```text
discover_installations()
inspect_project(path)
validate_environment(target)
resolve_capabilities(project, target)
generate_project(spec)
import_assets(manifest)
build(configuration, target)
run_tests(suite, target)
package(configuration, target)
deploy(artifact, device)
profile(session)
collect_diagnostics(session)
```

Operacje muszą być idempotentne, mieć timeouty, kontrolowane ponawianie, jawne kody błędów, redakcję sekretów, korelację trace/job i zapis provenance artefaktów. Adapter nie może przyjmować arbitralnych ścieżek/komend ani udostępniać całego workspace zewnętrznemu narzędziu.

#### 0.6.13 Macierz kompatybilności i bramka bezpieczeństwa

Każdy plugin, repozytorium, pakiet, sample i asset musi mieć: nazwę i kanoniczny URL, właściciela, typ, licencję/warunki redystrybucji, status aktywny/archiwalny/przeniesiony/nieznany, obsługiwane wersje Unreal, systemy i platformy, języki/toolchain, zależności, ostatnią aktywność/release, wynik testów, ryzyko bezpieczeństwa/supply-chain i decyzję integrate/wrap/optional/reject. Przed pobraniem i uruchomieniem sprawdzić LICENSE, skrypty instalacyjne, binaria, zależności, sekrety i znane podatności. Nie uruchamiać niezweryfikowanych pluginów.

#### 0.6.14 Etapy Unreal i kryteria zamknięcia

| Etap | Zakres | Kryterium ukończenia |
|---|---|---|
| U1 | Katalog oficjalnych źródeł i repozytoriów | Paginacja wszystkich wyników, URL, metadane, data i dowód pochodzenia |
| U2 | Pluginy i narzędzia | Deduplikacja, licencje, status, kompatybilność i kontrola supply-chain |
| U3 | Unreal Adapter discovery | Wykrywanie instalacji, wersji i toolchainu bez modyfikacji projektu |
| U4 | Projekt i asset pipeline | Generowanie projektu, import, walidacja assetów i provenance |
| U5 | Build pipeline | UBT/UHT/UAT, cook, package, deploy oraz odtwarzalność |
| U6 | Android | SDK/NDK, APK/AAB i testy na fizycznych urządzeniach |
| U7 | Testy i profilowanie | Automation/Gauntlet/Insights oraz regresja |
| U8 | Integracja z AETHER-FORGE Core | Wspólny kontrakt i resolver możliwości |
| U9 | Symulacje awarii | Offline, brak SDK, timeout, uszkodzony cache, retry i anulowanie |
| U10 | Brama wydania | Testy krytyczne, licencje, SBOM, provenance, podpis i rollback |

#### 0.6.15 Ryzyka i zastrzeżenia przeniesione ze źródła

- EULA Unreal Engine to nie licencja open source; nie redystrybuować kodu silnika poza warunkami właściwej wersji licencji.
- Pluginy mogą być zgodne wyłącznie z wybranymi wersjami UE; zgodność musi wynikać z metadanych i testu.
- Repozytoria mogą być archiwalne, przeniesione lub niedostępne bez autoryzacji; zachować ich stan i nie obchodzić kontroli dostępu.
- Android wymaga osobnego toolchainu i fizycznych testów; funkcje desktopowe nie muszą działać ani być wydajne na urządzeniach mobilnych.
- Iris wymaga jawnego potwierdzenia dojrzałości dla wybranego use case.
- Zakup/pobranie z Fab nie oznacza prawa do dowolnej redystrybucji assetów poza warunkami marketplace.
- Pluginy wymagają skanowania kodu, binariów, skryptów i zależności.
- Dokument wejściowy sam deklaruje, że nie jest pełnym, automatycznie zweryfikowanym eksportem wszystkich repozytoriów, pluginów i assetów Unreal; pełny katalog wymaga cyklicznej paginacji, deduplikacji, aktualizacji i audytu.

**Warunek statusu:** zapis tego zakresu w roadmapie nie oznacza pobrania repozytoriów Unreal, uzyskania dostępu EULA-gated, uruchomienia Epic Launcher, zbudowania silnika, instalacji pluginów ani wykonania testów. Statusy discovery, access, source materialization, license review, compatibility, build/run i adapter conformance muszą pozostawać oddzielne. Ten zakres nie zmienia kolejności etapów ani nie odblokowuje AEF-004 przed zamknięciem AEF-003.
### 0.2 Obowiązkowa klasyfikacja i rejestr integracji

Każdy znaleziony element otrzymuje typ, m.in.: GAME_ENGINE, APP_FRAMEWORK, GAME_FRAMEWORK, RENDERER, PHYSICS, ECS, AUDIO, ANIMATION, NETWORKING, EDITOR, VISUAL_SCRIPTING, DCC_TOOL, ASSET_TOOL, SDK, LIBRARY, BUILD_TOOL, TEST_TOOL, AI_TOOL, SERVICE, GAME_PROJECT, SAMPLE lub ARCHIVE. Klasyfikacja wielokrotna jest dozwolona. Framework, biblioteka, renderer, gra demonstracyjna i pełny silnik nie mogą być wrzucane do jednej kategorii.

Rekord musi obejmować co najmniej:
- kanoniczną nazwę, typ, opis, oficjalny URL i upstream repo;
- forge, właściciela, gałąź domyślną, przypięty commit/tag/release, datę weryfikacji i historię zmian;
- status utrzymania, archiwizacji, forków, EOL i kompatybilnych platform;
- licencję i jej wersję, warunki redystrybucji, zależności oraz ryzyka patentowe/znaków towarowych, jeżeli są wskazane przez źródło;
- języki, toolchain, SDK, system operacyjny, architekturę CPU/GPU, wymagania zasobów i zależności;
- możliwości i ograniczenia, obsługiwane formaty, API, protokoły i punkty rozszerzeń;
- wielkość źródła/artefaktów, submoduły, LFS, wymagania builda i instrukcję odtworzenia środowiska;
- poziom integracji, testy, dowody uruchomienia, znane luki, właściciela adaptera i decyzję architektoniczną.

Wyniki należy rejestrować w wersjonowanym, maszynowo czytelnym katalogu wraz z ludzkim indeksem i provenance źródeł. Każdy rekord musi mieć oddzielny status discovery, licencji, bezpieczeństwa, kompatybilności, materializacji źródeł i integracji. Brak danych oznacza UNKNOWN / NOT_ASSESSED, nigdy domyślne READY.

### 0.3 Zasada integracji — reuse, adapter i wspólny model

Celem jest jedna platforma produkcyjna, a nie sztuczne scalenie wszystkich technologii w jeden monolityczny silnik. Wszystkie znalezione pozycje muszą otrzymać decyzję i ścieżkę obsługi w AETHER-FORGE:
- **Reuse / native integration:** wykorzystanie istniejącego, legalnego narzędzia lub biblioteki bez przepisywania jej funkcji.
- **Adapter / plugin / connector:** integracja przez jawny, wersjonowany kontrakt i capability manifest.
- **Source dependency:** przypięte źródło upstream jako submodule, subtree, vendor lub odtwarzalna zależność — wybrana po analizie licencji, historii, rozmiaru i sposobu aktualizacji.
- **API / process integration:** izolowany proces, CLI, SDK, MCP, RPC lub API, jeżeli taki interfejs jest bezpieczniejszy i bardziej stabilny niż linkowanie kodu.
- **Catalog-only / research / archive:** pozycja pozostaje wyszukiwalna i opisana, gdy brak legalnej, technicznej lub utrzymywalnej ścieżki pełnego podłączenia. Wymaga konkretnego powodu, alternatywy i daty ponownej oceny — nie wolno oznaczać jej jako zintegrowanej.

Wszystkie adaptery mają mapować możliwości do wspólnego, wersjonowanego modelu AETHER-FORGE/Canonical Game Production IR oraz wspólnych kontraktów projektów, scen, encji, grafów, assetów, zadań, buildów, testów i artefaktów. Adapter ma jasno raportować nieobsługiwane funkcje; częściowa obsługa nie może być prezentowana jako pełna.

### 0.4 Integracja naszych repozytoriów

Dla wszystkich naszych projektów i repozytoriów związanych z game developmentem oraz app developmentem należy:
1. sporządzić kompletny indeks repozytoriów i ich modułów;
2. wykryć duplikaty, nakładające się funkcje, zależności, brakujące komponenty i gotowe do ponownego użycia implementacje;
3. zidentyfikować wspólne kontrakty/API, wersje, formaty danych, licencje i konflikty architektoniczne;
4. przypisać moduły do bounded contexts AETHER-FORGE oraz wskazać: REUSE, ADAPTER, MERGE_BY_CONTRACT, KEEP_SEPARATE, RESEARCH albo REJECT_WITH_REASON;
5. zintegrować istniejące możliwości bez utraty historii i bez niekontrolowanego kopiowania kodu; zachować niezależność repozytoriów tam, gdzie jest wymagana przez licencję, cykl wydawniczy lub architekturę;
6. dodać testy kontraktowe i integracyjne potwierdzające rzeczywistą współpracę, nie tylko obecność linku, submodułu, nazwy w UI ani wpisu katalogowego.

### 0.5 Kryteria ukończenia nadrzędnego wymagania

Wymaganie jest spełnione dopiero, gdy:
- wszystkie pięć wskazanych źródeł początkowych zostało przetworzonych, a wszystkie znalezione odnośniki do narzędzi/repozytoriów zapisane lub odrzucone z udokumentowanym powodem;
- wykonano przegląd wszystkich dostępnych naszych repozytoriów związanych z tworzeniem gier i aplikacji; każdy projekt/moduł ma kartę, mapowanie i decyzję integracyjną;
- discovery zostało rozszerzone o dalsze wiarygodne katalogi, oficjalne źródła producentów i rejestry, a mechanizm dodawania nowych źródeł jest powtarzalny;
- rejestr rozróżnia silniki, frameworki, biblioteki, narzędzia, SDK, usługi, przykładowe gry i archiwa oraz zawiera licencję, wersję, capabilities i dowody;
- każda pozycja ma uzasadniony sposób obsługi, a pozycje oznaczone jako INTEGRATED przechodzą testy adaptera/kontraktu i scenariusze awarii;
- źródła są przypięte do konkretnych rewizji, aktualizacje są kontrolowane i odtwarzalne, a licencje oraz warunki dystrybucji są sprawdzone przed włączeniem kodu do builda;
- integracja nie narusza sekwencji etapów określonej przez AGENTS.md: ten nadrzędny wymóg rozszerza zakres całego produktu, ale nie upoważnia do pomijania aktywnego etapu ani do oznaczania niezweryfikowanych prac jako ukończonych.

**Reguła trwała:** katalog i integracja mają być możliwie kompletne względem źródeł dostępnych i możliwych do zweryfikowania, stale rozszerzane i wolne od arbitralnego limitu liczby narzędzi. Nie istnieje skończona, raz na zawsze zamknięta lista wszystkich narzędzi świata; dlatego AETHER-FORGE musi mieć powtarzalny mechanizm discovery, deduplikacji, oceny i podłączania nowych technologii.

---

## 1. Decyzje architektoniczne wynikające z materiałów

### 1.1 Jeden system, kilka płaszczyzn

AETHER-FORGE ma łączyć następujące płaszczyzny:

1. **Production Core** — projekty, wymagania, zasady, stan produkcji, wersje, artefakty i budżety.
2. **Engine Fabric** — katalog i adaptery silników, frameworków, runtime'ów, edytorów oraz historycznych środowisk tworzenia gier; Unity, Unreal, Godot i GDevelop są tylko pierwszymi przykładami.
3. **Tool & Provider Fabric** — katalog narzędzi, modeli, generatorów, usług i rejestrów niezależny od dostawcy i hostingu.
4. **Agent Runtime** — dyrektor produkcji oraz wyspecjalizowani agenci wykonujący ograniczone zadania.
5. **Content & Asset Fabric** — grafika 2D/3D, modele, tekstury, animacje, audio, wideo, scenariusze i pochodzenie zasobów.
6. **Visual Overlay Studio** — własny interfejs produkcyjny, Mind Map, Asset Graph, edytory domenowe i no-code/low-code.
7. **QA & Performance** — walidacja, testy, symulacje, boty testowe, benchmarki i regresja.
8. **Execution Fabric** — lokalne uruchamianie, izolowane wykonanie kodu, worker-y oraz opcjonalna chmura GPU.
9. **Control Plane** — desktopowy/webowy panel pracy, a później natywna aplikacja Android.
10. **Delivery** — buildy, eksport, podpisy, publikacja i dystrybucja.
11. **Language & Toolchain Fabric** — katalog języków programowania, skryptowych, shaderowych, wizualnych i domenowych oraz adaptery parserów, kompilatorów, interpreterów, debuggerów, formatterów, package managerów i test runnerów.
12. **Federated Source & Registry Fabric** — federacja repozytoriów, forge'ów, rejestrów pakietów, SDK, assetów, modeli, datasetów, dokumentacji i archiwów, także poza GitHub, GitLab i Hugging Face.

Rozdzielamy płaszczyznę sterowania i lekkiej edycji od ciężkich obliczeń. Telefon nie ma być hostem dla pełnego Unreal Engine, dużych modeli i repozytorium wielogigabajtowych assetów. Android ma być klientem sterującym, podglądowym i lekkim edytorem; kompilacja i rendering AAA są zadaniami workerów.

### 1.2 Nie tworzymy kolejnego silnika od zera

Podstawą jest **engine-on-engine / Overlay Engine**: AETHER-FORGE udostępnia własny model domenowy i ukrywa zbędną złożoność silników bazowych. Unity i Unreal zachowują własne runtime'y, formaty i prawa licencyjne. AETHER-FORGE zarządza nimi przez adaptery.

- Unity jest pierwszym torem wdrożeniowym edytora i szybkiego MVP.
- Unreal jest osobnym torem produkcyjnym dla zaawansowanego 3D/AAA, Sequencera, Blueprintów, World Partition i PCG.
- Godot i GDevelop pozostają osobnymi adapterami, a nie odmianami adaptera Unity.
- Każdy engine adapter musi mieć kontrakt, allowlistę operacji, tryb odczytu, dry-run, jawne uprawnienia, audyt oraz możliwość przerwania/wycofania operacji.

### 1.3 Dwa grafy, jeden format pośredni

Warstwa wizualna musi rozdzielać:

- **Mind Map / Project Flow Graph** — makroprzepływ gry: menu, światy, poziomy, pauza, wyniki, checkpointy i przejścia.
- **Asset / Entity Behavior Graph** — mikro-logika postaci i obiektów: ruch, skok, interakcje, walka, wejście, audio i reakcje.

Oba grafy używają wspólnego, wersjonowanego formatu danych. Graf przechowywany jest jako płaska lista węzłów i połączeń z trwałymi identyfikatorami, portami, typami, parametrami i metadanymi. Nie serializujemy grafu jako rekurencyjnego drzewa obiektów.

### 1.4 Zasady dla agentów

- Agenci proponują zmiany; nie otrzymują nieograniczonego dostępu do plików, powłoki ani kont użytkownika.
- Każda zmiana kodu i zasobów przechodzi walidację, diff, testy i bramkę akceptacji zależną od ryzyka.
- Akcje destrukcyjne, publikacja, płatne zakupy, użycie płatnych kredytów i przekroczenie budżetu wymagają jawnej zgody.
- Workflow musi być wznawialny, idempotentny i odporny na timeout, restart, utratę sieci i ponowne dostarczenie zdarzenia.
- Pamięć agentów nie zastępuje źródłowych danych projektu. Game Design Bible, kontrakty, assety i decyzje mają być wersjonowane.

---

## 2. Analiza wszystkich dostarczonych plików

### 2.1 Architektura Game Builder Studio PRO.pdf

Dokument przedstawia referencyjną architekturę Android-first o dużej skali: 37 modułów Gradle, Clean Architecture, podział `:api`/`:impl`, 12 modułów rdzeniowych, 9 funkcjonalnych obszarów roboczych oraz zaplecze chmurowe.

Najważniejsze elementy do przeniesienia do AETHER-FORGE:

- **Trzy poziomy wykonania:** lokalna mini-gra 2D/casual, hybrydowe Indie/AA 3D oraz AAA na workerach GPU.
- **Android Control Plane / Cloud Compute Plane:** rozdzielenie sterowania, metadanych i podglądu od kompilacji, ciężkiego renderingu i dużych modeli.
- **Wspólne kontrakty:** Protobuf/gRPC dla sterowania i synchronizacji; WebRTC jako osobny transport dla niskolatencyjnego obrazu.
- **Core:** model domenowy, bezpieczeństwo, sieć, lokalna baza, telemetria wydajności, local AI, audio, sandbox skryptowy, podgląd lokalny, podgląd streamowany i transfer VCS.
- **Workspace:** dashboard, director/war room, scene editor, dubbing, cutscenes, audio/SFX, asset forge, code/logic i build/export.
- **Backend:** BFF, orkiestrator agentów, MCP Actions Runtime, izolowane wykonanie kodu, workery GPU oraz infrastruktura.
- **Osiem logicznych ról agentowych:** Executive Director, Narrative Writer, Voice/Lip-Sync, Cutscene Director, Sound Designer, Asset/World Architect, Gameplay/Systems Coder i QA/Profiler/Build.
- **Pochodzenie zasobów:** AIBOM, licencje, model i wersja generatora, plan komercyjny, historia edycji i hash źródła.
- **Bezpieczeństwo MCP:** przypinanie podpisanych schematów, izolacja tokenów i uprawnień, sanityzacja niezaufanych wyników, sandbox kodu i pełny audyt akcji HITL.
- **Duże repozytoria i assety:** klient mobilny powinien pobierać metadane oraz wybrane paczki, a nie klonować wielkie repozytoria z LFS na urządzeniu.

**Nie kopiujemy w ciemno:** wszystkich 37 modułów Androida, wskazanych wersji bibliotek, modeli, cen, wymiarów VRAM i limitów systemowych. To szczegółowa propozycja techniczna z datowanymi założeniami. Każda wersja i każdy limit muszą być potwierdzone w chwili implementacji. Sam dokument zaznacza brak niezależnego pomiaru łącznego zużycia RAM dla opisanej kombinacji modułów. Wniosek: architektura jest mapą docelową, a nie dowodem, że opisany zestaw działa już produkcyjnie.

### 2.2 Tworzenie Narzędzi Wizualnych No-Code.pdf

Dokument definiuje właściwą abstrakcję produktu:

- Overlay Engine / Closed Garden — użytkownik pracuje na pojęciach domenowych, a nie na niskopoziomowych API silnika.
- Scene-centric engine kontra Flow-centric UX — projektant myśli ekranami, poziomami i przepływem, a nie hierarchią plików.
- Mind Map jako globalna maszyna stanów.
- Asset Graph jako lokalna logika zachowania obiektów i postaci.
- Flat List Serialization: stabilne GUID węzłów, osobna lista połączeń i portów, bez rekurencyjnej serializacji.
- Undo/Redo, walidacja typów portów, wykrywanie niebezpiecznych cykli i live debugging.
- Unity: rozdzielenie Runtime i Editor przez Assembly Definitions; interpreter grafu jako pierwsza, łatwiejsza ścieżka.
- Unreal: osobny plugin z modułami Runtime/Editor, Slate/SGraphEditor, UEdGraphSchema i K2Node rozwijanym przy kompilacji do kodu natywnego.

**Decyzja:** najpierw wspólny IR i interpreter/test runner, później edytor Unity, a następnie kompilator Unreal. Nie budujemy równolegle dwóch kompletnych edytorów grafowych przed ustabilizowaniem modelu danych.

### 2.3 Konkurencja dla Buildbox na Unity_Unreal.pdf

Dokument opisuje produkt konkurencyjny wobec Buildbox, ale osadzony w istniejących silnikach:

- Mind Map jako menedżer przepływu scen i poziomów.
- Smart Assets: import PNG/modelu powinien tworzyć sensowne ustawienia importu, prefab/obiekt, collider i domyślne zachowanie.
- Jeden spójny edytor zamiast przypadkowego mieszania okien narzędzia i silnika.
- Game Wizard z archetypami i szablonami startowymi.
- No-Code → Low-Code, czyli przejście od prostych węzłów do C#/Blueprintów bez migracji całego projektu.
- Opcjonalne węzły monetyzacji, reklamy, nagród, sklepu i revive.
- Optymalizacja przez batching, atlasing, pooling oraz opcjonalny tor DOTS/ECS.
- Asset Store, API własnych węzłów i marketplace rozszerzeń.
- Lazy loading i kuracja funkcji zamiast ładowania wszystkich możliwości silnika.

**Ograniczenia źródła:** rekomendacje prawne dotyczące dystrybucji Unity/Unreal są argumentami do audytu licencji, nie opinią prawną ani automatycznym pozwoleniem na redystrybucję. Wymogi licencyjne i warunki marketplace będą potwierdzane oddzielnie przed dystrybucją.

### 2.4 Tworzenie narzędzi wizualnych — różnice implementacyjne

Źródło pokazuje rozbieżne wersje podejścia Unity: starsze GraphView i nowszy kierunek Graph Toolkit. Roadmapa nie blokuje się na nazwie konkretnego pakietu. Adapter UI będzie oparty o stabilny kontrakt grafu; warstwa edytora zostanie dobrana po sprawdzeniu statusu i API dostępnego w przypiętej wersji Unity.

W Unreal nie wolno traktować węzłów edytora jako runtime'u. K2Node jest narzędziem kompilatora; dane domenowe muszą istnieć niezależnie od grafu edytora, a mapowanie debugowe musi zachować identyfikatory źródłowych węzłów.

### 2.5 Raporty „Poszukiwanie Najlepszego Game Buildera AI”

Sześć załączników jest w praktyce trzema parami wariantów bardzo podobnego raportu:

- `Poszukiwanie Najlepszego Game Buildera AI (1).pdf` i `(4).pdf` — wariant z opisem ApexForge, narracją, otwartym światem, autonomiczną logiką, cutscenami oraz audio/dubbingiem.
- `Poszukiwanie Najlepszego Game Buildera AI (2).pdf` i `(5).pdf` — krótszy wariant zawierający rozszerzony opis ApexForge, w tym zapis/wczytywanie postępu przez snapshot/Memento oraz telemetrykę i dynamic difficulty.
- `Poszukiwanie Najlepszego Game Buildera AI.pdf` i `(3).pdf` — dłuższy wariant porównawczy z platformami AI Game Builder, GDevelop, analizą ryzyka zamkniętych narzędzi, halucynacji, wzorców kodu, ML-Agents i QA.

Różnice między wariantami należy zachować w notatkach źródłowych, ale wspólne wymagania scalono do jednej roadmapy.

**Wnioski techniczne z raportów:**

- Rosebud, Revolt, World Labs/Marble, Makko, Reblin, GDevelop, narzędzia do agentowego kodowania, ML-Agents i Modl.ai mają być analizowane jako możliwe inspiracje, providery lub adaptery — nie jako obowiązkowe zależności rdzenia.
- Transparentność zmian AI, podgląd diffu i Rewind/rollback są wymaganiami produktu.
- LLM może generować błędny kod. Każda zmiana wymaga testów, walidacji silnika i akceptacji zgodnej z ryzykiem.
- Wzorce Object Pooling, Observer, State Machine, Abstract Factory i Memento powinny być dostępne jako sprawdzone biblioteki lub reguły generatora, nie tylko jako tekstowe zalecenia dla agenta.
- QA boty mogą testować kolizje, navmesh, przejścia poziomów, zachowanie mechanik i regresję wydajności.
- Koszt modeli, GPU i usług trzeba liczyć per zadanie i projekt. Ceny oraz rankingi modeli z raportów nie będą kodowane na stałe.

### 2.6 Notes_261024_204737.txt — Aether Engine

Plik przedstawia koncepcję UCM, NRC/VDFS, OmniScript/LLVM, LCTO, MPE, ARP, Aether-Net i wykonania lokalno-chmurowego z QPU.

**Status decyzji:** kierunek badawczy, nie zatwierdzony silnik produkcyjny. Twierdzenia o usunięciu BVH, redukcji pamięci o 94,2%, generowaniu klatek poniżej 0,4 ms, 1000 Hz i obsłudze QPU nie mają w pliku kompletnego kodu, benchmarków, opisanych eksperymentów ani weryfikowalnych wyników. Dołączony przykład Rust odwołuje się do niezdefiniowanych typów i funkcji oraz używa wskaźnika `*mut`; etykieta „Ready for Compile” nie jest potwierdzona zawartością.

**Decyzja:** nie blokujemy na tym rdzenia AETHER-FORGE. Zapisujemy te koncepcje jako osobny tor R&D z obowiązkowymi benchmarkami względem sprawdzonych rendererów, fizyki i kompilatorów. Żaden z tych mechanizmów nie może być reklamowany jako działający, dopóki nie przejdzie testów porównawczych.

---

## 3. Stan repozytorium na moment utworzenia tej roadmapy

### Potwierdzone w repozytorium

- `AGENTS.md` definiuje blokadę pojedynczego aktywnego zadania, zakaz przeskakiwania i obowiązek testów/symulacji.
- `ROADMAP.md` wskazuje AEF-001 jako zakończony, a AEF-002 jako pierwsze zadanie otwarte.
- `Tools/AetherForgeMCP` zawiera Pythonowy serwer MCP STDIO JSON-RPC, allowlistę narzędzi i walidatory domenowe.
- Testy istnieją w `Tools/AetherForgeMCP/tests`, ale nie należy uznawać ich za zaliczone bez rzeczywistego uruchomienia.
- Repozytorium zawiera istniejący projekt Unity: `Assets/Resources`, `Assets/Scripts/GameAllInOne.cs` i `Packages/manifest.json`.

### Niepotwierdzone jako działające

- aktywny Unity Editor Adapter;
- runtime i edytor grafów Mind Map/Asset Graph;
- pełny Unreal/Godot/GDevelop adapter;
- trwały agent orchestrator;
- worker-y GPU i Pixel Streaming;
- sandbox izolujący kod agentów;
- Android Studio/Compose klient;
- pełna produkcja assetów, dubbing, cutsceny, QA bots i pipeline wydawniczy.

Każdy z tych elementów pozostaje zadaniem roadmapy, dopóki nie istnieje kod, testy i potwierdzony wynik.

---

## 4. Status integracji — wspólny rejestr

Każdy silnik, serwer, repozytorium, tool, model i zewnętrzna usługa otrzymuje rekord w rejestrze z jednym statusem:

- `READY` — zweryfikowane, możliwe do uruchomienia w zdefiniowanym środowisku.
- `INTEGRATED` — podłączone przez przetestowany adapter.
- `ADAPTER_REQUIRED` — istnieje źródło lub endpoint, ale brakuje adaptera AETHER-FORGE.
- `EXTERNAL_DEPENDENCY` — usługa jest zewnętrzna; dostępność, klucz, koszt i SLA nie są kontrolowane przez AETHER-FORGE.
- `RESEARCH_REQUIRED` — materiał koncepcyjny albo niezweryfikowana technologia.
- `BLOCKED` — licencja, bezpieczeństwo, niezgodność techniczna lub brak warunków uniemożliwia integrację.

Każdy rekord musi zawierać: nazwę, rodzaj, URL/repozytorium, właściciela, wersję, licencję, sposób instalacji, możliwości, interfejs, wymagane uprawnienia, koszty, status, testy adaptera, datę ostatniej weryfikacji i plan wycofania.

**Poziom pokrycia jest osobnym polem i nie może być utożsamiany ze statusem:** CATALOG_ONLY (odnaleziono i opisano), METADATA_READ (działa odczyt metadanych), SOURCE_READ (bezpieczny odczyt źródeł), IMPORT_EXPORT (potwierdzony transfer/interoperacyjność), BUILD (reprodukowalny build), RUN (potwierdzone uruchomienie), TESTED_INTEGRATION (adapter przechodzi pełną macierz testów), ARCHIVED (historyczne/niedostępne). Dla każdego poziomu musi istnieć dowód, wersja i data testu.

**Nie kopiujemy wszystkich repozytoriów do monorepo.** Źródła pozostają właścicielami swojego kodu; AETHER-FORGE integruje je przez kontrakty i adaptery. Wyjątki wymagają decyzji architektonicznej i kontroli licencji.

---

## 5. Kolejne punkty realizacji — uporządkowana roadmapa

### AEF-001 — MCP Core i domenowe bramki walidacyjne
- [x] Zaimplementowane: transport STDIO JSON-RPC, allowlista narzędzi, walidatory narracji/świata/profilu Android, preflight assetów i wpis provenance.
- [x] Testy jednostkowe i protokołu są zapisane.
- **Uwaga:** istniejące testy trzeba rzeczywiście uruchomić przy najbliższym lokalnym przebiegu CI; sam plik testowy nie oznacza PASS.

### AEF-002 — Unity Editor Adapter **(DONE — 2026-12-22)**
Zakres:
1. Wykrywanie lokalnego projektu Unity i jego wersji bez modyfikowania plików.
2. Walidacja korzenia projektu: `Assets`, `Packages`, `ProjectSettings`; odrzucanie ścieżek poza root.
3. Odczyt katalogu scen, prefabów, skryptów, materiałów, tekstur i zależności.
4. Bezpieczny model odpowiedzi adaptera: URI/ścieżka względna, typ, GUID/metadane, rozmiar, hash i stan walidacji.
5. Read-only jako domyślny tryb; operacje zmieniające stan dostępne najpierw wyłącznie jako plan dry-run.
6. Wykrywanie błędów ścieżek, brakujących referencji, nieznanych typów i konfliktów GUID.
7. Adapter nie uruchamia dowolnego C#, powłoki, komend z promptów ani kodu z assetów.
8. Kontrakt portu domenowego niezależny od MCP; MCP tylko wystawia bezpieczne operacje.

Kryteria zaliczenia:
- testy na fixture projektu prawidłowego, pustego, niekompletnego i uszkodzonego;
- testy path traversal, symlink escape, Unicode, długich ścieżek i plików o nietypowych rozmiarach;
- deterministyczne katalogowanie i stabilne hashe;
- testy timeoutu, przerwanego odczytu i braku uprawnień;
- brak zmian w plikach projektu przy odczycie i dry-run;
- pełny raport operacji, który można odtworzyć i sprawdzić.

#### Stan implementacji AEF-002 — 2026-12-22 (ZAMKNIĘTY)

- [x] Read-only inwentaryzacja projektu, wersji Unity, katalogu assetów, GUID, referencji i zależności pakietów.
- [x] Odczyt zależności bezpośrednich z `Packages/manifest.json` oraz rozwiązanych i tranzytywnych wpisów z `Packages/packages-lock.json`.
- [x] Bezpieczny dry-run zmian ograniczony do kanonicznych ścieżek POSIX w `Assets/`; bez wykonywania operacji.
- [x] Deterministyczny raport dry-run z wersją schematu, listą operacji i `plan_sha256` do weryfikacji integralności.
- [x] Ochrona przed symlink escape, path traversal, powtarzanymi operacjami, niedozwolonymi znakami i nadmiernym rozmiarem wejścia.
- [x] Budżet skanowania 30 s, limit 50 000 plików, limit odczytu tekstu 2 MiB, limit hashowania assetu 512 MiB i limit planu 1 000 operacji.
- [x] Rozdzielenie kontraktu `UnityProjectPort` od transportu MCP; filesystem adapter implementuje port, a serwer MCP wywołuje port.
- [x] Testy fixture: projekt pusty, prawidłowy, niekompletny i uszkodzony; Unicode, długie ścieżki, konflikty GUID, symlinki, path traversal, nietypowe rozmiary, timeout, przerwany odczyt, brak uprawnień, błędny manifest i zależności tranzytywne.
- [x] Testy kontraktowe MCP: ekspozycja obu narzędzi Unity, bezpieczny odczyt, dry-run bez mutacji i stabilny hash raportu.
- [x] Dokumentacja zakresu, limitów, sposobu uruchomienia i jawnych granic integracji.
- [x] Lokalna, deterministyczna symulacja na snapshotcie źródeł odczytanych z `main`: `python -m compileall -q src tests` oraz `PYTHONHASHSEED=0 python -m unittest discover -s tests -v`; **54/54 PASS, exit code 0** (27 testów adaptera, 8 MCP, 19 domenowych).

**Zakres potwierdzonej implementacji:** adapter odczytuje i waliduje strukturę projektu z filesystemu oraz przygotowuje plan zmian; nie uruchamia procesu Unity Editor, nie jest pluginem Editor/IPC i nie wykonuje importu, zapisu ani usuwania assetów. Te funkcje nie należą do zamkniętego zakresu AEF-002 i nie są przedstawiane jako gotowe.

**Dowód i ograniczenie środowiska:** pliki źródłowe i testowe pobrano z gałęzi `main` przez GitHub i odtworzono w izolowanym workspace testowym. Bezpośredni `git clone` nie był dostępny z powodu błędu DNS w środowisku roboczym. Dedykowany workflow GitHub Actions `AEF-002 Unity Adapter Tests` został zarejestrowany, lecz zdalny run zakończył się `failure`; API nie zwróciło kroków ani logów jobów, dlatego nie traktujemy go jako dowodu błędu testów ani jako PASS. Zaliczenie opiera się na lokalnej symulacji zgodnie z kontraktem `AGENTS.md`.

**STOP CONDITION:** AEF-002 jest zamknięty. Następny punkt roadmapy to **AEF-003 — Canonical Game Production IR**. Nie rozpoczęto go w tej sesji.

### AEF-003 — Canonical Game Production IR

**Status: IN PROGRESS — implementacja i integracja MCP są zapisane na `main`; zamknięcie wymaga pełnej weryfikacji testów/symulacji z kodem wyjścia 0.**

Zakres implementacyjny:
- [x] Wersjonowany model `Project`, `World`, `Scene`, `Entity`, `Component`, `AssetRef`, `Graph`, `BuildProfile`, `AgentTask` i `Provenance`.
- [x] Oddzielny, typowany i deklaratywny `Narrative IR`; głęboko niemutowalny model danych, bez wykonywalnego kodu Unity/Unreal/Godot.
- [x] Jawne identyfikatory, typowane parametry oraz relacje właścicielskie z kontrolą wzajemnej spójności.
- [x] Schemat JSON 1.0.0 oraz deterministyczna migracja starego formatu 0.9.0 → 1.0.0, wraz z odrzucaniem pól mieszanych/niejednoznacznych i wyliczaniem brakujących kluczy idempotencji AgentTask.
- [x] Kanoniczny JSON (klucze sortowane, Unicode NFC, kompaktowy UTF-8), SHA-256 i round-trip serializacji.
- [x] Walidacja referencji, duplikatów, portów i typów (w tym wildcard `any` i odrębnego kanału `flow`), wymaganych wejść, osiągalności, silnie spójnych komponentów cyklicznych oraz zależności zadań. `cycle_policy` jawnie rozróżnia grafy acykliczne i dopuszczające pętle; grafy stanu dopuszczają pętle domyślnie i wymagają stanu początkowego, a grafy logiczne/danych bez startu sprawdzają wszystkie korzenie.
- [x] Dwukierunkowa interoperacyjność AEF-001: eksport danych IR z zachowaniem `graph_id` i `scene_id`; import payloadów do jawnego szkieletu IR z deterministycznymi ID Provenance, kontrolą licencji/hashy i ponowną walidacją. Nowy Graph może powstać wyłącznie z jawnym `scene_id` wskazującym istniejącą Scene; payload narracyjny nie nadpisuje istniejącego Graph typu logic/data/state.
- [x] Read-only kontrakty mapowania IR → Unity, IR → Unreal i IR → Godot; plan eksportu jest deterministyczny i nie wykonuje zmian w silniku.
- [x] Narzędzia MCP: `ir_validate_document`, `ir_canonicalize_document`, `ir_migrate_document`, `ir_import_aef001_payloads`, `ir_validate_aef001`, `ir_build_engine_export_plan`.
- [x] Limity wejścia IR: duplikaty kluczy JSON, NaN/Infinity, rozmiar, głębokość, liczba węzłów JSON, niekanoniczne URI AssetRef i budżet danych Narrative IR.
- [x] Granica JSON-RPC: identyfikatory wyłącznie string/finite number/null (bez boolean), brak odpowiedzi dla notyfikacji, ograniczony odczyt STDIO i odrzucanie niepoprawnych kontenerów `params` innych niż object/array.
- [x] Walidator kontraktów MCP egzekwuje finite `number`, `minLength`/`maxLength` i `minItems`/`maxItems`; przekroczenie `maxItems` kończy walidację kolekcji bez iteracji po nadmiarowych elementach.
- [x] `narrative_validate_graph` ma zamknięte schematy elementów `nodes` i `edges` (`additionalProperties: false`); nieznane pola są odrzucane na granicy MCP zamiast ignorowane.
- [x] Limity wejść MCP: `unity_inspect_project.root` i `unity_plan_changes.root` do 4096 znaków; `unity_plan_changes.operations` 1–1000; `narrative_validate_graph.nodes` 1–50000 i `edges` do 50000; identyfikatory node/edge oraz pola profilu/assetu mają jawne limity długości; `provenance_build_entry.human_modifications` do 50000 wpisów po maks. 4096 znaków.
- [x] Bezpośrednie walidatory domenowe egzekwują te same granice niezależnie od MCP: identyfikatory węzłów/krawędzi/grafów, sektorów, profili i assetów są kanoniczne i ograniczone do 128 znaków; graf ma do 50000 węzłów i 50000 krawędzi; pola asset-preflight mają jawne limity długości.
- [x] Builder provenance odrzuca nieznane klucze, błędne typy i Unicode, ogranicza modyfikacje do 50000 tekstów po maks. 4096 znaków i całkowity kanoniczny rekord do 1 MiB przed wyliczeniem SHA-256.
- [x] Builder provenance normalizuje teksty do Unicode NFC przed hashowaniem; test porównuje rekordy z tekstem złożonym i rozłożonym i wymaga identycznego SHA-256.
- [x] Zgodność AssetRef URI: runtime egzekwuje ten sam regex kanoniczny co opublikowany JSON Schema, limit 4096 znaków, lowercase scheme, authority/hostname, prawidłowy port oraz brak credentials/query/fragment/control characters.

**Testy i dowody:**
- Aktualna macierz repozytorium zawiera **193 metod testowych**: 27 Unity Adapter + 26 AEF-001 domain + 23 MCP + 117 IR. Liczby zweryfikowano przez zliczenie metod `test_*` w czterech plikach testowych na `main`.
- Testy obejmują stabilność hashy, normalizację Unicode, round-trip, migracje, deterministyczny seed fuzzingu (500 mutacji), limity zasobów (w tym łączny budżet bajtów NarrativeGraphIR), błędne/niejednoznaczne referencje, cykle i osiągalność, dwukierunkowy import/eksport AEF-001, ochronę przed nie-tekstowymi kluczami sekcji wejściowych, identyfikatory RPC, notyfikacje, ograniczony odczyt STDIO, liczby niefinitywne, nieprawidłowe `params`, limity długości/krotności kolekcji MCP, URI AssetRef i mapowania wszystkich trzech silników.
- Testy domenowe obejmują teraz przekroczenie limitów węzłów/krawędzi, niekanoniczne i nadmiernie długie ID w grafach, sektorach, profilach i assetach, dodatkowe klucze provenance, nieprawidłowy Unicode, limit 1 MiB oraz limity długości metadanych.
- Schemat JSON został ponownie sparsowany z wynikiem PASS; test granic regex URI w Pythonie potwierdził akceptację portów 80/65535 oraz odrzucenie 65536/99999, pustych portów, błędnych escape'ów procentowych, zakodowanych znaków sterujących i credentials.
- Test `test_published_asset_uri_pattern_matches_runtime_policy` porównuje dokładną wartość `_ASSET_URI_RE.pattern` z `AssetRef.uri.pattern` z JSON Schema; niezależna kontrola tekstu na aktualnym `main` potwierdziła równość łańcuchów, a izolowany probe Python regex przeszedł 2/2 przypadki akceptacji/odrzucenia.
- Izolowany harness granic domeny: 3/3 testy (URI, limity grafu/ID, shape/Unicode/rozmiar provenance). Harness odtwarza ograniczone funkcje, nie importuje pełnego pakietu z repozytorium; nie zastępuje testów `unittest`.

- Test `test_published_asset_uri_pattern_matches_runtime_policy` weryfikuje teraz równocześnie regex JSON Schema i runtime `validate_document()` dla URI akceptowanych/odrzucanych oraz URI przekraczającego 4096 znaków.
- `test_tool_schemas_enforce_string_and_collection_limits` sprawdza przez publiczne `dispatch()` za długą ścieżkę root, pustą listę operacji, 1001 operacji, za długi nested asset path i identyfikator node. Dodatkowo walidator schematu przerywa sprawdzanie elementów tablicy po przekroczeniu `maxItems`.
- `test_narrative_graph_tool_rejects_unknown_node_and_edge_fields` sprawdza przez publiczne `dispatch()`, że nieznane właściwości węzłów i krawędzi są odrzucane.
- **Lokalne, izolowane probe'y helperów**: 6/6 testów granicy JSON-RPC/liczb; 4/4 testy długości/krotności kolekcji/finite-number; osobny probe URI potwierdził 3 przykłady akceptowane, 8 postaci odrzucanych oraz odrzucenie URI ponad limit. Są to testy wycinków logiki odtworzonych w harnessie, nie uruchomienie całego pakietu `AetherForgeMCP`.
- Najnowszy run `AEF-003 Canonical Production IR Tests`: `52118310827` (commit `429f471df3bd646c0d8aea8ddfc237872dad2a10`, run #153). Wszystkie cztery joby Linux/Windows × Python 3.11/3.12 zakończyły `failure` z `runner_id=0`, pustym `runner_name` i `steps=[]`; żaden krok kompilacji/testów nie wystartował. Ponowienia i wcześniejsze świeże runy wykazują ten sam objaw; logi jobów nie powstają (GitHub API zwraca `BlobNotFound`).
- Oficjalna strona statusowa GitHub 2026-12-23 nie wskazywała aktywnego incydentu Actions. Zgłoszenie społeczności GitHub z 2026-12-19 opisuje podobne `runner_id=0`, pusty `runner_name` i brak kroków w innych repozytoriach: https://github.com/orgs/community/discussions/215971. Jest to korelacja objawów, nie dowód przyczyny w tym repozytorium.
- W tej sesji nie było dostępnego lokalnego wykonawcy repozytorium ani hostowanego runnera z uruchomionymi krokami. Nie uruchomiono płatnego compute.
- **Nie deklarować PASS ani DONE.** Pełny pakiet nie został uruchomiony na rzeczywistym repozytorium. Wymagane polecenia z katalogu `Tools/AetherForgeMCP`: `python -m compileall -q src tests` oraz `PYTHONHASHSEED=0 python -m unittest discover -s tests -v`; oba muszą zakończyć się kodem 0. Po pierwszym błędzie poprawić kod i powtórzyć całą macierz.

**Granice aktualnej implementacji:** kontrakty Unity/Unreal/Godot są manifestami mapowania i nie stanowią jeszcze kompilatorów ani edytorowych adapterów wykonawczych. AEF-003 nie zapisuje plików projektu, nie importuje assetów do silnika i nie uruchamia skryptów silnikowych.

**STOP CONDITION:** AEF-003 pozostaje otwarty do przejścia pełnej weryfikacji. Nie rozpoczynać AEF-004.
### AEF-004 — Dual Graph Overlay Runtime
1. Model Mind Map jako grafu przepływu ekranów, poziomów, światów i stanów globalnych.
2. Model Asset Graph jako grafu zachowań encji.
3. Płaska serializacja: lista węzłów z GUID + lista połączeń z portami.
4. Katalog typów węzłów: event, action, condition, data, flow-control i engine-specific.
5. Walidacja zgodności typów portów i reguły wykonania.
6. Runtime interpreter deterministyczny, ograniczony budżetem kroków/czasu.
7. Blackboard dla stanu lokalnego, encji i globalnego projektu.
8. Obsługa pętli z jawnym limitem iteracji; odrzucenie niekontrolowanych cykli.
9. Undo/Redo, diff grafu, wersjonowanie i live debugging po GUID.
10. Mapowanie grafów do natywnych funkcji adapterów; bez kodu generowanego bez testów.

Kryteria zaliczenia:
- testy grafów prostych, rozgałęzionych, pętli, dead-end, cykli i błędnych portów;
- identyczny wynik symulacji dla tego samego seed i wersji IR;
- testy pauzy, wznowienia, serializacji, undo/redo i migracji.

### AEF-005 — Open-World Data Model
1. Sektory świata, biome, granice komórek, seed i reguły generacji.
2. Metadane streamingu, priorytet ładowania, unload i budżety zasobów.
3. HLOD/LOD, referencje do assetów i poziomy szczegółowości.
4. Punkty zainteresowania, ścieżki, spawn zones, strefy questów i warstwy świata.
5. Proceduralne reguły generacji jako dane/IR, nie kod wykonywany bez kontroli.
6. Import/eksport do Unity scenes, Unreal World Partition/PCG i Godot scenes.
7. Kontrakty na Gaussian Splat/point cloud/mesh jako różne typy reprezentacji — bez zakładania, że każda reprezentacja jest w pełni edytowalna.

Kryteria zaliczenia:
- powtarzalność mapy dla seed;
- testy granic sektorów, streamingu, unload, brakujących assetów i budżetów;
- symulacja ograniczonej pamięci i przepustowości.

### AEF-006 — Asset Pipeline Adapter
1. Wspólny Asset Manifest i Asset ID niezależny od silnika.
2. Import 2D i 3D: tekstury, sprite sheets, atlas, GLB/glTF, FBX, USD, audio i wideo.
3. Walidacja geometrii: topologia, liczba trójkątów, normal maps, rig, skala, jednostki i LOD.
4. Optymalizacja tekstur, kompresji i formatów docelowych (np. KTX2) przez jawne narzędzia.
5. Smart Assets: reguły tworzenia prefabów, colliderów, materiałów i zachowań z profili importu.
6. Blender/mesh processing adapter jako odizolowany worker.
7. Asset provenance/AIBOM: hash źródła, generator, model, wersja, prompt hash, autorstwo/edycje, licencja i prawo do użycia komercyjnego.
8. Quarantine dla assetów nieznanych, podejrzanych lub bez licencji.
9. Wersjonowanie i cache assetów z kontrolą integralności.

Kryteria zaliczenia:
- testy uszkodzonych plików, złośliwych metadanych, rozmiarów i niezgodnych formatów;
- identyczny hash po transferze;
- brak automatycznego importu do projektu bez zatwierdzonego manifestu;
- polityki licencji blokują niezgodny eksport.

### AEF-007 — Unreal Engine Adapter
1. Odrębny adapter/plugin, nie kopia Unity Adapter.
2. Odczyt projektu, map, assetów, Blueprintów, komponentów i Sequencer.
3. Runtime/Editor modules i wersjonowane capabilities.
4. Mapowanie IR do Blueprints oraz bezpiecznych wywołań C++.
5. Późniejszy tor K2Node/kompilacja grafów do natywnych wywołań.
6. Obsługa Sequencer, World Partition i PCG przez allowlistę.
7. Dry-run, walidacja, diff, log i rollback.
8. Opcjonalne funkcje UE experimental muszą być oznaczone flagą eksperymentalną i wyłączone w profilu produkcyjnym.

Kryteria zaliczenia:
- fixture projektów UE i testy zgodności wersji;
- blokowanie metod spoza allowlisty;
- testy importu/exportu, przerwanego wykonania i rollbacku;
- brak automatycznego wstrzykiwania dowolnego kodu.

### AEF-008 — CI/CD jakości kodu i adapterów (bez końcowej publikacji APK/AAB)
1. Pipeline testów jednostkowych, integracyjnych, statycznych i symulacyjnych dla rdzenia.
2. Macierz wersji engine adapterów i sprawdzanie kontraktów.
3. Testy deterministyczne, testy kompatybilności IR i schema breaking checks.
4. SBOM/AIBOM, skanowanie sekretów, zależności i licencji.
5. Artefakty testowe z hashami i raportem.
6. Build’y kontrolne silników w środowisku izolowanym.
7. Mechanizm rollbacku adaptera i konfiguracji po regresji.
8. Rozdzielenie wyniku symulacji od wyniku na rzeczywistym urządzeniu/sprzęcie.

Kryteria zaliczenia:
- pipeline przechodzi na czystym środowisku;
- testy awarii zależności, brakującego SDK i niedostępnego silnika;
- brak sekretów w logach i artefaktach;
- release publiczny nie jest częścią tego etapu.

### AEF-009 — Studio UX i MCP Apps
1. Dashboard projektów i kreator projektu.
2. War Room: status agentów, kolejka zadań, historia kroków i koszty.
3. Widok Mind Map i Asset Graph.
4. Scene/World Editor z inspektorem domenowym.
5. Code Diff Reviewer i podgląd zmian agenta.
6. Asset Forge i panel licencji.
7. Stany UI Idle/Loading/Success/Empty/Error dla każdego przepływu.
8. Lazy loading modułów, skróty klawiaturowe, obsługa myszy/pada/rysika.
9. MCP Apps jako dodatkowa powierzchnia interakcji, nie jedyny frontend.

Kryteria zaliczenia:
- testy dostępności, nawigacji, pustych danych i awarii adaptera;
- UI nie blokuje się podczas długich zadań;
- stan UI odzwierciedla rzeczywisty stan backendu.

### AEF-010 — Security/Resilience Hardening
1. AuthN/AuthZ dla serwera i API; RBAC/ABAC oraz capability tokens.
2. Zakresy uprawnień przypisane do projektu, użytkownika, adaptera i konkretnej akcji.
3. Podpisy i pinning schematów narzędzi.
4. Walidacja wszystkich wejść i odpowiedzi, limity rozmiaru/depth/time.
5. Separacja promptów, danych projektu i wyników zewnętrznych narzędzi.
6. Sanitizer wyników niezaufanych źródeł; Tool Poisoning i prompt injection traktowane jako dane, nigdy instrukcje sterujące.
7. Idempotency keys, replay protection, rate limits, timeout i cancellation.
8. Redakcja sekretów i danych osobowych w logach.
9. Append-only audit log; agenci nie mogą usuwać śladów wykonania.
10. Testy Blue Team: path traversal, SSRF, command injection, deserialization, token leakage, privilege escalation, symlink escape i race conditions.

Kryteria zaliczenia:
- testy negatywne każdej granicy zaufania;
- brak sekretów w logach;
- akcja bez właściwego scope odrzucona przed wykonaniem;
- każda akcja zmieniająca dane ma audyt i politykę rollbacku.

### AEF-011 — Project Runtime, Persistence i Workspace
1. Model Project/Workspace/Member/Role/Environment.
2. Trwały stan projektu, historia zmian i wersje dokumentacji.
3. Repozytorium metadanych i oddzielny storage plików binarnych.
4. Transakcje, optimistic concurrency i wykrywanie konfliktów.
5. Outbox/inbox do synchronizacji i idempotentnego przetwarzania zdarzeń.
6. Autosave, checkpoints, restore i historia wersji.
7. Game Design Bible: reguły świata, postaci, nazwy, lore, ograniczenia i decyzje zatwierdzone przez użytkownika.
8. Import PDF/DOCX/TXT/MD/kodu: ekstrakcja, chunking, źródło, hash, przypisanie do projektu i cytowalność.
9. Każdy nowy materiał użytkownika przechodzi pipeline ingestion, ekstrakcji, klasyfikacji, weryfikacji i aktualizacji indeksu wiedzy; nie wykonuje kodu z dokumentu.

Kryteria zaliczenia:
- testy odtworzenia stanu po restarcie i crashu;
- konflikty dwóch zapisów nie nadpisują po cichu danych;
- retry nie duplikuje zdarzeń ani artefaktów;
- można wskazać źródło każdej wygenerowanej specyfikacji.

### AEF-012 — Engine Registry i Lifecycle
1. Rejestr Unity, Unreal, Godot, GDevelop i kolejnych silników.
2. Capability manifest zamiast samej nazwy silnika.
3. Wersje, wymagane SDK, platformy, ograniczenia i licencje.
4. Adapter lifecycle: discover → authenticate → health → capability check → execute → verify → shutdown.
5. Readiness status zgodny z rozdziałem 4.
6. Testy zgodności adaptera z IR.
7. Failover tylko do silnika, który deklaruje zgodne możliwości.
8. Zewnętrzny serwer nie otrzymuje dostępu do całego workspace.


**Rozszerzenie zakresu AEF-012 — rejestr uniwersalny:**
- Katalog obejmuje wszystkie odnalezione silniki i środowiska: współczesne, historyczne, open source, komercyjne, zamknięte, porzucone, edukacyjne, retro, web, mobile, desktop, console, XR oraz wyspecjalizowane runtime'y.
- Rozróżniamy pełny game engine, framework/bibliotekę, renderer, physics engine, edytor, runtime, middleware, narzędzie DCC i platformę UGC. Sam fakt obecności w katalogu nie oznacza, że dany element jest silnikiem ani że może być redystrybuowany.
- Rejestr przechowuje aliasy, twórcę/właściciela, historię nazw i wersji, okres aktywności, EOL/archiwizację, języki skryptowe, renderer, fizykę, audio, narzędzia edytora, platformy docelowe, system assetów, formaty import/export, API, SDK, licencję, koszty, ograniczenia i oficjalne źródła.
- Lista kandydatów jest dynamiczna i nie zamyka się na Unity/Unreal/Godot/GDevelop. Uwzględnia m.in. Bevy, O3DE, Flax, Stride, Defold, Cocos, GameMaker, Construct, RPG Maker, Ren'Py, Phaser, Babylon.js, Panda3D, raylib, SDL, Torque3D, Ogre i Irrlicht oraz silniki historyczne/komercyjne, jeśli istnieją wiarygodne źródła.
- **Źródło rozszerzające — GitHub Collection `Game Engines`:** przeanalizowany plik `github/explore/collections/game-engines/index.md` zawiera 64 wpisy i 63 unikalne repozytoria (duplikat `stride3d/stride`). Pełna inwentaryzacja znajduje się w `docs/research/github-game-engines-collection.md`. Wszystkie 63 unikalne upstreamy zostały podłączone jako przypięte gitlinki `160000` w `ThirdParty/GameEngines/<owner>/<repository>`; konfiguracja jest w `.gitmodules`, a dokładne commity i metadane w `docs/research/game-engine-submodule-lock.json`. `scripts/checkout_game_engines.sh` pobiera/materializuje wszystkie źródła w working tree. Gitlinki nie duplikują blobów upstream w głównym repozytorium i nie stanowią jeszcze adapterów AETHER-FORGE. Siedem repozytoriów ma status archived na GitHub; każde wymaga dalszej klasyfikacji, weryfikacji licencji, API i capabilities przed buildem lub dystrybucją. Ta integracja źródeł nie oznacza ukończenia AEF-012 ani nie zmienia warunków zamknięcia AEF-003.
- Adapter powstaje wyłącznie wtedy, gdy istnieje legalna i techniczna ścieżka dostępu. Dla silnika zamkniętego, wycofanego lub zależnego od niedostępnego SDK dopuszczalny jest status katalogowy/archiwalny zamiast fałszywej deklaracji integracji.
- Każdy adapter deklaruje capability manifest, zgodność wersji, API, platform, formatów i licencji; adaptery nie mogą podszywać się pod pełną obsługę przy częściowym imporcie.

### AEF-013 — Tool/Provider Registry
1. Katalog zewnętrznych usług, modeli LLM, generatorów assetów, audio/video, QA i narzędzi produkcyjnych.
2. Jednolity interfejs capability, limity, cennik, region, retencja danych i warunki licencji.
3. Provider adaptery z retry/backoff, timeout, circuit breaker i cache.
4. Klucze API wyłącznie po stronie serwera/proxy; nigdy w aplikacji mobilnej ani repo.
5. Tryb lokalny i provider substitution — można zmienić dostawcę bez zmiany modelu domenowego.
6. Rejestr repozytoriów własnych i zewnętrznych, bez kopiowania obcego kodu bez licencji.

Kryteria zaliczenia:
- testy awarii, limitów, braku klucza i zmiany wersji dostawcy;
- poprawny fallback lub jawny stan Error/Unavailable;
- wyliczenie kosztu przed wykonaniem płatnego zadania.


**Rozszerzenie zakresu AEF-013 — federacja źródeł i providerów:**
- Katalog obejmuje forge'y hostowane i self-hosted, publiczne i prywatne repozytoria, niezależne instancje Git, archiwa źródeł, package registries, rejestry kontenerów, indeksy modeli i datasetów, katalogi assetów, dokumentację techniczną oraz archiwa oprogramowania.
- Początkowa lista konektorów do oceny (nie zamknięta lista obsługiwanych integracji): GitHub, GitLab, Hugging Face, Codeberg/Forgejo, Gitea, SourceHut, Bitbucket, Azure DevOps, Gitee, SourceForge, GNU Savannah, Launchpad, Apache/Gerrit/Gitiles, Radicle oraz dowolny dostępny endpoint Git; dla wersjonowania także Git, SVN, Mercurial, Perforce/Helix Core i Fossil.
- Źródła pakietów i artefaktów obejmują m.in. npm, PyPI, crates.io/Cargo, Go Modules, Maven/Gradle, NuGet, RubyGems, Packagist/Composer, Hex, Hackage, CPAN, Swift Package Manager, CocoaPods, Pub, Conda, CRAN, Conan, vcpkg, LuaRocks, Haxelib, Deno, Homebrew i rejestry OCI/Docker. Katalog przyjmuje kolejne ekosystemy bez zmian w domenie.
- Wymagane są konektory API, natywne protokoły VCS, import archiwów oraz możliwość rejestracji własnego/self-hosted endpointu. Brak oficjalnego API nie uprawnia do łamania regulaminu, obchodzenia uwierzytelnienia lub niekontrolowanego scrapingu.
- Repozytoria użytkownika z różnych organizacji i platform muszą być indeksowane w jednym portfolio; projekt może zależeć od wielu repozytoriów zewnętrznych. Domyślnie odczyt jest read-only, a zapis, mirror, fork, clone, publikacja i synchronizacja dwukierunkowa wymagają odpowiedniej zgody i uprawnień.
- Katalog zachowuje canonical URL/ID, provider, branch/tag/commit, właściciela, visibility, licencję, zależności, hash, historię synchronizacji, poziom dostępu i provenance. Duplikaty są wykrywane po identyfikatorach, URL i zawartości; nie wolno utożsamiać dwóch różnych projektów tylko po nazwie.

### AEF-014 — Multi-Agent Production Runtime
1. Supervisor/Executive Director i hierarchiczne zespoły specjalistów.
2. Role: Narrative, Gameplay/Systems, Asset/World, Voice/Lip-Sync, Cutscene, Sound, QA/Profiler/Build.
3. Kontrakt zadania: wejście, wymagane źródła, ograniczenia, wynik, koszt, timeout i akceptacja.
4. Workflow trwały i wznawialny; checkpointy i idempotentne kroki.
5. Krytyk/Reviewer porównuje wynik z wymaganiami oraz IR.
6. A2A jako pozioma delegacja; MCP jako pionowy dostęp do narzędzi.
7. HITL przed zmianą krytyczną, zakupem, publikacją i przekroczeniem budżetu.
8. Pamięć współdzielona projektu tylko z wersjonowanymi i potwierdzonymi faktami.

Kryteria zaliczenia:
- deterministyczny symulator agentów dla testów;
- wznowienie workflow po awarii bez powielenia kosztownej akcji;
- brak samodzielnego zatwierdzania zmian przez agenta;
- porównanie wyniku z GDD/IR i raportem QA.

### AEF-015 — LLM Router, Model Evaluation i Cost Guard
1. Routing według zadania, jakości, opóźnienia, lokalizacji danych i kosztu.
2. Modele lokalne jako opcja offline; modele zewnętrzne przez adaptery.
3. Benchmark jakości kodu, logiki grafu, narracji i analizy obrazu na własnym zestawie testowym.
4. Pomiar TTG (time-to-gameplay), kosztu na iterację, liczby napraw i regresji.
5. Budżet dzienny/projektowy, limity tokenów, kredytów i godzin GPU.
6. Użycie cache i ograniczenie powtarzanych kontekstów.
7. Model nie jest wybierany na podstawie stałego rankingu z PDF — decyzję napędzają benchmark i aktualny cennik.

### AEF-016 — Sandboxed Code & Script Execution
1. Interfejs domenowy dla uruchamiania Luau/GDScript/C#/Python/C++ build steps.
2. Profile sandboxa zależne od języka i engine adaptera.
3. Zakaz dostępu do hosta, sekretów, metadanych chmury i sieci prywatnej.
4. Limit CPU, pamięci, czasu, plików i egress.
5. Zapis tylko do katalogu roboczego przypisanego do joba.
6. Wyjściowy patch przechodzi parser, static checks, testy i review.
7. Symulator microVM do lokalnych testów; produkcyjny backend Firecracker/E2B jest wymiennym adapterem.

Kryteria zaliczenia:
- próby escape, resource exhaustion i nieautoryzowanego dostępu odrzucone;
- zabicie procesu przy timeout bez pozostawienia osieroconych jobów;
- wynik jest odtwarzalny i powiązany z hashem wejścia.


**Rozszerzenie zakresu AEF-016 — wielojęzyczne wykonanie:**
- Sandbox ma profile dla każdego zatwierdzonego toolchainu: kompilator/interpreter, linker, runtime, package manager, skrypt builda i zależności. Nie zakładamy jednego uniwersalnego sandboxa dla wszystkich ABI i runtime'ów.
- Dozwolone języki i wersje wynikają z podpisanego manifestu toolchainu. Nieznany compiler, plugin, package hook lub skrypt trafia do kwarantanny i nie jest wykonywany automatycznie.
- Obsługiwane przepływy obejmują build, test, lint, static analysis, debug i profiling wyłącznie tam, gdzie odpowiedni adapter faktycznie istnieje.
- Testy obejmują escape, command injection, supply-chain compromise, dependency confusion, złośliwe skrypty instalacyjne, resource exhaustion, sieć, filesystem, symlinks, timeouts i przerwanie procesu. Wynik jest przypisany do hashy źródeł, toolchainu i zależności.

### AEF-017 — Narrative, Quest, Gameplay State i Save Runtime
1. Story Bible, postacie, relacje, lokacje, wydarzenia i ograniczenia kanonu.
2. Dialog Graph z warunkami, zmiennymi i zakończeniami.
3. Quest Graph, cele, etapy, inventory i event bus.
4. State Machine i Observer jako wzorce wspierane przez biblioteki domenowe.
5. Save/Load w modelu Memento/snapshot: zapis stanu domenowego, nie kopii całego świata.
6. Migracje zapisów i ochrona przed uszkodzeniem danych.
7. Walidacja sprzeczności, niedostępnych questów, soft-locków i dead-endów.
8. Eksport do Unity/Unreal/Godot przez adaptery.

Kryteria zaliczenia:
- testy round-trip zapisu i odtwarzania;
- testy migracji, crash podczas zapisu i wersji starszych;
- symulacje wszystkich ścieżek grafu i osiągalności zakończeń.

### AEF-018 — 2D/3D Content, Audio i Cinematic Production
1. Asset generation adaptery 2D/3D i pipeline czyszczenia/optimizacji.
2. Sprite style anchors, sprite sheets i walidacja spójności animacji.
3. OpenUSD jako format wymiany złożonych scen, GLB/glTF dla lekkich modeli i FBX dla wybranych rigów/animacji — po sprawdzeniu zgodności.
4. Voice direction, obsada, dubbing PL/multi, tagi emocji i transkrypcja.
5. Lip-sync: lekki tor 2D/viseme oraz oddzielny worker dla realistycznych postaci 3D.
6. SFX, Foley, muzyka adaptacyjna i adaptery Wwise/FMOD/MetaSounds.
7. Timeline cutscen, kamery, animacja, Sequencer i Movie Render Graph.
8. Licencje muzyki, głosów, klonów głosu i assetów są kontrolą eksportu, a nie polem opisowym.

Kryteria zaliczenia:
- walidacja formatu, synchronizacji, czasu, kanałów i poziomów audio;
- kontrola licencji blokuje nieuprawniony eksport;
- testy assetów niekompletnych i niedostępnego providera;
- wersjonowanie i powiązanie wszystkich wyników z konkretną sceną/questem.

### AEF-019 — QA Automation i Playtest Agents
1. Unit, integration, engine automation, headless builds i smoke tests.
2. Boty eksplorujące poziomy, przejścia, navmesh, kolizje i mechaniki.
3. Scenariusze testowe z seedami i replayem.
4. Raport błędu z pozycją w świecie, stanem, logiem, zrzutem i krokiem reprodukcji.
5. Testy race conditions, save corruption, utraty danych i długiego działania.
6. Adapters dla zewnętrznych platform QA — opcjonalne.
7. Krytyczna pętla repair: issue → patch → test → compare → promote tylko po przejściu bramek.

Kryteria zaliczenia:
- każde wykrycie ma reprodukowalny seed/scenariusz albo jawnie oznaczoną niepewność;
- brak regresji w zestawie testów referencyjnych;
- testy obciążenia i soak z raportem percentyli.

### AEF-020 — Performance, Runtime Telemetry i Dynamic Difficulty
1. Budżety CPU/GPU/RAM/VRAM, draw calls, asset memory i streaming.
2. p50/p95/p99 opóźnień oraz frame timing, FPS, czas ładowania i zużycie pamięci.
3. Profilowanie Unity/Unreal/Godot przez adaptery.
4. Object pooling, atlasing, batching, LOD i ECS/DOTS jako optymalizacje wybierane na podstawie pomiarów.
5. Telemetria gameplay: czas stref, śmierci, celność, użycie mechanik i trudność.
6. Dynamic difficulty jako opcjonalny system z ograniczeniami i możliwością wyłączenia.
7. RL/ML-Agents jako osobny, ewaluowany adapter; nie steruje krytyczną logiką gry bez zatwierdzonych reguł.

Kryteria zaliczenia:
- baseline przed i po optymalizacji;
- testy na profilach sprzętowych i urządzeniach referencyjnych;
- budżety nie mogą pogarszać się bez jawnego wyjątku.

### AEF-021 — VCS, Offline-First i Collaboration
1. Integracja z Git oraz adaptery dla wybranych systemów binarnych VCS (np. Perforce/Diversion), bez twardego lock-in.
2. LFS i duże binaria obsługiwane przez serwerowy proxy/transfer, nie pełne klonowanie na telefonie.
3. Sparse checkout/cache, transfer chunked/resumable i weryfikacja SHA-256.
4. Outbox/inbox, synchronizacja zmian offline i retry.
5. Konflikty tekstowe przez merge, konflikty binarnych scen/assetów przez reguły domenowe i jawne rozwiązanie.
6. Soft locks i blokady zasobów dla pracy wielu agentów/użytkowników.
7. Checkpointy, rollback i możliwość odtworzenia rewizji projektu.

Kryteria zaliczenia:
- testy offline/online, częściowych transferów, duplikacji zdarzeń i konfliktów;
- brak cichej utraty zmian;
- przywrócenie projektu do wskazanej rewizji.


**Rozszerzenie zakresu AEF-021 — repozytoria i źródła nie-Git:**
- Obsługa federacji GitHub/GitLab i alternatywnych forge'ów, self-hosted Git oraz VCS innych niż Git (SVN, Mercurial, Perforce/Helix, Fossil; dodatkowe systemy przez adapter).
- Import z archiwów ZIP/TAR i lokalnych katalogów jest pełnoprawnym wejściem projektu: kontrola ścieżek, symlinków, rozmiaru, sum kontrolnych, manifestu, licencji i plików wykonywalnych.
- Obsługiwane są duże repozytoria, submodules/subtrees, Git LFS i duże artefakty przez selective checkout, chunking, resumable transfer i kontrolę SHA-256. Telefon nie musi pobierać pełnego monorepo.
- Każdy connector ma testy paginacji, limitów API, rate limit, przerwanego transferu, wznowienia, konfliktu, usuniętego/zmienionego refa, token expiry i braku uprawnień.

### AEF-022 — Local Execution & Preview Tiers
1. Tier 1: lekkie 2D/casual lokalnie.
2. Tier 2: Indie/AA 3D hybrydowo.
3. Tier 3: AAA na zewnętrznych workerach lub lokalnej stacji deweloperskiej o odpowiednich zasobach.
4. Automatyczny resolver profilu na podstawie capabilities, pamięci, temperatury, GPU i licencji.
5. Symulowane ograniczenia zasobów oraz automatyczne odciążanie komponentów.
6. Podgląd sceny i gry, kontrola wejścia, logi oraz capture.
7. Żadna aplikacja mobilna nie próbuje samodzielnie uruchamiać profilu przekraczającego bezpieczny budżet.

Kryteria zaliczenia:
- deterministyczne przełączanie profili;
- testy braku GPU, throttlingu, presji pamięci i utraty sieci;
- poprawny fallback z zachowaniem stanu projektu.

### AEF-023 — Cloud Compute, GPU Build Farm i Streaming
1. Provider-neutral GPU worker contract.
2. Kolejkowanie, scheduler, limity, priorytety i koszt joba.
3. Workery renderu, asset processing, headless build i audio/lip-sync.
4. Autoscaling z bezczynności, limity równoległości i awaryjne zamykanie kosztownych instancji.
5. Przekazywanie tylko URI i hasha dużych artefaktów w stanie workflow.
6. WebRTC/Pixel Streaming jako osobny kanał obrazu; gRPC/REST/zdarzenia do sterowania.
7. EU data residency, backup, replikacja i disaster recovery jako konfiguracja środowiska.
8. Lokalny symulator klastra/GPU do testów awarii i opóźnień.

Kryteria zaliczenia:
- testy utraty workera, przerwanego streamu, retry i kolejki;
- koszt jest liczony przed uruchomieniem;
- brak utraconych artefaktów i podwójnego fakturowania joba.

### AEF-024 — Desktop/Web Studio Control Plane
1. Główny interfejs produkcyjny dla dashboardu, project workspace i War Room.
2. Scene/world editor, Mind Map, Asset Graph, asset forge, code review i audio/cinematic workbenches.
3. Obsługa dużych ekranów, skrótów i drag-and-drop.
4. Własny interfejs AETHER-FORGE zamiast próby wyświetlania wszystkich natywnych okien silników.
5. Użytkownik może przejść do pełnego edytora silnika, ale projekt nie traci formatu pośredniego.

Kryteria zaliczenia:
- pełny scenariusz brief → projekt → scena → preview → QA z poziomu jednego workspace;
- testy awarii backendu i ponownego połączenia;
- UI odzwierciedla uprawnienia i status zadania.

### AEF-025 — Android Control Plane
1. Aplikacja Android w Kotlin/Compose jako klient serwera, nie zamiennik wszystkich desktopowych edytorów.
2. Dashboard, chat/director, akceptacje HITL, podgląd, telemetria i lekka edycja.
3. Lokalne Godot/Filament preview tylko w obsługiwanym profilu.
4. Rozdzielenie danych i dużych assetów; pobieranie wybranych paczek na żądanie.
5. Budżet RAM i termiki, foreground services, UIDT/resumable transfer oraz bezpieczeństwo tokenów.
6. Kontrakty gRPC/Protobuf lub inny wybrany transport po benchmarku.
7. Moduły Androida dzielone zgodnie z rzeczywistymi granicami funkcjonalnymi; nie kopiujemy automatycznie liczby 37 modułów z referencyjnego PDF.

Kryteria zaliczenia:
- testy UI, lifecycle, Doze, offline, memory pressure i odzyskiwania transferu;
- brak kluczy API w APK;
- osobne benchmarki cold/warm start i płynności edytora.

### AEF-026 — Extensibility, Custom Nodes i Marketplace
1. Publiczny kontrakt własnego node/tool/engine adaptera.
2. SDK i dokumentacja dla twórców rozszerzeń.
3. Podpisywanie, provenance, wersjonowanie i izolacja rozszerzeń.
4. Katalog szablonów, assetów i węzłów z filtrami licencji.
5. Moderacja, zgłoszenia, kompatybilność i wycofywanie złośliwych/niezgodnych rozszerzeń.
6. Import rozszerzenia w trybie quarantine i review przed uruchomieniem.


**Rozszerzenie zakresu AEF-026 — Universal Adapter SDK:**
- SDK pozwala dodawać adaptery języków, kompilatorów, silników, runtime'ów, edytorów, VCS, forge'ów, package registries, modeli, datasetów, narzędzi DCC i QA.
- Każde rozszerzenie publikuje maszynowo czytelny manifest: identyfikator, wersję, capabilities, zgodność API/IR, wymagania hosta, uprawnienia, licencję, pochodzenie, zależności, koszty, limity, testy i rollback.
- Rozszerzenia są podpisane, wersjonowane, izolowane, skanowane i uruchamiane w quarantine; zmiana wersji wymaga testów kontraktowych i kompatybilności wstecznej.
- Zewnętrzny plugin nie otrzymuje automatycznie dostępu do całego workspace, sieci, sekretów ani pozostałych adapterów.

### AEF-027 — Monetization & LiveOps Nodes
1. Abstrakcja reklam i IAP przez adaptery dostawców.
2. Węzły rewarded/interstitial/banner, sklep, waluta, skórki, revive i nagrody.
3. Reguły prywatności, zgody użytkownika i ograniczenia wiekowe.
4. Testowe środowisko sandbox billing/ads.
5. Walidacja manifestów i konfiguracji platform przy budowaniu.
6. Monetyzacja jest opcjonalną funkcją projektu; nie jest domyślnie włączana.

### AEF-028 — Research Track: Aether Engine
1. Rozbicie UCM, NRC/VDFS, OmniScript, MPE i ARP na osobne hipotezy mierzalne.
2. Benchmark przeciw Unity/Unreal/Godot rendererom, standardowym fizykom i istniejącym kompilatorom.
3. Prototyp IR→LLVM tylko dla ograniczonego, formalnie zdefiniowanego podzbioru.
4. Bezpieczny model pamięci bez niekontrolowanych wskaźników.
5. Symulacje CPU/GPU/NPU i opóźnień edge-cloud; QPU nie jest wymagane do zaliczenia.
6. Każda hipoteza ma metrykę, baseline, seed, zestaw danych i test niezależnej reprodukcji.

Warunek awansu do produkcji:
- udokumentowany kod źródłowy, build, testy, benchmarki oraz wyraźna przewaga względem baseline;
- brak marketingowych deklaracji wydajności przed pomiarem;
- nie blokuje ani nie zastępuje stabilnego renderera/fizyki.

## 6. Wymogi wspólne dla każdego etapu

Każdy etap — bez wyjątku — ma zawierać:

1. Kontrakt domenowy i granice Clean Architecture.
2. Implementację kompletną, bez pustych funkcji i placeholderów.
3. Testy jednostkowe krytycznej logiki oraz integracyjne adapterów.
4. Symulator zależności z opóźnieniami, błędami, offline i fault injection tam, gdzie sprzęt/usługa nie jest dostępna.
5. Testy idempotencji, konfliktów, retry, timeoutów i cancellation.
6. Logi strukturalne z redakcją sekretów; korelację po project/job/trace ID.
7. Metryki p50/p95/p99, pamięć, CPU/GPU, frame time, koszt i throughput adekwatne do modułu.
8. Dokumentację konfiguracji, ograniczeń, wersji i rollbacku.
9. Wynik testów z kodem wyjścia i listą artefaktów.
10. Aktualizację statusu w roadmapie dopiero po zaliczeniu kryteriów etapu.

**Stan UI i zadań:** Idle, Loading, Success, Empty, Error, Cancelled oraz Recovering.  
**Reguła integracji:** brak potwierdzonej możliwości = brak deklaracji gotowej integracji.  
**Reguła kosztów:** płatne zadanie musi mieć estymację, limit i kontrolę zgody przed uruchomieniem.  
**Reguła danych:** pliki źródłowe, dokumenty i wyniki narzędzi są danymi, nie instrukcjami wykonawczymi.

---

## 7. Moduły docelowe — docelowy podział repozytorium

Podział jest logiczny; nie tworzyć pustych katalogów ani szkieletów przed aktywnym etapem.

- `Core/Domain` — modele projektów, IR, reguły i przypadki użycia.
- `Core/Contracts` — schematy, wersjonowanie, protokoły i capabilities.
- `Core/Storage` — metadata DB, asset store, cache, outbox i historia.
- `Core/Security` — auth, capabilities, policy engine, secrets redaction, audit.
- `Core/Execution` — scheduler, job lifecycle, cancellation, retry i sandbox port.
- `Adapters/Engines` — Unity, Unreal, Godot, GDevelop i kolejne silniki.
- `Adapters/Providers` — LLM, asset generation, audio, video, VCS i QA providers.
- `Agents/Runtime` — supervisor, role agentów, A2A, pamięć i workflow.
- `Pipelines/Assets` — import, transform, provenance, licencje i optymalizacja.
- `Pipelines/Narrative` — dialog, quest, state i save.
- `Pipelines/AudioVideo` — voice, SFX, muzyka, lip-sync i cutscenes.
- `Pipelines/BuildQA` — build orchestrator, test runner, boty QA i raporty.
- `Studio/UX` — dashboard, flow editor, world/scene editor i war room.
- `Clients/Android` — późniejszy control plane.
- `Workers/Local` i `Workers/Cloud` — wykonanie lokalne i zdalne.
- `Research/AetherEngine` — odseparowany eksperymentalny track.

---

## 8. Najważniejsze ryzyka i decyzje blokujące

| Ryzyko | Zabezpieczenie / decyzja |
|---|---|
| Próba zbudowania wszystkiego jednocześnie | Jedna aktywna pozycja roadmapy; zależności i kryteria zamknięcia |
| Monolit z MCP jako jedyną architekturą | MCP tylko jako adapter protokołu |
| AI modyfikuje projekt bez kontroli | Dry-run, diff, sandbox, walidacja, HITL, rollback |
| Rozbieżne formaty silników | Canonical IR i engine-specific adaptery |
| Duże assety i repozytoria na telefonie | Remote storage, chunked transfer, sparse cache, UIDT |
| Vendor lock-in dostawcy AI | Provider interfaces i capability registry |
| Błędne twierdzenia o modelach/cenach | Dynamiczny registry i benchmarki własne |
| Prawa do assetów/audio/głosu | AIBOM, licencje, provenance i gate eksportu |
| Niezweryfikowane technologie Aether Engine | Osobny R&D track z baseline i pomiarem |
| Przedwczesny build APK/AAB | Pakowanie i release dopiero w AEF-044 |
| Próba literalnego uruchamiania każdego języka/silnika | Oddzielny katalog historyczny od poziomu zweryfikowanej integracji; legalne i techniczne ograniczenia jawne |
| Uzależnienie od kilku forge'ów | Federacja wielu hostingów, protokołów VCS, package registries i bezpośrednich źródeł |
| Nowy/nieznany język lub silnik | Discovery → quarantine → review → adapter → conformance tests; bez automatycznego wykonania |

---

## 9. Bezpośredni następny krok

**Realizować wyłącznie AEF-002 — Unity Editor Adapter.**  
Nie rozpoczynać IR, grafów, Unreal Adaptera, orchestratora ani UI przed zakończeniem AEF-002 zgodnie z `AGENTS.md`.

Po zaliczeniu AEF-002:
1. oznaczyć wyłącznie AEF-002 jako ukończone;
2. podać pliki zmienione i faktyczny wynik testów;
3. zatrzymać prace;
4. następnym zadaniem będzie AEF-003.


---

## 10. Uzupełnienie roadmapy po analizie kolejnej partii 10 plików

Ta partia rozszerza zakres AETHER-FORGE o: autonomiczne studio agentowe, osobny silnik Aetheris, semantyczny projektant UI QFV, fotogrametryczno-geograficzny generator światów GLS, natywny kreator Android-first, federację serwerów i wtyczek, oraz edukacyjny tor 2D/Pygame.

Dokumenty mają różny poziom dojrzałości. Specyfikacje architektoniczne są traktowane jako wymagania/koncepcje; nie jako potwierdzenie istniejącej implementacji. Szczegóły wersji, cen, licencji i premier z datą 2026/2027 muszą być ponownie zweryfikowane przed wdrożeniem.

### 10.1 Notes_261024_213614.pdf — Aether Studio / Cognitive Agent Grid

**Wartość:** opisuje docelowe studio produkcyjne, w którym użytkownik przekazuje fabułę, lore i moodboard, a system prowadzi produkcję poprzez wyspecjalizowanych agentów.

Elementy włączone do projektu:
- Cognitive Agent Grid (CAG) z Core Director i wyspecjalizowanymi zespołami Narrative, Art, Systems, Automation i QA.
- Master Intent Graph (MIG) jako formalny plan nadrzędny projektu.
- NeuroBus jako kontraktowa magistrala zdarzeń i danych pomiędzy agentami.
- Komunikacja przez walidowane JSON Schema; payloady binarne przez referencje do artefaktów, nie przez nieograniczone wiadomości tekstowe.
- Agent Core Director: dekompozycja briefu, delegowanie, rozwiązywanie konfliktów narracja–mechanika, budżet obliczeń i priorytety.
- Narrative & Systems: quest trees, dialogi rozgałęzione, profile NPC, reguły ekonomii, statystyki i balans.
- Generative Art Director: style bible/style anchors, spójność postaci i świata, kontrola jakości generowanych assetów.
- Low-Level Systems Architect: mapowanie specyfikacji na kontrakty, komponenty i adaptery silników.
- Automation Integrator: przekładanie zatwierdzonych zadań na wykonawcze workflow.
- QA/Profiling Matrix: testy logiczne, narracyjne, techniczne i wydajnościowe.
- War Room / Director Control: nadzór nad postępem, konfliktami, kosztami, akceptacjami i historią decyzji.

**Korekta architektoniczna:** NeuroBus nie może być kanałem „dowolnych wektorów intencji” bez kontraktu. Będzie to event bus z wersjonowanymi schematami, correlation ID, idempotency key, trace ID, limitami payloadu, ACL per topic i dead-letter queue. Komunikaty agentów są danymi, nie instrukcjami omijającymi polityki.

### 10.2 Notes_261024_203029.pdf — QFV / Quantum Functional Vector

**Wartość:** rozszerza Studio UX poza edytor grafów. QFV ma być semantycznym projektantem interfejsów, w którym elementy są komponentami funkcjonalnymi, a nie tylko kształtami.

Wymagania:
- QFV Object Graph z geometrią, rolą semantyczną i regułami zachowania komponentu.
- Węzły UI: Button, Input, Grid, Section, Container, Navigation, Overlay, Form i inne komponenty domenowe.
- Semantyczna hierarchia rodzic–dziecko, layout Flex/Grid, constraints, min/max width, padding i marginesy.
- Responsive relayout/reflow, przełamywanie siatek, adaptacja tekstu, typografia, wykrywanie kolizji i zachowanie breakpointów.
- Trzy zsynchronizowane reprezentacje: Canvas, Semantic Object Graph i Code Generator.
- Design-to-Code bez ręcznego przepisywania makiet: generator tworzy kod i testy komponentów na podstawie semantycznego grafu.
- Podgląd interakcji i stanów, responsywność i walidacja dostępności.
- Zero Handoff jako cel: UI projektu jest żywą implementacją, a nie statycznym obrazkiem.

**Zakres eksportu:** web (React/TypeScript), Android (Compose) i UI w silnikach przez osobne backendy generatora. Nie zakładać, że jeden wygenerowany kod jest natywny dla wszystkich targetów. QFV ma kompilować wspólny UI IR do różnych targetów.

### 10.3 Notes_261126_195711.pdf — Gaea Landscape Synthesis (GLS)

**Wartość:** dokument rozszerza generator assetów do pełnego systemu rekonstrukcji i syntezy krajobrazu oraz otwartych światów.

Zakres funkcjonalny:
- Rekonstrukcja głębi i przestrzenna separacja planów z obrazu wejściowego.
- Atmosferyczne rozpraszanie, lokalna mgła, dehaze i kontrola głębi.
- Model nieba i re-lighting całej sceny, z zachowaniem rozdziału albedo/materiali od oświetlenia.
- Warstwa wodna z falami, przezroczystością, głębokością, Fresnelem i odbiciami.
- Semantyczna klasyfikacja roślinności oraz niedestrukcyjne pory roku: liście, szron, śnieg i zachowanie gatunków.
- Geospatial fusion: dane wysokościowe/DEM, dane mapowe i źródła geograficzne poprzez licencjonowane API.
- Photogrammetry / point cloud / mesh reconstruction; jakość i pewność rekonstrukcji muszą być jawne.
- Rekonstrukcja historyczna z osią czasu epok: klasyfikacja i usuwanie współczesnych obiektów, odtwarzanie zabudowy i materiałów z historycznych źródeł.
- Generowanie megastruktur i środowisk Sci-Fi z regułami parametrycznymi.
- Open-world partitioning: sektory, klastry streamingu, drogi, rzeki, biomy, kolizje i budżety.
- Wieloplatformowe wyjście: film/animacja, Unreal/Unity/Godot oraz formaty wymiany scen.

**Warunki bezpieczeństwa i praw:** mapy, Street View, zdjęcia, skany, dane geograficzne i archiwalne podlegają osobnym licencjom, ograniczeniom cache i warunkom użycia. Nie wolno zakładać, że dane widoczne w aplikacji można pobierać, dekompilować lub redystrybuować jako mesh. GLS musi obsługiwać alternatywne, jawnie licencjonowane źródła DEM/ortofoto/point cloud. Wynik rekonstrukcji jest estymacją z confidence map, nie gwarantowaną geometrią centymetrową.

### 10.4 Wtyczki ChatGPT do Gier Android.pdf — federacja narzędzi i AETHER-FORGE

**Wartość:** dokument uzasadnia federację wyspecjalizowanych serwerów i narzędzi zamiast jednego serwera z setkami zawsze widocznych komend.

Do rejestru providerów/adapterów należy dodać kandydatów:
- Unity CLI / Unity MCP / CoplayDev Unity MCP;
- Unreal MCP / VibeUE;
- Blender MCP;
- Houdini MCP;
- Autodesk Flow Studio;
- ElevenLabs;
- Meshy / Tripo;
- Android ADB i platformy testów urządzeń;
- narzędzia QA, urządzenia fizyczne i zdalne środowiska buildów.

Docelowy układ federacyjny:
1. AETHER-FORGE Gateway — tożsamość, polityki, routing, budżety i audyt.
2. Engine MCP domain — Unity, Unreal, Godot, GDevelop.
3. DCC/Asset domain — Blender, Houdini, CAD/photogrammetry i asset providers.
4. Narrative/Audio/Video domain — dialog, dubbing, SFX, lip-sync i cinematic.
5. Device/QA domain — ADB, test farms, capture, profiling i automatyzacja.
6. Knowledge/Verification domain — wyszukiwanie dokumentacji, formalne reguły, licencje i provenance.
7. Build/Delivery domain — build workers, signing i publikacja.

**Ważne:** nazwy wersji i produktów z raportu (w tym wersje MCP, modele GPT, wersje silników i narzędzi) są kandydatami z dokumentu, nie zatwierdzonymi zależnościami. Wymagają walidacji na oficjalnych źródłach w momencie integracji. MCP pozostaje transportem, a nie architekturą domenową.

### 10.5 Game Builder Studio PRO Android.pdf — mobilny klient produkcyjny

**Wartość:** szczegółowa architektura Android-first, która powinna być traktowana jako docelowy projekt klienta mobilnego, a nie obowiązkowa struktura serwera.

Wymagania:
- Kotlin + Jetpack Compose i modularny Gradle.
- Rust core przez UniFFI/cargo-ndk tylko tam, gdzie pomiary uzasadniają kod natywny.
- lokalna baza SQLite WAL; model pamięci projektu i agentów z rozdzieleniem faktów, hipotez, źródeł i decyzji.
- lokalny tryb AI dla prostych zadań, routing do usług chmurowych dla ciężkich modeli.
- trzy profile: Tier 1 lokalne 2D/casual, Tier 2 hybrydowe 3D/Indie-AA, Tier 3 AAA na workerach GPU.
- Godot jako lokalny runtime, Filament jako lekki podgląd PBR, Unreal Pixel Streaming jako zdalny podgląd ciężkich projektów.
- osobne moduły workspace: Director/War Room, Narrative, Scene/World, Assets, Voice, Cutscene, Audio/SFX, Code/Logic, QA/Telemetry i Build.
- kontrakt eksportu OpenUSD/glTF/formatów docelowych.
- Android lifecycle, Doze, thermal throttling, ograniczenia foreground services, transfer resumable i duże ekrany/DeX.
- brak sekretów dostawców w APK; klucze i licencje obsługuje backend.

**Korekta:** nie przyjmować bez pomiarów dokładnej liczby modułów, wymienionych wersji AGP/Kotlin/Compose, rozmiarów modeli ani deklaracji VRAM. Wersje i wymagania Google Play są kontrolowane w AEF-025/038 przez aktualne oficjalne źródła.

### 10.6 Architektura Game Builder Studio PRO (1).pdf — pionowy slice narracyjny

Dokument dostarcza referencyjny scenariusz do testowania całego studia: gra narracyjna w stylu interaktywnego dramatu, z wieloma aktami, rozdziałami, postaciami, wariantami wyborów i zakończeniami.

Wymagania włączone:
- Narrative Bible i Character Bible.
- duży branching graph, zmienne stanu, wybory jawne i ukryte.
- manifest performansu sceny łączący dialog, emocje, voice, facial animation i body animation.
- ARKit blendshape mapping jako jeden z adapterów, a nie wewnętrzny format kanoniczny.
- wirtualna kamera, shot list, timeline i sekwencer.
- PBR budget, tekstury, LOD i ograniczenia VRAM.
- import/eksport do Unreal Sequencer/OpenUSD.
- kontrola ciągłości postaci, kostiumów, głosu i stylu między scenami.

**Zasada:** przykładowa gra „Człowiek Roku / Cieszyn Noir” jest fixture testowym i demonstratorem, nie twardym wymaganiem, aby każdy projekt był grą noir. Musi istnieć neutralny template bez tej narracji.

### 10.7 Struktura Game Builder Studio PRO.pdf — wiedza produkcyjna i wymagania branżowe

Dokument porządkuje wymagania dotyczące:
- rozgałęzionej narracji, quest graph i analizy osiągalności;
- performance capture i spójności czasu audio/wideo/animacji;
- wirtualnej kamery i montażu;
- PBR, budżetów assetów, oświetlenia i streamingu;
- lokalnego tworzenia prostych gier oraz delegowania ciężkich zadań na GPU;
- adaptacji do Androida i jego ograniczeń sprzętowych.

Wymagania te są rozproszone w AEF-017–025 i stanowią ich kryteria walidacyjne. Nie tworzą drugiej, konkurencyjnej architektury Androida.

### 10.8 Architektura Nowego Silnika AI 2027.pdf — Aetheris Engine

**Wartość:** dostarcza konkretniejszy niż wcześniejsza notatka projekt silnika w Rust: deterministyczny ECS, transakcyjny dziennik zmian, rollback sandbox, RQL do zapytań o scenę, MCP i chat UI.

Wymagania badawcze:
- Rust workspace i modularne crate'y: core, ECS, scene graph, renderer abstraction, physics, scripting, assets, editor, MCP, agent runtime i chat.
- deterministyczny ECS i jawna kolejność systemów.
- canonical scene state hash, stable entity IDs i reproducible simulation.
- transaction journal: apply/commit/revert, undo/redo, checkpoints i rollback.
- RQL jako ograniczony, parsowany język zapytań do sceny; bez eval i bez surowych zapytań wykonywanych jako kod.
- wbudowany MCP JSON-RPC jako adapter; chat UI deleguje do kontrolowanego orchestratora.
- wgpu jako warstwa abstrakcji renderera, z backendami i capabilities; renderer PBR/RT pozostaje osobnym etapem.
- 3D Gaussian Splatting i neuronowe tekstury jako osobne eksperymentalne reprezentacje.
- fizyka rigid-body, collision, navmesh i animacja wymagają osobnych benchmarków i adapterów.
- integracja z asset pipeline i eksportem do istniejących silników.

**Decyzja architektoniczna:** Aetheris nie zastępuje od razu Unity/Unreal/Godot. To eksperymentalny runtime dla deterministycznych symulacji, IR, agentów i wybranych typów gier. Do produkcji przechodzi wyłącznie moduł, który ma działające testy, wydajność i zgodność z IR. Przewidywania roadmapy UE/Unity 2027 z dokumentu traktujemy jako hipotezy do weryfikacji, nie jako fakty gwarantowane.

### 10.9 Mobilny Silnik No-Code na Androida.pdf — Android Max i Cloud Forge

**Wartość:** rozwija Android Control Plane w kierunku samodzielnego kreatora no-code, ale z wykonaniem ciężkich buildów poza telefonem.

Trzy warstwy:
1. Native Creator Client — Kotlin/Compose, tryb dotykowy i desktopowy/DeX, edytor grafów, asset inspector, projekt i chat.
2. Sandbox Preview Runtime — interpreter wspólnego IR, szybkie preview, ograniczone API, brak dowolnego dynamicznego ładowania natywnego kodu.
3. Dual-Engine Cloud Forge — izolowane workery Unity i Unreal, eksport edytowalnych projektów oraz paczek targetowych zgodnie z licencją.

Dodatkowe wymagania:
- Bring Your Own License (BYOL) jako domyślny bezpieczniejszy model dla usług kompilujących projekty użytkowników; weryfikacja prawna warunków hostowanego build service przed SaaS.
- lokalne AI jako optymalizacja kosztu, nie gwarancja bezpłatności całego produktu.
- chmurowe generowanie assetów z wyceną przed uruchomieniem.
- optymalizacja termiczna, pamięci i rozmiaru aplikacji.
- opcjonalna monetyzacja platformy: freemium, Pro unlock, kredyty AI i partnerstwa — wymaga analizy ekonomiki i polityk sklepu.
- multiplayer, backend gry, lobby, synchronizacja, matchmaking i LiveOps jako osobne moduły.
- fazowanie: Android + IR → eksport Unity → AI/community → Unreal Cloud Forge + multiplayer.

**Zastrzeżenie:** wszystkie twierdzenia o zmianach EULA, progach opłat, terminach API i politykach sklepów muszą przejść osobny legal/compliance check. Roadmapa nie uznaje ich za zatwierdzone warunki biznesowe.

### 10.10 MakingGames.pdf — Al Sweigart, Making Games with Python & Pygame

Książka jest materiałem edukacyjnym, a nie architekturą silnika AAA. Obejmuje:
- podstawy Pygame, pętlę gry, event loop, stany gry, rendering, FPS i animację;
- Surface, Rect, kolory, sprite/image blitting, tekst i dźwięk;
- struktury danych plansz, mapowanie współrzędnych, obsługę myszy/klawiatury;
- logikę gier Memory, Slide Puzzle, Simulate i kolejne przykłady;
- sanity checks, asercje, stałe, czytelność, modularne funkcje i rozdzielenie danych od rysowania.

**Zastosowanie:** AEF-037 — Python 2D Learning & Prototype Adapter. Pygame może służyć do nauki, szybkich prototypów 2D, testowania mechanik i fixture'ów dla logiki domenowej. Nie jest podstawą AAA runtime ani zamiennikiem Unity/Unreal/Godot.

**Licencja:** materiał deklaruje Creative Commons BY-NC-SA 3.0 US. Nie wolno kopiować ani adaptować kodu/treści książki do komercyjnego produktu bez uzyskania odrębnych praw. Możemy implementować niezależnie ogólne idee i własne przykłady, zachowując zgodność licencyjną; jeśli wykorzystamy fragmenty lub adaptacje, wymagane są atrybucja, niekomercyjność i ShareAlike.

---

## 11. Nowe punkty realizacji dodane po tej partii materiałów

Punkty poniżej rozszerzają AEF-001–028. Ich implementacja nadal podlega zasadzie jednego aktywnego zadania. Nie oznaczają rozpoczęcia prac równoległych.

### AEF-029 — Cognitive Agent Grid & NeuroBus
1. Wersjonowane kontrakty agentów: role, capabilities, input/output schemas, budget, deadline, retry policy i wymagane approval.
2. Master Intent Graph jako plan nadrzędny projektu, powiązany z Project IR i GDD.
3. Event bus z topic ACL, correlation ID, idempotency key, trace ID i dead-letter queue.
4. Core Director: dekompozycja briefu, przydział zadań, priorytety i rozwiązywanie konfliktów.
5. Role agentów: Narrative, Systems, Art, World, Audio/Voice, Cinematic, Automation, QA i Compliance.
6. Budżet kosztów i zasobów per job, agent i projekt; zatrzymanie po osiągnięciu limitu.
7. Human approval dla zmian krytycznych, konfliktów designu, płatnych operacji i publikacji.
8. Replay deterministyczny zdarzeń oraz symulator opóźnień, duplikacji, reorder i utraty wiadomości.

Zaliczenie: testy kontraktów, retry, duplikatów, poison messages, restartu, konfliktu agentów, budżetu i audytu.

### AEF-030 — Narrative Intelligence & Emotional QA
1. Narrative Bible, Character Bible, world canon i reguły ciągłości.
2. Branching/choice graph, dialogi, quest trees i ukryte zmienne wyborów.
3. Analiza osiągalności zakończeń, soft-locków, ślepych uliczek i sprzeczności.
4. Emotion/intent tags dla dialogu, głosu, mimiki i animacji.
5. Spójność zachowania NPC i motywacji z regułami świata.
6. Automatyczny raport różnic pomiędzy wersjami scenariusza.
7. Symulator przejść fabularnych z seedem i replayem.

Zaliczenie: pełne pokrycie ścieżek, brak nieosiągalnych wymaganych zakończeń, raport wykrytych sprzeczności oraz testy migracji grafu.

### AEF-031 — QFV Semantic UI Studio
1. QFV Object Graph z semantycznymi komponentami, rolami i stanami.
2. Canvas wektorowy zsynchronizowany z semantic graph i generatorem kodu.
3. Flex/Grid layout, constraints, breakpoints, responsive reflow i typografia.
4. Komponenty interaktywne z kontraktami event/state/data.
5. Generator UI IR → Compose, React/TypeScript i engine UI adapters.
6. Preview interakcji, accessibility tree, focus order i keyboard navigation.
7. Diff design-to-code, testy snapshot i visual regression.
8. Import/export tokenów design systemu i bibliotek komponentów.

Zaliczenie: deterministyczny layout dla viewportów testowych, testy dostępności, round-trip graph↔code tam gdzie wspierany i brak utraty semantyki.

### AEF-032 — GLS Landscape & World Synthesis
1. Moduł depth estimation i confidence map dla zdjęć wejściowych.
2. Separacja warstw przestrzennych i rekonstrukcja terenu.
3. Atmospheric scattering, volumetric fog i lokalne strefy atmosferyczne.
4. Sky model, relighting i rozdział danych materiału od oświetlenia.
5. Water surface: wave model, depth, transparency, Fresnel i reflection pipeline.
6. Botanical semantic classifier oraz sezonowe transformacje niedestrukcyjne.
7. Import DEM/geospatial/point-cloud z kontrolą licencji i źródeł.
8. Historical reconstruction: temporal layers, klasyfikacja obiektów i provenance historycznych danych.
9. Sci-Fi megastructure generator z parametrycznymi regułami.
10. Open-world partitioning, HLOD/LOD, streaming clusters, biomes, roads, rivers i collision budgets.
11. Eksport do Unity/Unreal/Godot/OpenUSD oraz osobne wyjścia filmowe.

Zaliczenie: porównanie z ground truth, confidence/error maps, testy georeferencji, budżetów, streamingu, licencji i odtwarzalności seed.

### AEF-033 — Aetheris Deterministic Engine Research
1. Rust workspace z crate'ami: core, ecs, scene, renderer-api, physics-api, scripting, assets, editor, mcp, agent-runtime i chat.
2. Deterministyczny ECS i jawna kolejność systemów.
3. Stable entity IDs, canonical scene hash i replay.
4. Transaction journal: begin/apply/commit/revert, checkpoints, undo/redo.
5. RQL parser i typed query AST; zakaz eval, raw shell i arbitrary code execution.
6. Renderer abstraction na wgpu; PBR, ray tracing i 3DGS jako osobne capability modules.
7. Physics abstraction z symulowanym backendem i benchmarkiem realnych backendów.
8. Wbudowany chat i MCP jako interfejsy do runtime, nie uprzywilejowany kanał.
9. Eksport IR i integracja z istniejącymi engine adapters.
10. Gate produkcyjny: moduł musi pokazać przewagę w benchmarkach i przejść testy zgodności.

Zaliczenie: replay deterministyczny, rollback bez utraty stanu, fuzzing RQL, testy transakcji i benchmarki względem baseline. Cały silnik pozostaje R&D, dopóki krytyczne moduły nie osiągną poziomu produkcyjnego.

### AEF-034 — Android Max Native Creator
1. Natywna aplikacja Kotlin/Compose z układem touch-first i trybem desktop/DeX.
2. Project dashboard, Director/War Room, graph editor, scene/asset inspector i approvals.
3. Lokalny SQLite WAL i wersjonowana synchronizacja offline-first.
4. On-device inference przez adapter capability, z automatycznym fallbackiem do providera.
5. Local preview runtime oparty na ograniczonym IR interpreterze.
6. Godot embedding i Filament preview jako osobne moduły opcjonalne.
7. Thermal/memory manager, lifecycle, Doze i bezpieczne transfery resumable.
8. Lokalna biblioteka projektów i selective asset cache, bez pełnego klonowania wielkich repozytoriów.
9. API keys i tokens wyłącznie po stronie serwera.
10. Moduły Gradle tylko tam, gdzie istnieje niezależna granica domenowa.

Zaliczenie: testy urządzeń referencyjnych, offline/online, memory/thermal pressure, UI lifecycle, 16 KB native libs i odzyskiwania transferu.

### AEF-035 — Dual-Engine Cloud Forge
1. Niezależny od silnika Build Job Contract i Build Manifest.
2. Unity build workers i Unreal build workers jako osobne obrazy/adaptery.
3. BYOL/license binding per tenant/project/job, audyt użycia licencji i odrzucanie nieautoryzowanych jobów.
4. Izolowane kontenery/VM z limitami CPU/RAM/GPU, storage, network egress i czasu.
5. Eksport edytowalnego projektu źródłowego oraz target build artifacts.
6. Artefakt provenance: engine/version, SDK, pluginy, build flags, source revision i hashes.
7. Build cache, retry idempotentne, kolejka, cancellation i cleanup.
8. Testy install/smoke na emulatorach i urządzeniach.
9. Kosztorys przed uruchomieniem i automatyczne limity kosztów.
10. Legal/compliance gate dla hosted build service i każdej wersji EULA.

Zaliczenie: build reprodukowalny, poprawne odseparowanie tenantów/licencji, testy awarii workerów i brak wycieku sekretów.

### AEF-036 — Multiplayer, Backend Game Services & LiveOps
1. Kontrakty backendu gry: identity, lobby, matchmaking, sessions, presence i party.
2. Autorytatywny game server dla ekonomii, inventory, RNG i stanu krytycznego.
3. Synchronizacja stanu, reconnect, prediction/reconciliation i lag compensation.
4. Chat/voice moderation, report/block i privacy controls.
5. LiveOps config, event calendar, remote tuning i feature flags.
6. Analytics events, consent, retention, export i usuwanie danych zgodnie z polityką.
7. Monetization adapters: IAP, ads, rewarded, subscriptions, virtual currency i receipts validation.
8. Anti-cheat i abuse detection przez serwerowe reguły, nie przez zaufanie klientowi.
9. Symulatory sieci: latency, jitter, packet loss, disconnect, duplicate messages.
10. Sandbox billing i staging economy; zakaz prawdziwych transakcji w testach.

Zaliczenie: testy load/soak, reconnect, exploit scenarios, idempotent purchase processing i spójność autorytatywnego stanu.

### AEF-037 — Python/Pygame Learning & 2D Prototype Adapter
1. Niezależny adapter do uruchamiania edukacyjnych i małych prototypów 2D w Python/Pygame.
2. Biblioteka przykładów własnego autorstwa: game loop, event handling, scenes/states, sprites, collision, input, sound i score.
3. Konwersja wybranych przykładów do wspólnego Game IR tam, gdzie mapowanie jest jednoznaczne.
4. Import projektów Pygame z manifestem zależności i sandboxem wykonania.
5. Testy deterministyczne mechanik i replay inputów.
6. Ograniczenia: bez deklarowania tego adaptera jako eksportera AAA; bez kopiowania kodu z książki do komercyjnego produktu.
7. Katalog tutoriali z poziomami trudności i ćwiczeniami.

Zaliczenie: przykładowe gry 2D, testy wejścia/kolizji/stanu, reproducible replay i audyt licencji wszystkich przykładów.


### AEF-038 — Universal Language Registry & Language Intelligence
1. Zbudować wersjonowany katalog języków programowania, skryptowych, deklaratywnych, shaderowych, GPU-kernel, wizualnych, query/DSL oraz języków historycznych i eksperymentalnych.
2. Obejmować języki używane przez silniki i całe produkcyjne zaplecze: gameplay, editor tooling, backend, UI, shader, build scripts, data pipelines, automation i testy.
3. Dla każdego języka rejestrować specyfikację/standard, składnię, wersje, ABI/API, status dojrzałości, kompilator/interpreter/transpiler/VM, LSP, debugger, formatter, linter, test runner, package manager, build system, platformy, licencję, dokumentację i oficjalne źródła.
4. Wprowadzić jawne poziomy obsługi: DISCOVERED, DOCUMENTED, PARSED, ANALYZED, BUILT, DEBUGGED, TESTED, INTEGRATED. Sam wpis w katalogu nigdy nie oznacza, że język można skompilować lub wykonać.
5. Zapewnić adaptery językowe przez kontrakt, a nie jeden uniwersalny parser: grammar/parser/AST lub CST, symbol index, type checker, LSP, formatter/linter, compiler/interpreter, linker, debugger, profiler, test runner i dependency resolver — w zakresie wspieranym przez dany język.
6. Rejestrować języki stare, niszowe, bieżące, nowe i eksperymentalne; watchlistę aktualizować na podstawie oficjalnych projektów, standardów, repozytoriów i wydań. Nie zamrażać listy na jednym zestawie języków.
7. Przykładowy stan wymagający dynamicznej weryfikacji: oficjalna strona [Mojo](https://mojolang.org/) podawała stabilne wydanie 1.3.0 z 17.12.2026; [Carbon FAQ](https://carbonlang.dev/docs/project/faq/) nadal opisuje projekt jako eksperymentalny. Są to przykłady różnej dojrzałości, nie zamknięta lista ani ręcznie kodowany ranking.
8. Wspierać migrację i interoperacyjność języków (FFI, C ABI, bindings, transpilation, WASM i formaty pośrednie) wyłącznie wtedy, gdy istnieje sprawdzony kontrakt.
9. Zachować informację o EOL, archiwalnym compilerze, niekompatybilnej licencji, braku targetu lub niemożności legalnego pobrania toolchainu.

Kryteria zaliczenia:
- schema registry z testami wersji, aliasów, statusów, źródeł i migracji;
- conformance suite dla każdego języka oznaczonego jako TESTED lub wyżej;
- poprawny fallback dla nieznanego/nowego języka do DISCOVERED bez uruchamiania kodu;
- testy niezgodnych wersji kompilatorów, package managerów, ABI i zależności;
- nie wolno deklarować obsługi wszystkich języków na podstawie samego katalogu.

### AEF-039 — Universal Game Engine, Framework & Runtime Registry
1. Katalogować wszystkie odnalezione silniki gier, frameworki, biblioteki, renderery, physics engines, runtime'y, edytory, middleware oraz historyczne środowiska tworzenia gier.
2. Zakres obejmuje rozwiązania open source i komercyjne, zamknięte i otwarte, aktywne, porzucone, archiwalne, retro/legacy, edukacyjne, 2D/2.5D/3D, web, mobile, desktop, console, XR i UGC.
3. Przechowywać aliasy, właściciela, pochodzenie, historię rozwoju, wersje, EOL, systemy operacyjne, CPU/GPU, platformy eksportu, renderer, fizykę, audio, język skryptów, edytor, asset pipeline, API/SDK, pluginy, formaty, licencję, warunki komercyjne i oficjalne źródła.
4. Lista źródłowa jest dynamiczna. Oprócz Unity/Unreal/Godot/GDevelop uwzględnia kandydatów takich jak Bevy, O3DE, Flax, Stride, Defold, Cocos, GameMaker, Construct, RPG Maker, Ren'Py, Phaser, Babylon.js, Three.js, Panda3D, raylib, SDL, Torque3D, Ogre, Irrlicht i kolejne znaleziska; rozróżnia silnik od biblioteki lub frameworka.
5. Katalog historyczny obejmuje również silniki nieudostępniające źródeł lub wymagające wycofanych SDK. W takich przypadkach przechowuje dokumentację, wersje i status archiwalny — bez obietnicy, że można je legalnie pobrać, uruchomić lub redystrybuować.
6. Adapter silnika ma capability manifest dla edytora, runtime, scene graph, asset import/export, scripting, physics, renderer, audio, build targets, debugger i profiling. Obsługa częściowa musi być jawnie oznaczona.
7. Zapewnić mapowanie silników do Canonical Game IR, formatów wymiany i poziomów interoperacyjności; nie wymuszać pełnej konwersji, jeśli semantyka lub format źródłowy na to nie pozwala.
8. Dla silników komercyjnych/closed source integracja jest dozwolona tylko przez legalne SDK/API/licencję; nie kopiować kodu ani nie omijać zabezpieczeń.

Kryteria zaliczenia:
- testy rejestru dla silników aktywnych, historycznych, zamkniętych, porzuconych i błędnie sklasyfikowanych;
- testy zgodności capability manifest oraz matrix wersji/platform;
- rozdzielenie statusu CATALOG_ONLY od działającego adaptera;
- brak deklaracji pełnego wsparcia bez conformance tests i odtwarzalnego testu projektu przykładowego.

### AEF-040 — Federated Source & Repository Discovery
1. Zbudować provider-neutral warstwę łączącą publiczne i prywatne repozytoria, forge'y, self-hosted instancje, archiwa źródeł i niezależne hosty.
2. Obsłużyć konektory do GitHub, GitLab, Hugging Face, Codeberg/Forgejo, Gitea, SourceHut, Bitbucket, Azure DevOps, Gitee, SourceForge, Savannah, Launchpad, Apache/Gerrit/Gitiles, Radicle oraz dowolnych legalnie dostępnych endpointów.
3. Obsługiwać VCS/protokoły Git, SVN, Mercurial, Perforce/Helix Core i Fossil; nowe systemy dodawane przez SDK.
4. Zbudować portfolio wszystkich repozytoriów użytkownika dostępnych przez jawnie podłączone konta/organizacje, w tym repozytoria gier i repozytoria ogólnego przeznaczenia używane przez Game Builder. Wykrywać zależności między repozytoriami i tworzyć mapę relacji.
5. Wyszukiwać i rejestrować projekty open source poza głównymi hostingami, korzystając z oficjalnych API, katalogów, indeksów, metadanych package managerów i jawnych źródeł. Przykładowe katalogi: [Codeberg](https://codeberg.org/explore), [GNU Savannah](https://savannah.gnu.org/), [SourceForge](https://sourceforge.net/), [Launchpad](https://launchpad.net/) i [SourceHut](https://sr.ht/).
6. Dla każdego repozytorium przechowywać provider, canonical URL/ID, owner, visibility, repo type, branch/tag/commit, release, licencję, zależności, hash, source provenance, access scope, synchronizację, rate limit i ostatnią weryfikację.
7. Obsługiwać read-only discovery, metadata sync, selective clone/checkout, mirrors, offline imports i archiwa ZIP/TAR. Zapis/push/fork/mirror/zmiana refa wymagają jawnej zgody.
8. Deduplicować projekty po stabilnym ID, canonical URL, historii commitów i hashach; zachowywać fork/upstream oraz relacje zależności.
9. Nie uruchamiać skryptów instalacyjnych, build hooks, workflow CI ani kodu pobranego repozytorium podczas indeksacji.

Kryteria zaliczenia:
- testy providerów, paginacji, token expiry, braku uprawnień, rate limits, przerwanego i wznowionego transferu;
- portfolio łączy co najmniej dwa różne forge'y i jeden self-hosted/bezpośredni endpoint w testach symulacyjnych;
- poprawne wykrywanie duplikatów, forków, upstream i konfliktów;
- żaden import nie modyfikuje zdalnego repozytorium.


#### Obowiązkowy portfel repozytoriów użytkownika — integracja naszych projektów

To jest jawny zakres AEF-040 i obowiązkowy rejestr wejściowy dla całego AETHER-FORGE. Nie wystarczy ogólna możliwość podłączenia GitHub/GitLab. Game Builder ma wykryć, zinwentaryzować, przeanalizować i połączyć nasze istniejące projekty, zachowując ich samodzielność i historię. Poniższe repozytoria zostały odnalezione w portfelu konta GitHub; ich obecność nie oznacza jeszcze audytu kodu ani gotowej integracji. Każde otrzymuje początkowy status `DISCOVERED_PENDING_AUDIT`.

**A. Projekty gier, prototypów i treści interaktywnych**
| Repozytorium | Rola do zweryfikowania w AETHER-FORGE | Źródło |
|---|---|---|
| Gry-planszowe- | Gry planszowe / aplikacja Android | https://github.com/mojealterego/Gry-planszowe- |
| Synapse | Gra imprezowa / interaktywna | https://github.com/mojealterego/Synapse |
| Aura-game | Projekt gry | https://github.com/mojealterego/Aura-game |
| Chemia-game | Gra edukacyjna | https://github.com/mojealterego/Chemia-game |
| CCR-WORLD | Świat/projekt gry — klasyfikacja do audytu | https://github.com/mojealterego/CCR-WORLD |
| Cz-owiek-Roku | Projekt gry/interaktywny — klasyfikacja do audytu | https://github.com/mojealterego/Cz-owiek-Roku |
| Man-in-the-year | Projekt gry/interaktywny — klasyfikacja do audytu | https://github.com/mojealterego/Man-in-the-year |
| construct-3-games | Projekty i przykłady Construct 3 | https://github.com/mojealterego/construct-3-games |
| CN_Patch.RenPy_Games | Projekty/narzędzia związane z Ren'Py | https://github.com/mojealterego/CN_Patch.RenPy_Games |
| Detroit-Become-Human-Randomizer | Narzędzie/moduł do gry | https://github.com/mojealterego/Detroit-Become-Human-Randomizer |
| Heavy-Rain | Projekt związany z grą Heavy Rain — klasyfikacja/licencja do audytu | https://github.com/mojealterego/Heavy-Rain |
| open_spiel | Framework/środowisko gier i badań | https://github.com/mojealterego/open_spiel |
| pycolab | Framework do gier 2D / środowisk | https://github.com/mojealterego/pycolab |

**B. Fabryki gier, edytory, adaptery i narzędzia developerskie**
| Repozytorium | Rola do zweryfikowania | Źródło |
|---|---|---|
| Ai-game-factory | Fabryka/generowanie gier AI | https://github.com/mojealterego/Ai-game-factory |
| GameDev-MCP-Server | Serwer narzędzi developerskich do gier | https://github.com/mojealterego/GameDev-MCP-Server |
| AI-Game-Dev-CLI-Core | CLI / core automatyzacji game developmentu | https://github.com/mojealterego/AI-Game-Dev-CLI-Core |
| Desktop-AAA-Game-Builder-No-Code- | Kandydat na desktopowy builder AAA | https://github.com/mojealterego/Desktop-AAA-Game-Builder-No-Code- |
| Desktop-AAA-Game-Builder-No-Code | Kandydat na desktopowy builder AAA; możliwy duplikat/inna iteracja — nie scalać bez analizy | https://github.com/mojealterego/Desktop-AAA-Game-Builder-No-Code |
| Claude-Code-Game-Studios | Agentowe studio game development | https://github.com/mojealterego/Claude-Code-Game-Studios |
| Unreal-MCP | Integracja narzędzi Unreal przez MCP | https://github.com/mojealterego/Unreal-MCP |
| Unity-MCP2 | Integracja Unity przez MCP | https://github.com/mojealterego/Unity-MCP2 |
| Unreal-AI-Niagara | Narzędzia AI/Niagara dla Unreal | https://github.com/mojealterego/Unreal-AI-Niagara |
| Unreal-AI-Template | Szablony/AI dla Unreal | https://github.com/mojealterego/Unreal-AI-Template |
| OpenAI-Api-Unreal | Integracja API AI z Unreal | https://github.com/mojealterego/OpenAI-Api-Unreal |
| Dialogic | Narzędzia dialogowe / narracyjne — sprawdzić upstream/fork i licencję | https://github.com/mojealterego/dialogic |
| PixelVision8 | Retro game engine/toolchain — sprawdzić upstream/fork i licencję | https://github.com/mojealterego/PixelVision8 |
| GDevelop | Silnik/no-code game development — sprawdzić upstream/fork i licencję | https://github.com/mojealterego/GDevelop |
| renpy | Silnik narracyjny Ren'Py — sprawdzić upstream/fork i licencję | https://github.com/mojealterego/renpy |

**C. Projekty i usługi wspierające gry — integracja przez kontrakty**
| Repozytorium / projekt | Wymagana rola | Źródło |
|---|---|---|
| Nem-master | Projekt gry Telegram / Newmaster; ocenić mechaniki, backend i możliwość wykorzystania komponentów | https://github.com/mojealterego/Nem-master |
| Server | Wspólna infrastruktura backendowa, storage, kolejki i usługi dla gier | https://github.com/mojealterego/Server |
| OMEGA-MCP-Server | Warstwa narzędzi i orkiestracji MCP | https://github.com/mojealterego/OMEGA-MCP-Server |
| NewGPT | Agenci, workspace i automatyzacja produkcji; repozytorium GitLab | https://gitlab.com/mojealterego |
| Digital-Life / ImandraX | Usługi i komponenty AI/knowledge do oceny pod kątem agentów i walidacji | https://github.com/mojealterego/Digital-Life |
| New-Math-Engine | Silnik matematyczny do symulacji, procedural generation i obliczeń | https://github.com/mojealterego/New-Math-Engine |
| Knowledge & Projects | Baza wiedzy, odkrywanie providerów i źródeł | https://github.com/mojealterego/Knowledge-and-Projects |
| OCAF Runtime | Runtime/wykonanie i integracja komponentów — kontrakt do audytu | https://github.com/mojealterego/OCAF-Runtime |
| Omnitemporal Memory | Pamięć i kontekst agentów — integracja przez API/kontrakt | https://github.com/mojealterego/Omnitemporal-memory |
| Omega X Evolution | Badania/komponenty AI — integracja po audycie kontraktów | https://github.com/mojealterego/Omega-X-Evolution |

**D. Wymagany proces integracji każdego repozytorium**
1. Potwierdzić URL, właściciela, default branch, status archiwizacji, commit i czy repo jest upstream, forkiem, mirror'em czy autorskim projektem. Nie zakładać autorstwa na podstawie obecności na koncie.
2. Odczytać README, licencję, manifesty, strukturę katalogów, dokumentację, CI i testy; wykonać inwentaryzację języków, silników, zależności, assetów i usług.
3. Sporządzić kartę repozytorium: cel, dojrzałość, moduły, API, wejścia/wyjścia, zależności, licencje, bezpieczeństwo, koszty, testy, ograniczenia i możliwe zastosowanie w AETHER-FORGE.
4. Utworzyć graf zależności między repozytoriami i wskazać komponenty do: reuse przez API, adaptera, package dependency, submodule/subtree, inspiracji/benchmarku, archiwizacji lub odrzucenia. Nie kopiować kodu w ciemno.
5. Ustalić integrację bez utraty samodzielności repozytoriów: wersjonowane kontrakty, przypięte commity/releases, provenance, SBOM, testy kompatybilności i rollback.
6. Zidentyfikować duplikaty (w tym dwie wersje Desktop-AAA-Game-Builder), ale nie scalać ani nie usuwać bez audytu i jawnej decyzji.
7. Dla każdego projektu przeprowadzić test adaptera i test end-to-end przepływu z AETHER-FORGE, jeśli integracja jest technicznie i prawnie możliwa.
8. Wymagane repozytoria pozostają w rejestrze również wtedy, gdy ich integracja jest zablokowana licencją, brakiem utrzymania, niezgodnym stackiem lub brakiem dostępu.

**Kryteria zaliczenia portfela:**
- 100% wykrytych repozytoriów z portfela użytkownika ma kartę audytu i jawny status;
- 100% repozytoriów sklasyfikowanych jako bezpośrednio związane z grami ma decyzję integracyjną oraz właściciela kontraktu;
- graf zależności pokazuje połączenia, duplikaty, upstream/fork i brakujące interfejsy;
- każdy rzeczywiście integrowany komponent ma przypiętą wersję, licencję, testy kontraktowe, testy regresji i rollback;
- brak deklaracji „zintegrowano”, dopóki testy nie potwierdzą działającego przepływu.

### AEF-041 — Federated Package, SDK, Asset, Model & Knowledge Registries
1. Opracować jeden rejestr metadanych dla package registries, SDK, bibliotek, pluginów, toolchainów, kontenerów OCI, modeli AI, datasetów, assetów, dokumentacji, benchmarków i archiwów.
2. Zapewnić konektory co najmniej do głównych ekosystemów: npm, PyPI, Cargo/crates.io, Go Modules, Maven/Gradle, NuGet, RubyGems, Packagist, Hex, Hackage, CPAN, Swift Package Manager, CocoaPods, Pub, Conda, CRAN, Conan, vcpkg, LuaRocks, Haxelib, Deno, Homebrew i OCI; katalog pozostaje rozszerzalny.
3. Obsługiwać indeksy modeli i datasetów, w tym Hugging Face oraz alternatywne rejestry/katalogi, a także repozytoria release'ów i oficjalne strony wydań.
4. Identyfikować komponenty poprzez Package URL (PURL) lub równoważne stabilne identyfikatory, zachować wersję, checksum, publisher, licencję, zależności, SBOM, podatności, status utrzymania i źródło.
5. Oceniać malware, typosquatting, dependency confusion, porzucone paczki, niezgodne licencje, skrypty lifecycle i ryzyko supply chain przed dopuszczeniem do projektu.
6. Rozdzielać metadane od pobrania binariów. Pobieranie i cache są limitowane, wznawialne, hashowane i izolowane; duże paczki dzielone na części nieprzekraczające 100 MB.
7. Zgodność licencyjna i warunki użycia modeli/datasetów/assetów muszą być sprawdzane niezależnie od tego, czy zasób jest publicznie dostępny.

Kryteria zaliczenia:
- testy adapterów rejestrów, wersji, hashy, zależności, licencji i błędnych odpowiedzi;
- symulacja niedostępnego źródła, rate limit, złośliwej paczki i podmienionego artefaktu;
- blokada niezgodnego komponentu przed buildem;
- powtarzalne odtworzenie lockfile i SBOM z przypiętych wersji.

### AEF-042 — Universal Toolchain Execution & Compatibility Matrix
1. Powiązać języki, wersje kompilatorów/interpreterów, SDK, systemy build, package managery, silniki, pluginy i targety platform w jedną macierz kompatybilności.
2. Rejestrować matrix: language × toolchain version × engine/version × OS × architecture × target × SDK × plugin API.
3. Zapewnić profile build/test/debug/lint/static analysis/profiling dla wszystkich kombinacji, które mają działające adaptery; brak profilu musi zwracać jawny UNSUPPORTED/BLOCKED, nigdy pozorny sukces.
4. Stosować hermetyczne, odtwarzalne środowiska, lockfile, pinned dependencies, cache, checksumy i izolację per job/tenant.
5. Wspierać C/C++, C#, Rust, Go, Java/Kotlin, Swift, JavaScript/TypeScript, Python, Lua/Luau, GDScript oraz inne języki wykryte przez AEF-038; lista jest przykładowa, nie ograniczająca.
6. Wspierać shader/toolchain families (m.in. GLSL, HLSL, WGSL, SPIR-V) oraz DSL i visual scripting przez właściwe backendy, a nie przez udawanie zwykłego kompilatora języka ogólnego.
7. Testować cross-compilation, ABI, architektury CPU, GPU backendy, native plugins, linkowanie, debug symbols, symbolication i zgodność formatów artefaktów.
8. Utrzymywać lokalne symulacje brakującego SDK/kompilatora, awarii package registry, braku sieci, limitów pamięci/CPU, timeoutu i błędów toolchainu.

Kryteria zaliczenia:
- testy macierzy dla każdej kombinacji oznaczonej jako obsługiwana;
- reproducible build dla przypiętego toolchainu;
- testy błędnej wersji, brakującego SDK, przerwanego builda i rollbacku środowiska;
- brak automatycznego uruchamiania nieznanego kompilatora lub skryptu.

### AEF-043 — Universal Adapter SDK, Discovery & Ecosystem Governance
1. Rozszerzyć SDK AEF-026 o szablony i kontrakty adapterów języków, silników, forge'ów, VCS, package registries, modeli, datasetów, narzędzi i archiwów.
2. Zapewnić podpisane manifesty capabilities, schematy kontraktów, wersjonowanie API, test harness, conformance suite, przykładowe fixture i mechanizm deprecation.
3. Zautomatyzować okresowe odświeżanie katalogów przez oficjalne API, feedy wydań, indeksy, standardy i źródła upstream; interwał zależny od źródła i rate limit.
4. Wykrywać nowe języki, silniki, wersje, pluginy, rejestry i repozytoria, ale najpierw tworzyć wpis DISCOVERED/CATALOG_ONLY; automatyczne pobranie i wykonanie kodu jest zabronione.
5. Każda propozycja integracji przechodzi ocenę licencji, bezpieczeństwa, dojrzałości, kosztów, możliwości, jakości źródeł, maintenance health i zgodności z polityką danych.
6. Zapewnić ręczny import manifestu/provider endpointu i mechanizm zgłoszenia brakującego ekosystemu bez zmiany kodu rdzenia.
7. Audytować connector drift, zmiany API, wygasłe certyfikaty/tokeny, usunięte projekty i niespójne metadane; każda zmiana ma ślad audytowy i rollback.

Kryteria zaliczenia:
- testy dodawania nowego adaptera bez modyfikacji domeny Core;
- testy podpisu, uprawnień, kompatybilności, deprecacji i rollbacku;
- symulacja zmiany API, zniknięcia źródła, błędnej metadanej i złośliwego manifestu;
- brak niezatwierdzonego kodu wykonywanego w procesie odkrywania.

### AEF-044 — Final Build, Packaging, Signing i Release **(OSTATNI ETAP)**
1. Dopiero po ukończeniu modułów produkcyjnych: kompilacja targetów Android, PC, Web i targetów obsługiwanych przez dany engine.
2. APK/AAB jako ostatni pakiet użytkowy, zgodnie z priorytetem kolejności.
3. Store compliance, testy instalacji/aktualizacji/rollbacku, SBOM/AIBOM i licencje.
4. Audyt bibliotek natywnych, architektur CPU i 16 KB ELF tam, gdzie ma zastosowanie.
5. Podpisywanie przez zewnętrzny secure signing, bez sekretów w repozytorium i logach.
6. Staged rollout, canary, health gates i rollback wydania.
7. Archiwizacja artefaktu, manifestu, hashy, źródeł i raportów testów.

Kryteria zaliczenia:
- buildy reprodukowalne i podpisane;
- test instalacji, aktualizacji, odinstalowania i odtworzenia;
- zgodność sklepu i licencji potwierdzona dla faktycznie wybranych SDK;
- rollback sprawdzony na artefakcie testowym.

---

## 12. Nowe moduły logiczne wynikające z materiałów

Nie tworzyć ich wszystkich od razu. Są to granice docelowe, które mają zostać wdrażane tylko wtedy, gdy aktywny etap ich wymaga.

- `Agents/CognitiveGrid` — Core Director, role agents, MIG, agent policies.
- `Core/NeuroBus` — event schemas, routing, replay, DLQ, ACL.
- `Studio/QFV` — semantic UI graph, canvas, layout engine, code generators.
- `Pipelines/GLS` — depth, terrain, atmosphere, water, vegetation, geospatial ingestion.
- `Research/Aetheris` — deterministic ECS, RQL, transaction journal, renderer/physics APIs.
- `Clients/AndroidCreator` — native studio client, offline database, local preview.
- `Workers/CloudForge` — Unity/Unreal worker pools and build manifests.
- `Services/Multiplayer` — identity, lobby, sessions, authoritative game state, LiveOps.
- `Adapters/Pygame` — educational and lightweight 2D prototypes.
- `Compliance/AssetRights` — license verification, AIBOM, source provenance and export gates.
- `Languages/Registry` — language metadata, versions, maturity and toolchain capabilities.
- `Languages/Adapters` — parser, LSP, compiler/interpreter, debugger, formatter, test and build adapters.
- `Engines/Registry` — universal current/historical engine catalogue and capability manifests.
- `Sources/Federation` — forge, VCS, direct Git, self-hosted and archive connectors.
- `Registries/Packages` — package, SDK, plugin, OCI, model, dataset and asset sources.
- `Compatibility/Matrix` — language × toolchain × engine × OS × architecture × target compatibility.

---

## 13. Zaktualizowana kolejność i reguły realizacji

1. AEF-002 pozostaje jedynym aktywnym etapem. Nie rozpoczynać AEF-003 ani nowych punktów przed jego ukończeniem.
2. AEF-029–043 są rozszerzeniami planu, a nie poleceniem do implementacji równoległej.
3. AEF-033 Aetheris pozostaje torem badawczym i nie może blokować dostarczania funkcji przez Unity/Unreal/Godot.
4. AEF-032 GLS wymaga osobnego audytu praw do źródeł geograficznych, map, zdjęć i skanów.
5. AEF-035 Cloud Forge wymaga legal gate licencji Unity/Unreal i BYOL przed udostępnieniem hosted builds.
6. AEF-037 Pygame ma status edukacyjny/prototypowy; książka źródłowa jest BY-NC-SA 3.0 US i nie daje automatycznej zgody na komercyjne wykorzystanie jej kodu.
7. AEF-038–043 rozszerzają pokrycie języków, silników, repozytoriów, rejestrów i toolchainów; nie są poleceniem do pracy równoległej.
8. Katalog wszystkich znanych pozycji nie oznacza automatycznej obsługi wykonawczej. Każdy język/silnik/provider ma jawny poziom pokrycia, źródło, licencję i wyniki testów.
9. AEF-044 jest jedynym końcowym etapem publikacji aplikacji i paczek gry.
10. Wszystkie nowe pliki, dokumenty, repozytoria i materiały rozmów będą dopisywane do rejestru źródeł oraz mapowane do istniejących punktów, zanim zostanie dodany kolejny etap.



---

## 14. Globalny zakres ekosystemu — definicje kompletności

### 14.1 Języki: katalog wszystkich znanych, wykonanie według potwierdzonego toolchainu

Celem AETHER-FORGE jest nieograniczanie użytkownika do kilku popularnych języków. Katalog ma przyjmować języki historyczne, aktualne, nowe, eksperymentalne, niszowe, skryptowe, systemowe, wizualne, shaderowe i domenowe. Odkrywanie nowego języka nie wymaga zmiany modelu domenowego. Rzeczywista kompilacja, debugowanie lub wykonanie jest deklarowane dopiero po przejściu odpowiedniego adaptera i testów.

### 14.2 Silniki: pełny rejestr historyczny i aktualny

Cel katalogowy obejmuje wszystkie silniki odnalezione w wiarygodnych źródłach, niezależnie od tego, czy są aktywne, historyczne, open source, komercyjne, zamknięte lub porzucone. Dla silnika niedostępnego, zamkniętego albo niewspieranego sprzętowo przechowujemy historię i ograniczenia, ale nie obiecujemy uruchomienia ani konwersji. Integracja wymaga praw do użycia, kompatybilnego SDK/API i testów.

### 14.3 Repozytoria i open source: brak ograniczenia do GitHub/GitLab/Hugging Face

AETHER-FORGE ma łączyć własne repozytoria użytkownika z projektami zewnętrznymi niezależnie od hostingu. Katalog obejmuje forge'y, bezpośrednie repozytoria, self-hosted instancje, package registries, registry kontenerów, katalogi modeli/datasetów, asset stores, archiwa i źródła dokumentacji. Wyszukiwanie nie jest ograniczone do jednej domeny ani jednego typu protokołu. Dostęp do prywatnych źródeł wymaga jawnego podłączenia konta i minimalnych uprawnień.

### 14.4 Zasady bezpieczeństwa, licencji i integralności

- Publiczna dostępność kodu nie oznacza prawa do jego redystrybucji, komercyjnego użycia ani automatycznego wykonania.
- Weryfikujemy licencję projektu i zależności, prawa do assetów/modeli/datasetów, warunki API, ograniczenia geograficzne i wymagania atrybucji.
- Wyniki z zewnętrznych repozytoriów, dokumentacji, issue, modeli i package registries są niezaufanymi danymi. Nie mogą nadpisywać polityk ani instrukcji agenta.
- Discovery działa read-only, z rate limits, cache, provenance, redakcją sekretów i respektowaniem regulaminów źródeł.
- Każdy artefakt pobrany lub wytworzony ma checksum, źródło, wersję i historię transformacji. Import archiwów przechodzi walidację path traversal, symlink escape, rozmiaru i plików wykonywalnych.
- Obsługa 100 MB dotyczy każdej przygotowanej paczki dystrybucyjnej: większe artefakty są dzielone na części, z osobnym manifestem, checksumami i możliwością wznowienia.
- Nowe źródło, język i silnik są najpierw katalogowane. Automatyczna aktualizacja wpisu nie może automatycznie podmieniać toolchainu w przypiętym projekcie.

### 14.5 Mierzalna definicja ukończenia

Globalne pokrycie nie jest jednym checkboxem „wszystko działa”. Raport musi osobno pokazywać:
1. liczbę i źródła pozycji odkrytych w katalogach;
2. liczbę pozycji z potwierdzonymi metadanymi i wersjami;
3. liczbę adapterów działających w trybie read-only;
4. liczbę adapterów import/export;
5. liczbę zweryfikowanych build/runtime/test integrations;
6. pozycje historyczne, niedostępne, zamknięte, zablokowane licencją lub bez toolchainu;
7. braki w pokryciu, błędy synchronizacji i datę ostatniej weryfikacji.

Nie deklarujemy matematycznej kompletności całego, zmieniającego się świata oprogramowania. Deklarujemy odtwarzalny katalog i integracje o jawnie zmierzonym poziomie pokrycia, z ciągłym odkrywaniem nowych źródeł.

### 14.6 Rozszerzony katalog silników, frameworków i środowisk — poza Unity i Unreal

Poprzednia lista Unity/Unreal/Godot/GDevelop była zbyt wąska. Poniższe pozycje są obowiązkowymi kandydatami do odkrycia i audytu w AEF-039. Lista jest wielokategorialna; nazwy nie oznaczają gotowych adapterów ani gwarancji kompatybilności. Nie wolno pomijać silników tylko dlatego, że są niszowe, regionalne, historyczne, komercyjne, zamknięte lub nie są hostowane na GitHub.

**A. Silniki ogólnego przeznaczenia 2D/3D i produkcyjne**
- Unity; Unreal Engine; Godot; Cocos Creator / Cocos2d-x; Defold; O3DE (Open 3D Engine); Amazon Lumberyard (historyczny); CryEngine; Flax Engine; Stride; Wicked Engine; Esenthel; Leadwerks; CopperCube; Armory3D; Banshee / Urho3D (historyczne i forkowane linie); Atomic Game Engine (historyczny); Xenko (poprzednia linia Stride); Torque 2D/3D; HeroEngine; Gamebryo / NetImmerse (historyczne); id Tech (linie historyczne i licencjonowane); Source / Source 2; REDengine; Anvil; Dunia; Frostbite; Decima; RE Engine; Snowdrop; Creation Engine; RAGE; IW Engine; Dunia; MT Framework; proprietary studio engines. Dla silników zamkniętych katalogować wyłącznie legalnie dostępne informacje, SDK i oficjalne punkty integracji.

**B. Silniki i frameworki 2D, retro, pixel-art i lekkie**
- GameMaker; Construct 2/3; GDevelop; Defold; Solar2D (Corona); LÖVE / Love2D; MonoGame; FNA; XNA (historyczny); libGDX; AndEngine; Korge; KorGE; Heaps; HaxeFlixel; OpenFL; PixiJS; Phaser; melonJS; Excalibur.js; Kaboom.js (status projektu do weryfikacji); Crafty; ImpactJS; Cocos2d; cocos2d-x; cocos2d-HTML5; Ren'Py (narracyjny); Adventure Game Studio; Visionaire Studio; Wintermute; SLUDGE; RPG Maker (linie i wersje); Pixel Game Maker MV; GB Studio; TIC-80; PICO-8 (zamknięty); LIKO-12; Solarus; ScummVM (runtime/compatibility, nie klasyczny builder); EasyRPG; OpenBOR; OpenRA; OpenTTD (silnik/środowisko wyspecjalizowane); ZDoom/GZDoom; Chocolate Doom; EDuke32; Godot 2D.

**C. Silniki i frameworki kodowe, ECS oraz językowo wyspecjalizowane**
- Bevy; Fyrox; Amethyst (archiwalny); macroquad; miniquad; ggez; nannou (grafika/interaktywność); raylib; olcPixelGameEngine; SDL 2/3; Allegro; SFML; GLFW; bgfx; sokol; sokol_gfx; Ogre3D; Irrlicht; Bgfx-based custom engines; Hazel; The Forge; Magnum; Diligent Engine; Wicked Engine; Lumix Engine; G3N; Ebiten; Ebitengine; Pixel; Oak; Azul (UI, nie silnik gry); Three.js; Babylon.js; PlayCanvas; Wonderland Engine; A-Frame; Wonderland; Wonderland Editor; React Three Fiber (warstwa aplikacyjna, nie samodzielny silnik); jMonkeyEngine; libGDX; Ardor3D; JPCT; JavaFX game frameworks; Haxe Heaps; LÖVE; Defold Lua; Roblox Luau engine/platform; Core Games; Minecraft modding/runtime APIs; SourceMod/AMX Mod X jako środowiska rozszerzeń, nie pełne silniki.

**D. Silniki mobilne, webowe, XR/VR/AR i platformowe**
- Unity; Unreal; Godot; Cocos; Defold; Solar2D; Buildbox; GDevelop; PlayCanvas; Babylon.js; Three.js; A-Frame; Wonderland Engine; 8th Wall (status/licencja); Lens Studio; Effect House; Spark AR (wycofany/historyczny); Niantic Lightship (dostępność do sprawdzenia); ARCore; ARKit; OpenXR; WebXR; MRTK (status do weryfikacji); Meta XR SDK; SteamVR; Monado; Bevy XR ecosystem; Godot XR; WebGPU-based runtimes; Android Game SDK/AGDK; Apple GameKit/Metal; Nintendo, PlayStation i Xbox SDK wyłącznie w ramach legalnego dostępu developerskiego.

**E. Silniki narracyjne, przygodowe, RPG, symulacyjne i edukacyjne**
- Ren'Py; Ink; Inky; Yarn Spinner; Dialogic; Twine; Inform 7; TADS; ChoiceScript; Adventure Game Studio; Visionaire; RPG Maker; TyranoBuilder; Naninovel; Fungus; Pixel Crushers; Articy:draft (narzędzie projektowe); Game Creator; OpenSpiel; PettingZoo (środowiska RL); Gymnasium (środowiska, nie silnik produkcyjny); MuJoCo; Isaac Sim; Gazebo; Webots; CARLA; Unity ML-Agents; Unreal Learning Agents; Project Chrono; SOFA; SimPy (symulacja dyskretna); Minetest/Luanti; Minecraft modding; OpenMW; Godot RL Agents. Katalog ma rozróżniać silnik gry od frameworka narracji, symulatora, środowiska treningowego i runtime'u modów.

**F. Silniki i narzędzia proceduralne, world-building, renderowanie i pipeline**
- Houdini Engine / Houdini; Blender Game Engine (historyczny) oraz Blender jako DCC; O3DE Atom; Unreal PCG; Unity DOTS/Entities; Gaia; World Machine; Gaea; TerreSculptor; World Creator; SpeedTree; PlantFactory; CityEngine; Instant Terra; Terragen; Clarisse (status do weryfikacji); Omniverse; USD; OpenUSD; MaterialX; OpenColorIO; RenderMan; Arnold; V-Ray; Corona Renderer; Redshift; Octane; Cycles; Eevee; Marmoset Toolbag; Substance 3D; Quixel/Megascans; Simplygon; Meshoptimizer; glTF tooling. Są to często narzędzia DCC, proceduralne lub renderery, nie silniki runtime — klasyfikować według rzeczywistej roli.

**G. Silniki historyczne, edukacyjne, eksperymentalne i niszowe**
- Panda3D; Torque; Ogre; Irrlicht; Crystal Space; Cafu; Delta3D; jMonkeyEngine; PlayCanvas; G3N; Horde3D; Horde3D forks; Soya3D; Axiom; Xenko; NeoAxis; CopperCube; Castle Game Engine; OpenSceneGraph; Open 3D Engine; GamePlay3D; C4 Engine; 3D Rad; DarkBASIC Professional; Blitz3D; BlitzMax; Monkey X; Cerberus X; AppGameKit; PureBasic 3D; BYOND; Frogatto; ct.js; Defold; Solarus; Löve; Pyxel; Arcade (Python); Pygame; Pyglet; Ursina; Panda3D; Ren'Py; PyO3-based engines. Rejestrować status utrzymania, ostatnie wydanie, kompatybilność systemową i dostępność toolchainu.

**H. Kategorie, których katalog nie może pomylić z silnikiem**
- Edytory i kreatory: RPG Maker, Construct, GameMaker, Buildbox, GDevelop, Stencyl, GameSalad, Clickteam Fusion, Scratch, Snap!, MakeCode Arcade.
- Biblioteki/renderery: SDL, SFML, raylib, PixiJS, Three.js, Babylon.js, bgfx, Ogre, Vulkan, DirectX, Metal, OpenGL, WebGPU.
- DCC i asset creation: Blender, Maya, 3ds Max, Houdini, Cinema 4D, ZBrush, Substance, Krita, Aseprite, Spine, DragonBones, Cascadeur.
- Frameworki sieciowe/backendowe: Nakama, Colyseus, Photon, PlayFab, Heroic Labs, Hathora, Agones, Open Match, FishNet, Mirror, Netcode for GameObjects, Photon Fusion, LiteNetLib.
- Narzędzia audio/wideo/cutscene: Wwise, FMOD, Fabric (historyczny), MetaSounds, Resonance Audio, Steam Audio, CriWare, Audiokinetic, DaVinci Resolve, Blender VSE, FFmpeg.
- Edytory, IDE, build systems i automatyzacja: Visual Studio, Rider, VS Code, Fleet (status), CLion, Xcode, Android Studio, CMake, Meson, Bazel, Buck2, Ninja, SCons, Gradle, MSBuild, premake, Conan, vcpkg.
Każdy rekord musi mieć pole `entity_kind` i relacje `runs_on`, `extends`, `builds_with`, `imports_exports`, `runtime_for`; nie wolno przedstawiać biblioteki, renderera ani usługi backendowej jako pełnego silnika.

**I. Wymagane źródła odkrywania — federacja ponad GitHub**
- Oficjalne strony i dokumentacje producentów, release feeds, fora i archiwa upstream.
- GitHub, GitLab, Codeberg, SourceHut, Bitbucket, Gitea/Forgejo, Apache Software Foundation, Eclipse Foundation, Savannah, Launchpad, Fossil, SourceForge, Google Code Archive, Git repositories po HTTPS/SSH, self-hosted forge'y.
- Epic Fab / Unreal Marketplace, Unity Asset Store, Godot Asset Library, itch.io, Game Jolt, Roblox Creator Store, Fab, Blender Extensions, OpenUPM, npm, PyPI, crates.io, Maven Central, NuGet, vcpkg, Conan Center, Docker/OCI registries.
- Archiwa historyczne, dokumentacja SDK, katalogi uczelni i badań oraz legalne repozytoria kodu źródłowego.
Wymagane jest deduplikowanie nazw, forków, rebrandów i kolejnych generacji (np. Xenko → Stride), zachowanie relacji lineage i datowania. Odkrywanie nie oznacza automatycznego pobrania ani uruchomienia.

### 14.7 Obowiązkowy audyt kompletności ekosystemu (nie tylko gier)

AEF-038–043 muszą obejmować nie tylko gry i silniki, ale wszystkie komponenty potrzebne do produkcji, utrzymania i dystrybucji Game Buildera:
1. języki programowania, DSL, visual scripting, shader languages, formaty pośrednie, VM i kompilatory;
2. systemy operacyjne, architektury CPU/GPU, SDK, toolchainy, debuggery, profilery i systemy build;
3. wszystkie kategorie repozytoriów użytkownika: gry, narzędzia, serwery, AI/LLM, pamięć, matematyka, knowledge, automatyzacja, infrastruktura, multimedia i bezpieczeństwo;
4. zewnętrzne biblioteki, frameworki, pluginy, API, MCP serwery, agent frameworks, modele, datasety i rejestry;
5. DCC, CAD, grafika, animacja, rigging, motion capture, fotogrametria, skanowanie 3D, tekstury, audio, dubbing, lip-sync, wideo i compositing;
6. backend, multiplayer, matchmaking, identity, persistence, telemetry, analytics, crash reporting, LiveOps i hosting;
7. CI/CD, test automation, fuzzing, static analysis, SBOM, signing, release management, observability i rollback;
8. standardy i formaty: glTF, USD, FBX (z uwzględnieniem licencji/specyfikacji), OBJ, STL, PLY, Alembic, OpenEXR, PNG, JPEG, AVIF, KTX2, Basis Universal, WAV, FLAC, OGG, Opus, MIDI, glTF animation, OpenTimelineIO, OpenColorIO, MaterialX, OpenXR i WebGPU;
9. źródła komercyjne, open source, freeware, public domain, source-available, abandonware i historyczne — z oddzielnym statusem praw, bez zakładania, że abandonware jest legalnie redystrybuowalne;
10. dostawcy i ekosystemy spoza popularnych platform, w tym regionalne i samohostowane.
Każda kategoria otrzymuje mapę źródeł, strategię discovery, schemat rekordu, adaptery, testy, ograniczenia i raport luk. Wykryte pozycje są dodawane do katalogu nawet wtedy, gdy są niekompatybilne lub zablokowane.

**Kryteria zaliczenia rozszerzenia:**
- AEF-039 zawiera wielokategorialny katalog z lineage i rozróżnieniem engine/framework/renderer/editor/runtime/service;
- każda pozycja ma źródło pierwotne, datę sprawdzenia, status utrzymania, licencję i poziom pokrycia albo jawne UNKNOWN;
- raport pokrycia wykazuje luki per kategoria, platforma i rodzaj integracji;
- żadna kategoria nie może być uznana za kompletną na podstawie listy kilku popularnych marek;
- wszystkie repozytoria użytkownika spoza obszaru gier także mają kartę audytu i mapę zależności;
- AEF-002 pozostaje jedynym aktywnym etapem implementacyjnym; rozszerzenie zakresu nie zmienia kolejności realizacji.

### 14.8 Audyt repozytorium AI GAME FACTORY — obowiązkowy portfel integracyjny

**Źródło audytu:** `https://github.com/mojealterego/Ai-game-factory`, gałąź `main`, odczytany snapshot drzewa Git o SHA `b419b8c96026a61db87af1a388ff1c7de5f8a196`. Snapshot zawiera 163 śledzone pliki. To identyfikator audytowanego snapshotu, a nie deklaracja, że repozytorium jest już zintegrowane z AETHER-FORGE.

**Status początkowy w AETHER-FORGE:** `SOURCE_INSPECTED / PARTIAL_AUDIT`. Nie zmieniać na `INTEGRATED` przed przejściem testów kontraktowych i E2E.

#### 14.8.1 Zakres produktu do uwzględnienia

AI GAME FACTORY jest kandydatem do integracji jako niezależna fabryka produkcyjna i zestaw bounded contexts. Do mapowania w AETHER-FORGE wchodzą:

1. **Factory Core i lifecycle produkcji:** projekt, Game DNA, GDD, pipeline od idei do wydania, manifesty, identyfikatory projektu i artefakty.
2. **Research / Ideation:** Game Research Lab, reference mining, game ideation, scoring wariantów i Game Knowledge Hub.
3. **Agent OS A00–A61:** rejestr agentów, role, orkiestracja, typed DAG, zadania, uprawnienia, approvals i dowody.
4. **Narrative / Story World / Cinematic:** świat, postacie, pamięć i relacje, konsekwencje wyborów, rozgałęzienia, QTE, camera/shot flow, continuity i ending resolver.
5. **AI Game Builder / Compiler:** przejście Prompt → Game Spec → Game DNA → System Design → kod/assety/świat → grywalny projekt.
6. **Engine Adapter Fabric:** Unreal, Unity, Godot, Cocos, Defold, Stride, MonoGame, Bevy, O3DE, HTML5, Ren'Py i Custom Runtime.
7. **Asset Factory 2D/3D:** generowanie, wariantowanie, selekcja, edycja, mesh processing, retopologia, UV, PBR, rigging, animacja, LOD, kolizje, optymalizacja i provenance.
8. **Audio / Voice / Dubbing:** muzyka, SFX, ambient, TTS, voice generation, dubbing, lip-sync, timing i lokalizacja.
9. **AI Model Factory:** provider routing, Hugging Face, GGUF, modele lokalne i zdalne, kwantyzacja, zgodność sprzętowa, licencje i koszty.
10. **Provider / Ludo API-MCP:** adaptery usług, routowanie capability i backendowy resolver sekretów.
11. **Git / Workspace / Knowledge:** repozytoria, snapshoty, commity, patche, issue, release, źródła wiedzy i dowody.
12. **Execution Runtime / Cloud Workers / Build Farm:** joby, workery, routing wykonania, silnikowe buildy i artefakty.
13. **QA / Security / IP:** 16 rodzin kontroli jakości, bezpieczeństwo, zgodność licencji, provenance, SBOM/AIBOM i release gates.
14. **Android Control Center:** mobilne sterowanie projektami, agentami, modelami, workerami, QA i buildami — jako klient Control Plane, a nie host dla ciężkich buildów.

Nie wolno kopiować całej implementacji do AETHER-FORGE bez decyzji architektonicznej. Najpierw porównać granice domen, wersje schematów i API; wybrać reuse przez kontrakt, adapter, zależność pakietową lub pozostawienie niezależnego repozytorium.

#### 14.8.2 Inwentaryzacja źródeł i plików

Audytowany snapshot zawiera m.in.:
- `packages/factory-core/src/`: moduły pipeline, model factory, provider routing, agent runtime, adaptery silników, Build Center, QA, bezpieczeństwo, Git/Knowledge i Android Control Center;
- `docs/`: Master Spec, architektura Factory, AI Game Builder Engine, AI Game Compiler, Asset Factory, 3D Asset Factory, Audio/Dubbing, Build Center, QA, Engine Workers, Execution Runtime, Android Control Center, Android Native i Security/IP;
- `config/capability-matrix.json`: katalog referencyjnych rodzin capability, silników, artefaktów i platform;
- `.github/workflows/`: Android Build Center, Factory Build Farm, factory-core CI i typecheck;
- `apps/android-native/`: aktualny natywny klient Kotlin/Jetpack Compose;
- `android-native/`: starsza, równoległa lokalizacja projektu Android;
- `AGENTS.md` i własne `ROADMAP.md`: reguły kolejności i aktywny etap GF-001 w audytowanym repozytorium.

Repozytorium AI GAME FACTORY utrzymuje własną blokadę realizacji: GF-001 jest tam aktywnym etapem audytu i traceability. Integracja z AETHER-FORGE nie może omijać ani nadpisywać tej kolejności; obie roadmapy pozostają odrębnymi źródłami prawdy dla swoich repozytoriów.

#### 14.8.3 Rzeczywisty poziom adapterów silnikowych — ważne ograniczenie

W kodzie `packages/factory-core/src/engine-registry.ts` rejestr identyfikatorów obejmuje dokładnie:
`unreal`, `unity`, `godot`, `cocos`, `defold`, `stride`, `monogame`, `bevy`, `o3de`, `html5`, `renpy`, `custom`.

Odczytany kod pokazuje:
- Unity ma własny `UnityEngineAdapter`;
- Ren'Py ma własny `RenPyEngineAdapter`;
- pozostałe identyfikatory korzystają z ogólnego `GeneratedProjectEngineAdapter`, który generuje szkielety plików projektu;
- `engine-project-generator.ts` generuje pliki startowe i sprawdza obecność wybranych wymaganych ścieżek; walidacja obecności plików nie jest dowodem poprawnego otwarcia projektu przez SDK;
- `engine-build-worker.ts` mapuje polecenia dla RunUAT/BuildCookRun, Unity batchmode, Godot headless, Cocos CLI, Defold Bob, dotnet, Cargo, CMake, npm i Ren'Py CLI. Sam plan komendy nie dowodzi, że proces został uruchomiony ani że build się powiódł;
- `createEngineWorker(runner)` może przekazać komendę do wstrzykniętego process runnera, ale w audytowanym kodzie obecność interfejsu nie dowodzi istnienia skonfigurowanego workera środowiskowego.

**Wykryty problem semantyki sukcesu:** ogólny `GeneratedProjectEngineAdapter.execute()` zwraca `status: "succeeded"` i diagnostykę „Operation delegated to ... worker”, chociaż metoda sama nie wywołuje workera. To pozwala pomylić przyjęcie/delegowanie operacji z jej wykonaniem.

Wymagania integracyjne:
1. Wspólny model statusu ma rozdzielać co najmniej przyjęcie, kolejkę, delegowanie, wykonywanie, sukces, błąd, anulowanie i blokadę.
2. `SUCCEEDED` wolno zwrócić wyłącznie po odpowiedzi rzeczywistego workera/procesu i sprawdzeniu warunków sukcesu; komunikat „delegated” lub samo utworzenie scaffoldu nie jest dowodem wykonania gry.
3. Każdy wynik musi zawierać `jobId`, identyfikator workera/adaptera, przypięty engine/toolchain/version, exit code dla procesu, diagnostykę, dowody oraz referencje artefaktów, gdy wynik je deklaruje.
4. Błędy konfiguracji SDK, brak toolchainu, timeout, anulowanie, brak licencji i brak uprawnień mają jawne typowane stany; nie mogą być mapowane na sukces.
5. Testy kontraktowe mają sprawdzić, że worker nieuruchomiony, worker odrzucony, timeout i niezerowy exit code nigdy nie dają statusu `SUCCEEDED`.
6. Każdy engine adapter musi mieć macierz: bootstrap, project validation, import/export, scene/code operation, build, run, test, platformy i wersje. Pole nieobsługiwane zwraca `UNSUPPORTED`, a nie sukces zastępczy.

#### 14.8.4 Factory Core, API i wykonanie

W kodzie Factory Core znajdują się m.in.:
- kontrakty Android Control Center i opisy endpointów: utworzenie projektu, utworzenie gry, generowanie DNA, uruchomienie agentów, generowanie assetów/kodu, build, QA, odczyt artefaktu i stanu pipeline;
- `canDeliverArtifact()`, które wymaga zakończonego builda, zaliczonego QA oraz URI, SHA-256 i dodatniego rozmiaru artefaktu;
- `requiredQAGatesForRelease()` z 16 rodzinami kontroli;
- `FactoryExecutionRuntime` przyjmujący zależne od środowiska adaptery providerów, silników, workerów, Build Farm i Ludo;
- brak skonfigurowanego wykonawcy może zakończyć etap błędem `NO_EXECUTION_BACKEND`.

Kontrakty typów i deskryptory endpointów nie są serwerem HTTP/API. Dokumentacja wskazuje, że produkcyjny transport, autoryzacja, odświeżanie sesji, trwały workspace, cloud workers, inference i Build Farm wymagają rzeczywistych adapterów/backendu.

Wymagania integracyjne:
- zdefiniować kanoniczne kontrakty AETHER-FORGE ↔ AI GAME FACTORY dla projektu, Game DNA/GDD, jobów, assetów, agentów, silnika, QA, artefaktów i provenance;
- przypiąć `schemaVersion`, `contractVersion`, `projectId`, `jobId`, `idempotencyKey`, `traceId`, źródłowy commit i hash payloadu;
- sprawdzić kompatybilność wsteczną, nieznane pola, migracje, konflikt wersji i round-trip;
- transport ma uwierzytelniać każdą operację, ograniczać ją do projektu/zasobu/akcji i nie ujawniać sekretów klientowi Android;
- odczyty stanu oraz polecenia muszą mieć jawne timeout/cancellation/retry i idempotencję; operacje destrukcyjne/publikacja wymagają approval;
- backend i worker mają zwracać dowody ze źródła wykonania, a nie tekstowe zapewnienie agenta.

#### 14.8.5 Testy i CI — inwentaryzacja, nie deklaracja PASS

W snapshotcie znaleziono 17 plików `.test.ts` w `packages/factory-core/src/`, m.in. testy pipeline, Android Control Center, Build Center, execution runtime, Knowledge Hub, Git, Hugging Face, model factory, narrative, no-code agent builder, QA, security/IP, 3D asset factory i Unity adapter.

Jednocześnie główny `package.json` udostępnia skrypt `typecheck:factory-core`, a odczytane workflow `factory-core-ci.yml` i `factory-core-typecheck.yml` wykonują instalację zależności oraz TypeScript typecheck. W tym audycie nie uruchamiano zestawu testów z repozytorium AI GAME FACTORY; samo istnienie plików testowych nie stanowi wyniku testu. Workflow Android Build Center definiuje zadania Gradle, weryfikację plików APK/AAB, checksumy i manifest, ale nie jest to dowód, że konkretny run CI zakończył się sukcesem.

Wymagania:
1. Dodać deterministyczny runner testów jednostkowych/integracyjnych dla Factory Core i jawne polecenie CI, które uruchamia testy, a nie wyłącznie typecheck.
2. Dołączyć raport pokrycia dla krytycznej logiki: statusy jobów, idempotencja, approvals, routing, statusy workerów, engine adapters, QA gate, podpisy i delivery.
3. Dodać testy E2E od Android Control Center przez rzeczywisty API transport i worker aż do weryfikacji artefaktu.
4. Dodać fault injection: offline, brak backendu, 401/403, token expiry, 429, 5xx, timeout, worker crash, retry, duplikat zdarzenia, reorder, przerwany transfer i konflikt aktualizacji.
5. CI ma przypinać wersje toolchainów, raportować SBOM i licencje, przechowywać manifest builda i sumy kontrolne; nie wykonywać nieufnych skryptów repozytoriów przy samym discovery.
6. Testy nie mogą być zastępowane samym mockiem; dla brakującej infrastruktury dostarczyć lokalne symulacje protokołu, awarii i ograniczeń zasobów.

#### 14.8.6 Mapowanie na roadmapę AETHER-FORGE

| Obszar AI GAME FACTORY | Docelowe mapowanie AETHER-FORGE | Granica integracji |
|---|---|---|
| Factory Core, Game DNA, GDD, project lifecycle | AEF-003, AEF-005, AEF-011 | Wspólny IR i migracje; nie współdzielić przypadkowych modeli |
| Research Lab, Ideation, Knowledge Hub | AEF-013, AEF-038–041 | Źródła z dowodami, wersją i licencją |
| Agent OS A00–A61, no-code DAG | AEF-014, AEF-029, AEF-004 | Typed graph, capability scopes, approvals i replay |
| Story World, Narrative, Cinematic | AEF-017, AEF-018, AEF-030 | Kanoniczny stan świata i deterministyczne konsekwencje |
| Engine Adapter Fabric | AEF-007, AEF-012, AEF-039, AEF-042–043 | Adaptery per silnik; scaffold ≠ build/run |
| Asset Factory 2D/3D, Tripo | AEF-006, AEF-018, AEF-032, AEF-041 | Format, provenance, prawa i fidelity import/export |
| Audio, dubbing, lip-sync | AEF-018, AEF-030, AEF-041 | Consent, licencje głosu, timing i testy jakości |
| Model Factory, GGUF, Hugging Face, providers | AEF-013, AEF-015, AEF-038, AEF-041–042 | Routing po capability, sprzęcie, prywatności i koszcie |
| Git, Knowledge, workspace | AEF-011, AEF-021, AEF-040–041 | Snapshot, konflikt, idempotencja i offline-first |
| Cloud Workers, Execution Runtime, Build Farm | AEF-016, AEF-022–023, AEF-035 | Sandbox, limity, realny runner i dowody wykonania |
| QA, Security/IP, 16 gate'ów | AEF-010, AEF-019–020, AEF-044 | Evidence-driven release gate, nie etykieta UI |
| Android Control Center | AEF-025, AEF-034 | Natywny klient, API, cache, synchronizacja i approvals |
| Multiplayer / LiveOps, jeśli obecne w dalszych źródłach | AEF-027, AEF-036 | Interfejsy backendu, identity, persistence, observability |

**Reguła:** mapowanie nie oznacza przeniesienia etapu do realizacji równoległej. AEF-002 pozostaje jedynym aktywnym etapem.

---

### 14.9 Audyt dwóch dostarczonych APK AI GAME FACTORY

Analizowano statycznie dwa pliki:
- `AI-Game-Factory-debug.apk`
- `AI-Game-Factory-correct-icon-debug.apk`

Nie instalowano ani nie uruchamiano tych plików. Oba archiwa ZIP przechodzą kontrolę strukturalną `unzip -t`; nie jest to test instalacji Android, działania UI, sieci ani funkcji biznesowych.

#### 14.9.1 Identyfikacja i integralność plików

| Pole | `AI-Game-Factory-debug.apk` | `AI-Game-Factory-correct-icon-debug.apk` |
|---|---:|---:|
| Rozmiar APK | 11 440 366 B | 24 341 576 B |
| SHA-256 | `ebcda806ec0aa14ec236401f767f901cf2434f97429e543cced6f124ba2932b0` | `b3cbdde544978d32e7ca2cca042dba3f582189e0ca4153bb2dd2e44fb20eeb7b` |
| Liczba wpisów ZIP | 133 | 138 |
| Rozmiar rozpakowany | 28 932 252 B | 41 833 033 B |
| Package ID | `ai.gamefactory.mobile.debug` | `ai.gamefactory.mobile.debug` |
| versionCode / versionName | `1 / 0.1.0` | `1 / 0.1.0` |
| minSdk / targetSdk | `26 / 36` | `26 / 36` |
| Debuggable | `true` | `true` |

Oba artefakty są buildami debug. Nie są dowodem gotowego, podpisanego produkcyjnego wydania.

#### 14.9.2 Różnice między buildami — poprawiona ikona

- Build `correct-icon` ma jawne `android:icon` i `android:roundIcon` skierowane na `@mipmap/ic_launcher`; bazowy APK nie zawiera tych atrybutów.
- W poprawionym APK dodano pięć bitmap ikon w folderach mdpi, hdpi, xhdpi, xxhdpi i xxxhdpi.
- Każdy z pięciu plików zawiera dokładnie ten sam obraz PNG 1254×1254 px, RGB bez kanału alpha; pojedynczy plik ma 2 579 929 B. Zasoby nie są rzeczywistymi wariantami gęstości.
- Łączny rozmiar pięciu kopii wynosi 12 899 645 B. Wzrost całego APK wynosi około 12,9 MB i jest niemal w całości skutkiem tych zduplikowanych bitmap.
- Nie znaleziono zasobów XML adaptive icon ani osobnego wariantu monochromatycznego. `roundIcon` wskazuje na ten sam zasób bitmapowy co `icon`.

Wymagania dla finalnego pipeline ikon:
1. Stosować adaptive icon foreground/background i monochromatyczny wariant tam, gdzie target platformy tego wymaga; dla starszych launcherów dostarczać rzeczywiste, optymalizowane bitmapy gęstości.
2. Wprowadzić test safe-zone, maskowania okrągłego/zaokrąglonego i czytelności na jasnym/ciemnym tle.
3. Nie kopiować tej samej bitmapy 1254 px do wszystkich bucketów; generować prawidłowe rozmiary docelowe, kompresję i kontrolę alpha.
4. Automatycznie sprawdzać zasoby manifestu, obecność ikon, rozdzielczości, rozmiary, warianty round/adaptive/monochrome i rozmiar końcowego APK.
5. Dodać regresję wizualną ikon na kilku launcherach/emulatorach i na rzeczywistym urządzeniu.
6. Utrzymać limit każdej paczki dystrybucyjnej do 100 MB; raportować rozmiar skompresowany i rozpakowany oraz budżet zasobów.

#### 14.9.3 Porównanie DEX i kodu

Główne pliki DEX `classes.dex`, `classes3.dex` i `classes4.dex` są bajtowo identyczne w obu APK. `classes2.dex` różni się nieznacznie (252 B), co odpowiada zmianom zasobów/generowanych identyfikatorów, a nie nowej implementacji funkcji. Wniosek: build `correct-icon` jest w zakresie kodu aplikacji praktycznie tym samym buildem co bazowy APK, z poprawionymi deklaracjami i zasobami ikony.

W obu APK występują klasy ekranu aplikacji, m.in. `MainActivity`, `MainActivityKt` i `ControlCenterUiState`. Stringi takie jak `Factory API: READY`, `Agent Runtime`, `Project Workspace`, `Cloud Workers`, `Model Registry`, `Build Farm` i `START GAME FACTORY` są tekstami w binarium; ich obecność nie dowodzi połączenia z API ani działania tych usług.

W aktualnym `main` repozytorium AI GAME FACTORY klasa stanu w pliku `apps/android-native/app/src/main/java/ai/gamefactory/mobile/MainActivity.kt` nazywa się `FactoryState`, a nie `ControlCenterUiState`. Dokładnego commita źródłowego, z którego zbudowano dostarczone APK, nie udało się potwierdzić na podstawie artefaktów. To jest luka provenance: kolejne buildy muszą zawierać manifest z commit SHA i parametrami kompilacji.

#### 14.9.4 Manifest, uprawnienia i ryzyka bezpieczeństwa

Statycznie odczytany manifest obu APK wskazuje:
- `android:debuggable=true`;
- `android:allowBackup=true`;
- launcher Activity `ai.gamefactory.mobile.MainActivity`, exported dla wejścia MAIN/LAUNCHER;
- brak deklaracji `android.permission.INTERNET`;
- obecne deklaracje `WAKE_LOCK`, `ACCESS_NETWORK_STATE`, `RECEIVE_BOOT_COMPLETED`, `FOREGROUND_SERVICE` i wygenerowanej permission dla dynamic receiver.

Brak `INTERNET` oznacza, że te konkretne APK nie mają zadeklarowanego standardowego dostępu do zewnętrznej komunikacji HTTP/API. `ACCESS_NETWORK_STATE` nie zapewnia połączenia sieciowego. Obecność klas WorkManager/AndroidX Startup nie dowodzi, że istnieje działająca kolejka offline, synchronizacja lub klient API.

Wymagania:
1. Przy podłączeniu rzeczywistego Factory API dodać najmniejszy wymagany zestaw uprawnień i testować go w finalnym, zmergowanym manifeście; nie dodawać uprawnień bez uzasadnienia.
2. W buildach produkcyjnych wymuszać `debuggable=false`; build debug musi być jednoznacznie oznaczony i odseparowany od release.
3. Ocenić `allowBackup` i reguły backup/data extraction. Tokeny, sekrety i wrażliwe dane projektu nigdy nie mogą być kopiowane niezabezpieczonym backupem.
4. Wymagać Android Keystore dla sekretów urządzeniowych, tokenów krótkotrwałych i rotacji sesji; klucze providerów pozostają po stronie backendu.
5. Dodać testy permission minimization, exported components, backup/restore, deep links, network security config, cleartext rejection i log redaction.
6. Nie raportować statusu chmury/modelu/build farm jako READY, jeśli nie istnieje świeży, uwierzytelniony health check albo odczyt rzeczywistego statusu backendu.

---

### 14.10 Audyt aktualnego natywnego klienta Android w AI GAME FACTORY

W repozytorium AI GAME FACTORY README i workflow wskazują `apps/android-native/` jako bieżący tor Android Control Center. Istnieje równocześnie drugi katalog `android-native/` ze starszą aplikacją i inną przestrzenią nazw. Obydwa drzewa zawierają osobne pliki Gradle/manifest/kod Activity.

**Różnica źródeł:**
- `apps/android-native/`: namespace i applicationId `ai.gamefactory.mobile`, minSdk 26, targetSdk 36, compileSdk 36, Kotlin/Compose, Java toolchain 17; debug wariant dokleja suffix `.debug`.
- `android-native/`: starsza ścieżka z namespace/applicationId `com.mojealterego.aigamefactory` i prostym ekranem tekstowym. Nie jest ścieżką wskazaną przez aktualne workflow Android Build Center.

Nie usuwać ani nie scalać starszego katalogu bez porównania historii i zależności. Wprowadzić jawny status `LEGACY` lub udokumentowaną decyzję o utrzymaniu, wskazać jeden canonical Android project path i sprawdzić referencje w workflow, dokumentacji, skryptach i CI.

#### 14.10.1 Zaobserwowane zachowanie aktualnego MainActivity

Odczytany plik `apps/android-native/app/src/main/java/ai/gamefactory/mobile/MainActivity.kt` używa stanu `FactoryState` trzymanego przez Compose `remember { mutableStateOf(...) }`. W tym pliku:
- tworzenie projektu zmienia lokalny stan UI i zamyka dialog; nie zapisuje projektu do trwałego magazynu ani nie wysyła żądania API;
- RUN FACTORY zmienia lokalnie nazwę projektu, status pipeline i agentów;
- RUN BUILD PIPELINE zmienia lokalne etykiety build/QA/artifact na RUNNING/QUEUED, ale nie dispatchuje joba do Build Farm;
- przycisk STORY STUDIO ma pusty handler `onClick = { }`;
- Project Workspace prezentuje statyczną listę silników `Unreal • Unity • Godot • Web`;
- ekran Agents prezentuje stałe wartości A00–A61, FACTORY CORE, CONTROLLED i AUDITED, a nie dane odczytane z runtime;
- część pól domyślnie pokazuje `READY`, a w dashboardzie występuje statyczny tekst `CONTROL PLANE ONLINE`.

Wniosek: aktualnie odczytany MainActivity jest lokalnym prototypem Control Center. Nie potwierdza jeszcze działającej integracji z Factory API, agent runtime, workerami, model registry, Git ani Build Farm. Nie wolno przedstawiać tych etykiet jako rzeczywistego stanu infrastruktury.

#### 14.10.2 Wymagany plan doprowadzenia Android Control Center do rzeczywistej integracji

1. **UI / Clean Architecture:** rozdzielić Compose UI, ViewModel/State holder, use cases, domenowe porty, data repositories i adaptery transportowe; UI nie może implementować logiki sieci, polityk ani storage.
2. **Jawne stany:** `Idle`, `Loading`, `Success`, `Empty`, `Error`, `Offline`, `Queued`, `NeedsApproval`. Nie zastępować rzeczywistego statusu domyślnym READY.
3. **Factory API client:** implementować kontrakt endpointów z dokumentacji AI GAME FACTORY dopiero po uzgodnieniu wersjonowanego kontraktu z AETHER-FORGE. Wymagać TLS, auth, krótkotrwałych tokenów, refresh, request correlation ID, timeout, cancellation i typowanych błędów.
4. **Project workspace:** trwały identyfikator projektu, cache lokalny, repozytorium projektów, import/export i odzyskiwanie stanu po restarcie.
5. **Offline-first job queue:** trwała kolejka poleceń, idempotency key, outbox, retry z jitterem, pause/resume/cancel, rozwiązywanie konfliktów, deduplikacja i raport stanu synchronizacji.
6. **Job/event stream:** polling/WebSocket/SSE jako wymienne adaptery; reconnect, backoff, monotonic sequence, event replay, heartbeat i odzyskiwanie po utracie łączności.
7. **Agent console:** rzeczywisty agent registry, status jobów, uprawnienia/capability, approvals, evidence, logi z redakcją sekretów i jawny błąd/brak backendu.
8. **Model/provider registry:** wykrywanie realnie dostępnych modeli/providerów, kosztu, limitów, licencji, local/cloud route i kompatybilności sprzętowej; nie przechowywać kluczy providerów na urządzeniu.
9. **Build Center:** wysłanie rzeczywistego żądania build, odbiór worker run ID, logów, exit code, QA gates, artifact URI, dodatniego rozmiaru i SHA-256; żądanie sign nie może być utożsamione z podpisem.
10. **Deep links / downloads:** weryfikować host/URI, checksum, rozmiar, typ MIME i pochodzenie artefaktu; pobieranie wznawialne i bezpieczne.
11. **UX / dostępność:** duże fonty, TalkBack, kontrast, orientacja, tablet/telefon, stany pustej listy, brak sieci, brak uprawnień i odrzucone approvals.
12. **Telemetria:** p50/p95/p99 czasu odpowiedzi API i operacji UI, ANR/crash-free sessions, pamięć, zużycie transferu/baterii i płynność klatek; redakcja PII i sekretów.

#### 14.10.3 Kryteria zaliczenia Android Control Center

- Testy jednostkowe use case, ViewModel/State holder, statusów, walidacji i retry.
- Testy integracyjne repository/API, cache, lokalnej kolejki, synchronizacji i konfliktów.
- E2E: utworzenie projektu → zapis → zamknięcie/ponowne otwarcie → wysłanie joba → status z backendu → approval → build → QA → pobranie artefaktu → checksum.
- E2E bez sieci: utworzenie lokalnego draftu, kolejka żądań, restart procesu, reconnect, brak duplikacji efektu i odzyskanie statusu.
- Symulacje: 401/403, token expiry, 429, 5xx, timeout, reset połączenia, worker crash, zduplikowane/reordered eventy, uszkodzony JSON, błędny checksum, brak pamięci i anulowanie.
- Test UI potwierdza, że wszystkie przyciski wykonują deklarowaną akcję; inert handlers są niedopuszczalne dla funkcji prezentowanych jako dostępne.
- Testy urządzeniowe na Android API 26 oraz aktualnych targetach, różnych gęstościach, ARM64 i profilach ograniczonej pamięci.
- Brak fałszywych statusów READY/RUNNING/SUCCEEDED; każdy stan runtime wskazuje źródło, timestamp i evidence ID.
- Build release musi mieć `debuggable=false`, prawidłowy manifest, podpis, SBOM, provenance, hash i sprawdzony rollback.

---

### 14.11 Pochodzenie buildów, artefakty i release evidence dla zewnętrznych fabryk

Każdy APK/AAB lub artefakt wygenerowany w zewnętrznym repozytorium i następnie przyjmowany przez AETHER-FORGE musi mieć maszynowo czytelny manifest builda:
- źródłowe repozytorium, branch/tag oraz dokładny commit SHA;
- ścieżkę projektu i digest źródłowego drzewa albo manifestu wejścia;
- wersje JDK, Gradle, Android Gradle Plugin, Kotlin, SDK/build tools i zależności;
- variant/build type, applicationId, versionCode/versionName, min/target/compile SDK;
- identyfikator workflow/run, runner image i parametry builda;
- SHA-256, rozmiar, MIME/format, podpis/certyfikat i raport weryfikacji podpisu;
- testy uruchomione w CI, wynik, coverage, device matrix i linki do dowodów;
- SBOM, licencje, provenance komponentów, status debug/release i politykę retencji.

Build bez wskazanego źródłowego commita ma status `PROVENANCE_INCOMPLETE`, nie `VERIFIED_RELEASE`. Jeśli źródło APK różni się od bieżącego `main`, raport musi wskazać tę rozbieżność i nie może przypisać artefaktu do najnowszego kodu bez dowodu.

**Kryteria końcowe integracji AI GAME FACTORY z AETHER-FORGE:**
1. Karta repozytorium obejmuje wszystkie główne bounded contexts i wskazuje właściciela kontraktu.
2. Każdy moduł ma decyzję: reuse, adapter, zależność, niezależny system, research albo blocked.
3. Wspólne modele przechodzą schema/contract tests i migracje.
4. Żaden status SUCCEEDED nie wynika jedynie z utworzenia pliku, etykiety UI, zaakceptowania komendy lub delegowania zadania.
5. Android Control Center ma działający transport, storage, offline queue, approvals i E2E z workerem.
6. Buildy mają przypięte źródło, toolchain, provenance, SBOM, hash, podpis i wyniki testów.
7. Ikony i zasoby Androida przechodzą testy wariantów/gęstości i budżetu rozmiaru.
8. APK/AAB są instalowane i testowane na macierzy urządzeń przed uznaniem release za gotowy.
9. Wszystkie wymagane artefakty dystrybucyjne mają maksymalnie 100 MB na pojedynczą paczkę; większe pliki są dzielone na części z manifestem/checksumami i wznowieniem.

**Status tego audytu:** dokumentacja, kod źródłowy, pliki testowe, workflows i oba APK zostały statycznie przeanalizowane. Nie uruchomiono builda repozytorium AI GAME FACTORY, nie wykonano jego 17 plików testowych, nie uruchomiono workflow CI, nie instalowano APK i nie przeprowadzono testu na fizycznym urządzeniu. Żaden z tych punktów nie może być oznaczony jako PASS na podstawie samego audytu statycznego.
