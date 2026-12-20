# Frontend (React PWA)

Zusätzlich zur Root-`CLAUDE.md`. Code, Kommentare und Commits auf Englisch, sichtbare UI-Texte auf Deutsch (in i18n-Dateien).

## Stack

- React + Vite + TypeScript (`strict`), statisches Hosting (S3 + CloudFront). Primäres Zielgerät: iPhone 13/13 Pro (Safari, als PWA installiert). Mobile First.
- Foto-Aufnahme per `<input type="file" accept="image/*" capture="environment">`. Bild vor dem Upload im Browser auf ca. 1500 px Kantenlänge verkleinern (spart LLM-Kosten).
- Upload direkt nach S3 über eine Presigned-URL vom Backend. Keine großen Dateien durch die API schicken.
- API-Typen aus `docs/de/api.md` bzw. OpenAPI ableiten, nicht doppelt von Hand pflegen.

## Clean Code in TypeScript/React

- Kein `any`, keine ungeprüften Type-Assertions. Typen an den API-Grenzen validieren (z. B. mit einer Schema-Bibliothek).
- Kleine, fokussierte Komponenten. Logik in Hooks oder reine Funktionen auslagern, Darstellung und Datenzugriff trennen.
- Geldbeträge als Integer-Cent, Formatierung nur in der Anzeige (`Intl.NumberFormat('de-DE', ...)`).
- Sprechende Namen, keine Magic Strings. Zustand so lokal wie möglich halten.
- Barrierefreiheit beachten (Labels, Kontraste, Fokus).
- Design Patterns nur mit konkretem Anlass (z. B. Custom Hooks, Composition). Keine Abstraktion auf Vorrat.

## Werkzeuge und Tests

- ESLint (mit TypeScript-Regeln) und Prettier. `npm run lint` und der Formatierungs-Check laufen in der CI.
- Vitest und Testing Library: Verhalten aus Nutzersicht testen, nicht Implementierungsdetails.
- Lint und Tests müssen vor dem Commit grün sein.
- Beachte iOS-Safari-Eigenheiten (PWA-Installation, Kamera, Cache/Service-Worker) und teste auf einem echten iPhone.
