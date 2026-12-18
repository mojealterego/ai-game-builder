# AETHER-FORGE — roadmapa implementacyjna

## Zasady
- Implementacja etapami; nie przechodź dalej, dopóki bieżący etap nie ma kodu, testów i wyniku.
- Nie usuwaj istniejących plików projektu Unity.
- Brak automatycznego wykonywania kodu z promptów, assetów lub pobranych dokumentów.
- Każda integracja silnika działa przez adapter z allowlistą operacji, dry-run, audytem i rollbackiem.
- Wyniki testów urządzeń fizycznych i wyniki symulacji muszą być oznaczane oddzielnie.

## Etapy

- [x] **AEF-001 — MCP Core i domenowe bramki walidacyjne.** Transport STDIO JSON-RPC, allowlista narzędzi, walidator narracji, walidator sektora świata, walidator profilu Android, preflight assetów, generator wpisu provenance oraz testy jednostkowe/protokołu.
- [ ] **AEF-002 — Unity Editor Adapter.** Bezpieczny adapter odczytu projektu/scen, katalogowanie assetów i dry-run operacji; bez dowolnego wykonywania skryptów.
- [ ] **AEF-003 — Canonical Narrative IR.** Schemat JSON, wersjonowanie, migracje, symulacja przebiegów, testy osiągalności i eksport Ink/Unity.
- [ ] **AEF-004 — Open-World Data Model.** Sektory, biomy, deterministic seeds, streaming contracts, granice komórek i HLOD metadata.
- [ ] **AEF-005 — Android Performance Adapter.** Odczyt logcat/Perfetto/ADB, profile sprzętowe, fault injection, soak simulation i raport percentyli.
- [ ] **AEF-006 — Asset Pipeline Adapter.** Import manifestów glTF/FBX/USD, LOD checks, normal-map conversion gates i provenance ledger.
- [ ] **AEF-007 — Unreal Adapter.** Osobny adapter UE z bezpiecznym routingiem, dry-run i obsługą Sequencer/World Partition/PCG.
- [ ] **AEF-008 — CI/CD i Android Release.** Testy kompilacji, AAB, PAD, 16 KB ELF validation, SBOM, podpisy i staged rollout.
- [ ] **AEF-009 — MCP Apps UX.** Interaktywny flowchart narracji, cockpit wydajności i stany integracji.
- [ ] **AEF-010 — Security/Resilience Hardening.** Auth dla transportu zdalnego, RBAC, rate limits, audyt, redakcja sekretów, replay/idempotency i testy Blue Team.

## Kryteria AEF-001
- 100% testów krytycznych walidatorów przechodzi.
- Nieznane narzędzia i metody są odrzucane.
- Serwer nie wykonuje powłoki ani nie zapisuje danych wejściowych automatycznie.
- Protokół nie wypisuje diagnostyki do stdout.
