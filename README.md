# Supermarket Tracker

Track your supermarket spending from photographed receipts: monthly totals, price history per product, and brand vs. private-label comparison (focus: Aldi). A hobby project to learn AWS, Quarkus, React, Terraform and agent-assisted development.

> Deutsche Version: [README.de.md](README.de.md)

## Status

Early stage (planning). See the [roadmap](docs/en/roadmap.md).

## Idea

1. Photograph a receipt in the PWA (installed on the iPhone).
2. A vision LLM extracts store, date, total and line items.
3. The user confirms or corrects the extracted data, which is then stored.
4. The app shows monthly totals and how the prices of individual products develop.

Operated serverlessly on AWS with the goal of 0 to a few € per month.

## Repository layout

| Path | Content |
|---|---|
| `backend/` | Quarkus (Java 21), AWS Lambda |
| `frontend/` | React + Vite + TypeScript, PWA |
| `infra/` | Terraform (AWS) |
| `docs/de/`, `docs/en/` | Documentation in German and English |
| `testdata/receipts/` | Sanitized JSON fixtures (no receipt photos) |

## Documentation

- Architecture: [`docs/en/architecture.md`](docs/en/architecture.md)
- Roadmap (work packages and checkpoints): [`docs/en/roadmap.md`](docs/en/roadmap.md)
- Decisions (ADRs): [`docs/en/adr/`](docs/en/adr/)

## Privacy and security

This repository is public. It contains no secrets, no real account identifiers and no receipt photos. Please do not commit any.

## License

Released under the [MIT License](LICENSE). Free to use, modify and distribute.
