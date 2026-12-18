# AETHER-FORGE MCP Core

Pierwszy, niezależny moduł serwera AETHER-FORGE dla projektu Unity ai-game-builder.

## Zakres wersji 0.1

- MCP przez STDIO i JSON-RPC 2.0.
- Allowlista narzędzi; brak shell, dostępu do dowolnego systemu plików i destrukcyjnych akcji silnika.
- Deterministyczna walidacja grafu narracji: identyfikatory, referencje krawędzi, jeden start, osiągalność, zakończenia i martwe zaułki.
- Walidacja budżetów sektorów świata: tekstury, geometria, liczba aktywnych NPC i seed proceduralny.
- Walidacja profili Android: budżet czasu klatki, RAM, tekstury i zapas termiczny.
- Preflight assetów: budżet trójkątów, metry, LOD, konwencja normal map, licencja i kontrola hero assetów.
- Kanoniczny wpis provenance z hashem SHA-256 — bez automatycznego zapisu na dysk i bez deklarowania praw autorskich.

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

## Podłączenie do klienta MCP

Konfiguracja przykładowa (lokalna, ścieżkę należy dostosować):

```json
{
  "mcpServers": {
    "aether-forge": {
      "command": "python",
      "args": ["-m", "aether_forge.server"],
      "env": { "PYTHONPATH": "Tools/AetherForgeMCP/src" }
    }
  }
}
```

## Granice MVP

To jest pierwszy rdzeń walidacyjny, a nie gotowa integracja z Unreal/Unity. Nie ma jeszcze adaptera edytora, solvera SMT, generatora assetów, zapisów do projektu, buildów AAB ani pomiarów urządzeń. Narzędzia zwracają wyniki walidacji danych przekazanych przez klienta. Każda kolejna integracja będzie dodawana jako osobny adapter z testami kontraktowymi i symulacją awarii.
