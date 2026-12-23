# AETHER-FORGE MCP Core

Niezależny moduł serwera AETHER-FORGE dla repozytorium `ai-game-builder`.

## Zakres

- MCP przez STDIO i JSON-RPC 2.0.
- Allowlista narzędzi; brak shell, dostępu do dowolnego systemu plików i destrukcyjnych akcji silnika.
- Deterministyczna walidacja grafu narracji: identyfikatory, referencje krawędzi, jeden start, osiągalność, zakończenia i martwe zaułki.
- Walidacja budżetów sektorów świata: tekstury, geometria, liczba aktywnych NPC i seed proceduralny.
- Walidacja profili Android: budżet czasu klatki, RAM, tekstury i zapas termiczny.
- Preflight assetów: budżet trójkątów, metry, LOD, konwencja normal map, licencja i kontrola hero assetów.
- Kanoniczny wpis provenance z hashem SHA-256 — bez automatycznego zapisu na dysk i bez deklarowania praw autorskich.

## Canonical Game Production IR

The engine-neutral project model is available in `aether_forge.production_ir` (schema 1.0.0). It models Project, World, Scene, Entity, Component, AssetRef, Graph, BuildProfile, AgentTask and Provenance records with globally unique IDs, typed parameters, stable references and reciprocal ownership relationships.

Narrative authoring data is represented independently by `aether_forge.narrative_ir`: immutable typed graph, node, port and edge records. Narrative IR contains declarative content and graph topology only; it has no Unity, Unreal or Godot runtime dependency and never executes narrative content. Engine-specific code and editor object paths belong exclusively in target adapters.

Implemented IR behavior:

- Strict versioned JSON schema: `schemas/game-production-ir-1.0.0.schema.json`.
- Supported legacy migration: `0.9.0 → 1.0.0`, deterministic and idempotent.
- Canonical JSON: sorted object keys, compact UTF-8 output, Unicode NFC normalization, stable SHA-256.
- Limits: 8 MiB document, 64 levels of nesting, 200,000 JSON values, 50,000 records/items per collection.
- Structural validation: unresolved and non-reciprocal references, globally duplicated IDs, typed parameter mismatches, unsupported engine IDs and media types, invalid hashes, graph port direction/type/cardinality, forbidden cycles, unreachable states and disconnected required ports. State graphs can explicitly allow cycles through `cycle_policy`.
- Provenance integrity: provenance digest must match the referenced AssetRef content hash.
- AssetRef URI hygiene: canonical lowercase schemes, ASCII-only references, no user credentials, query strings, fragments or control characters.
- AgentTask integrity: dependency cycle and duplicate idempotency key checks.
- AEF-001 bridge in both directions: export canonical IR payloads to narrative, world-sector, Android performance, asset preflight and provenance validators; import those payloads into an existing IR skeleton with explicit record IDs and no invented ownership records.
- Read-only mapping contracts and deterministic export plans for Unity, Unreal and Godot. Export plans explicitly report `execution: not_performed`.

Primary API: `validate_document`, `canonical_json`, `canonical_sha256`, `serialize_document`, `deserialize_document`, `migrate_document`, `export_aef001_validation_payloads`, `import_aef001_validation_payloads`, `validate_aef001_compatibility`, `get_engine_mapping_contract`, `build_engine_export_plan`.

Detailed design and validation boundaries: `docs/architecture/canonical-game-production-ir.md`.


Narzędzia MCP udostępniają: `ir_validate_document`, `ir_canonicalize_document`, `ir_migrate_document`, `ir_import_aef001_payloads`, `ir_validate_aef001` i `ir_build_engine_export_plan`. Import AEF-001 wymaga istniejącego szkieletu z jawnymi identyfikatorami World/Scene/Graph/BuildProfile/AssetRef; nie tworzy placeholderów ani losowych rekordów. Wszystkie narzędzia IR są read-only względem plików projektu i nie uruchamiają kodu silnika.

## Unity project discovery adapter

Dostępne narzędzia MCP:

- `unity_inspect_project` — read-only inwentaryzacja lokalnego projektu Unity.
- `unity_plan_changes` — walidacja propozycji zmian w `Assets/`; zwraca wyłącznie dry-run i nigdy nie zapisuje plików.

Inspekcja obejmuje:

- kontrolę korzenia projektu oraz wymaganych katalogów `Assets/`, `Packages/`, `ProjectSettings/`;
- odczyt wersji edytora z `ProjectSettings/ProjectVersion.txt`;
- katalog scen, prefabów, skryptów, materiałów, tekstur, modeli i audio;
- SHA-256 plików i stabilne sortowanie wyników;
- GUID, duplikaty GUID i brakujące referencje w obsługiwanych plikach tekstowych;
- zależności bezpośrednie z `Packages/manifest.json` oraz rozwiązane/transitive wpisy z `Packages/packages-lock.json`;
- raport rozszerzeń plików w `Assets/`, których adapter nie klasyfikuje;
- ograniczenia liczby plików, rozmiaru tekstu i hashowania assetów.

Adapter implementuje jawny kontrakt `UnityProjectPort` zdefiniowany poza transportem MCP; serwer MCP wywołuje port, a nie logikę filesystem bezpośrednio. Adapter nie uruchamia Unity Editor, nie wykonuje C#, nie importuje assetów, nie zapisuje ani nie usuwa plików. Nie jest jeszcze wtyczką edytora Unity ani kanałem IPC z działającym procesem edytora. Dry-run jest planem i walidacją — nie wykonaniem zmian.

## Bezpieczeństwo i ograniczenia

- Raport dry-run ma deterministyczny `plan_sha256`, wersję schematu raportu i pełną listę zwalidowanych operacji.
- Odczyt projektu jest domyślnie read-only.
- Odrzucane są symlinki wychodzące poza projekt; operacje dry-run nie mogą przechodzić przez symlinki.
- Ścieżki zmian muszą być kanonicznymi ścieżkami POSIX w obrębie `Assets/`.
- Operacje spoza allowlisty i dodatkowe pola są odrzucane.
- Limit inwentaryzacji: 50 000 plików i 30 sekund; limit odczytu tekstu: 2 MiB; limit hashowania pojedynczego assetu: 512 MiB.
- Błędy odczytu są raportowane jako ostrzeżenia; brak hasha nie jest przedstawiany jako zweryfikowany hash.
- Nieznane typy assetów są raportowane, a nie interpretowane jako obsługiwane.

## Wymagania

- Python 3.11+
- Brak zależności runtime poza biblioteką standardową.

## Uruchomienie lokalne

```bash
python -m pip install -e .
aether-forge-mcp
```

Serwer używa transportu STDIO: wejście i wyjście to pojedyncze komunikaty JSON-RPC zakończone znakiem nowej linii. Nie należy wypisywać logów na stdout.

## Testy

```bash
python -m unittest discover -s tests -v
```

Aktualna macierz zawiera 177 testów: 27 adaptera Unity, 19 walidatorów domenowych, 16 kontraktowych MCP i 115 testów Canonical Game Production IR/Narrative IR. Pokrywa deterministyczność i brak zmian w plikach, referencje i relacje, typowane parametry oraz porty grafów (w tym wildcard `any` z separacją przepływu `flow`), cykle i osiągalność, migrację 0.9.0 → 1.0.0 z walidacją także dla no-op bieżącej wersji, round-trip, limity JSON, fuzzing z ustalonym seedem, spójność provenance/licencji, wymagane i deterministycznie migrowane idempotency keys, dwukierunkową interoperacyjność AEF-001 z ochroną rodzaju Graph i walidacją nie-tekstowych kluczy sekcji, mapowania Unity/Unreal/Godot i transport JSON-RPC. Wcześniejszy wynik 54/54 PASS dotyczył wyłącznie bazowego snapshotu AEF-002 — nie jest wynikiem aktualnej macierzy AEF-003. Workflow AEF-003 jest zarejestrowany, lecz dostępne runy kończą się bez przydzielonego runnera i bez kroków/logów; pełny wynik AEF-003 pozostaje niepotwierdzony.

## Granice MVP

To jest niezależny rdzeń walidacyjny i read-only Unity project discovery adapter. Nie jest to jeszcze pełny edytor wizualny, interpreter Mind Map/Asset Graph, kompilator Unreal, solver SMT/Z3, generator assetów ani pipeline buildów AAB. Każda kolejna integracja silnika pozostaje osobnym adapterem z własnym kontraktem i testami.
