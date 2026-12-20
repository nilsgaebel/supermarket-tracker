# Supermarket Tracker

Supermarkt-Ausgaben über fotografierte Kassenbons verfolgen: Monatssummen, Preisverlauf pro Produkt und Vergleich Marke vs. Eigenmarke (Schwerpunkt Aldi). Ein Hobbyprojekt, um AWS, Quarkus, React, Terraform und agentengestützte Entwicklung zu lernen.

> English version: [README.md](README.md)

## Status

Frühe Phase (Planung). Siehe die [Roadmap](docs/de/roadmap.md).

## Idee

1. Einen Bon in der PWA fotografieren (auf dem iPhone installiert).
2. Ein Vision-LLM extrahiert Markt, Datum, Gesamtsumme und Positionen.
3. Der Nutzer bestätigt oder korrigiert die erkannten Daten, danach werden sie gespeichert.
4. Die App zeigt Monatssummen und die Preisentwicklung einzelner Produkte.

Der Betrieb erfolgt serverless in AWS mit dem Ziel von 0 bis wenigen € pro Monat.

## Aufbau des Repos

| Pfad | Inhalt |
|---|---|
| `backend/` | Quarkus (Java 21), AWS Lambda |
| `frontend/` | React + Vite + TypeScript, PWA |
| `infra/` | Terraform (AWS) |
| `docs/de/`, `docs/en/` | Dokumentation auf Deutsch und Englisch |
| `testdata/receipts/` | Bereinigte JSON-Fixtures (keine Bon-Fotos) |

## Dokumentation

- Architektur: [`docs/de/architecture.md`](docs/de/architecture.md)
- Roadmap (Pakete und Checkpoints): [`docs/de/roadmap.md`](docs/de/roadmap.md)
- Entscheidungen (ADRs): [`docs/de/adr/`](docs/de/adr/)

## Datenschutz und Sicherheit

Dieses Repository ist öffentlich. Es enthält keine Secrets, keine echten Account-Kennungen und keine Bon-Fotos. Bitte keine einchecken.

## Lizenz

Veröffentlicht unter der [MIT-Lizenz](LICENSE). Frei nutzbar, veränderbar und weitergebbar.
