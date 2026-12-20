# Supermarket Tracker

Hobbyprojekt: erfasst Supermarkt-Ausgaben in € über fotografierte Kassenbons, speichert Einzelpositionen und zeigt Monatssummen, Preisentwicklung einzelner Produkte und den Vergleich Marke vs. Aldi-Eigenmarke. Zwei Nutzer (Entwickler + Partnerin), Nutzung auf dem iPhone 13/13 Pro als PWA. Hauptmarkt: Aldi, selten Edeka/Rewe.

## Sprachen (wichtig)

- **Interaktion mit dem Entwickler: Deutsch** (Muttersprache). Antworten, Erklärungen, Rückfragen und Pläne in dieser Session immer auf Deutsch.
- **Code auf Englisch**: Bezeichner, Kommentare, Javadoc/TSDoc, Log- und Fehlermeldungen, Commit-Messages, Branch-Namen, Pull Requests, Issues.
- **Dokumentation zweisprachig (DE + EN)**: Struktur `docs/de/` und `docs/en/` mit gleichen Dateinamen, dazu `README.md` (EN) und `README.de.md` (DE). Deutsch ist die Quelle, Englisch die Übersetzung. Bei jeder Änderung an einem Dokument beide Versionen im selben Commit anpassen. Eine Doku-Änderung ist erst fertig, wenn beide Sprachen stimmen.
- **UI-Texte der App: Deutsch** (die Nutzer sind deutschsprachig). Texte in Ressourcendateien (i18n) ablegen, nicht im Code verstreuen, damit später weitere Sprachen möglich sind.
- Diese `CLAUDE.md`-Dateien sind Arbeitsanweisungen und bleiben auf Deutsch.

## Ziel und Rahmen

- **Ziel:** Der Entwickler und seine Partnerin fotografieren Kassenbons, am besten direkt im Supermarkt. Die App zeigt das Haushaltsbudget, wo das Geld bleibt und wie sich die Preise einzelner Produkte entwickeln.
- **Lernen vor Nutzen:** Der Lerneffekt (AWS, Quarkus, React, Terraform, Vault, Agent-Workflows) wiegt mehr als der Funktionsumfang. Die Nutzung muss aber dauerhaft funktionieren.
- **Die Nutzungshürde ist das größte Risiko:** Foto-Upload in Sekunden, Verarbeitung im Hintergrund, Korrektur später. Jede Änderung muss diese Hürde halten oder senken, nie erhöhen.
- **Zeit:** ca. 3 Stunden pro Woche (im Urlaub mehr), kein fester Termin. Gearbeitet wird in kleinen Paketen mit Checkpoints, siehe `docs/de/roadmap.md`.
- **Datensparsamkeit:** Bon-Bilder werden nach der Bestätigung gelöscht (ADR 0003), gespeichert werden nur die extrahierten Daten.
- **Scope:** Die erste nutzbare Version (Paket 4) liest Markt, Datum, Gesamtsumme und die Positionen als Rohdaten, der Nutzer bestätigt alles. Kategorisierung (Paket 5) und Produkt-Normalisierung (Paket 6) folgen und verzögern die erste Version nicht. Fallback laut Paket 2: Werden Positionen nicht zuverlässig erkannt, startet Paket 4 nur mit Markt, Datum und Summe.
- **Der Nutzer ist Master der Daten:** Jeder Bon wird vom Nutzer bestätigt oder korrigiert, bevor er als gesichert gilt, unabhängig von automatischen Prüfungen. Die Automatik macht nur Vorschläge und gibt Hinweise. Nichts wird ohne Bestätigung als gesichert gespeichert oder ausgewertet.

## Prämissen

- **Kosten sind das wichtigste Kriterium.** Ziel: 0 bis wenige € pro Monat. Jede neue AWS-Ressource braucht eine Begründung und eine Kosteneinschätzung (siehe `docs/de/architecture.md`). Bevorzuge Free-Tier-fähige, serverlose Dienste. Keine dauerhaft laufenden Instanzen, keine Aurora/RDS.
- **Lernprojekt**: AWS, Quarkus, React, Terraform, HashiCorp Vault, Claude-Code-Workflows. Erkläre Entscheidungen kurz, statt nur Code zu liefern.
- **Hohe Code-Qualität** (siehe unten) ist ein Ziel, kein Nebenprodukt.
- Architektur, offene Entscheidungen und Aufgaben stehen in `docs/de/`. Lies `docs/de/architecture.md` und `docs/de/roadmap.md`, bevor du größere Änderungen planst.

## Öffentliches Repository

Das Repo ist öffentlich (u. a. wegen der kostenlosen Pipeline-Ressourcen bei GitHub Actions). Alles im Repo und im Git-Verlauf ist für jeden lesbar. Daraus folgt:

- **Keine Secrets, Tokens, API-Keys** in Code, Konfiguration, Terraform, Tests, Doku oder Commit-Messages. Ein einmal committetes Secret gilt als kompromittiert: rotieren, nicht nur löschen.
- **Keine echten Identifikatoren**: AWS-Account-IDs, ARNs echter Ressourcen, E-Mail-Adressen, Domains, echte Namen. Konfiguration über Variablen und Parameter, Beispielwerte nur als `*.example`.
- **Keine Bon-Fotos im Repo.** Bons verraten Einkaufsverhalten, Filiale, Uhrzeit und teils Kartendaten. Bilder sind per `.gitignore` ausgeschlossen. Als Testdaten werden nur bereinigte JSON-Fixtures eingecheckt (ohne Filiale, Uhrzeit, Kassierernummer, Karten- oder Kundendaten, Datum grob verschoben). Ein Bild nur nach manueller Schwärzung und bewusst mit `git add -f`.
- **Sicherheit darf nicht auf Geheimhaltung beruhen**: Authentifizierung für jeden Endpunkt, Least Privilege, keine öffentlichen Buckets.
- **GitHub Actions absichern**: minimale `permissions` pro Workflow, nie `pull_request_target` mit Secrets, AWS-Zugriff nur per OIDC (keine langlebigen Access Keys), Actions auf feste Versionen pinnen.
- **Repo-Einstellungen**: Secret Scanning und Push Protection aktivieren, Branch-Protection für `main`, Dependabot (`.github/dependabot.yml`).
- **Lizenz: MIT** (siehe `LICENSE` und ADR 0002). Neue Abhängigkeiten müssen mit einer MIT-Veröffentlichung vereinbar sein: Lizenz prüfen, bei Copyleft (GPL/AGPL) oder Nutzungsbeschränkungen vorher fragen.
- Vor jedem Commit prüfen: Enthält die Änderung etwas, das nicht öffentlich sein soll?

## Struktur

- `backend/`: Quarkus (Java 21), läuft als AWS Lambda (Native Image)
- `frontend/`: React + Vite + TypeScript, PWA
- `infra/`: Terraform (AWS)
- `docs/de/`, `docs/en/`: Architektur, Aufgaben, ADRs (`adr/`)
- `testdata/receipts/`: bereinigte JSON-Fixtures für Bon-Tests
- Jedes Teilprojekt hat eine eigene `CLAUDE.md` mit den lokalen Regeln.

## Befehle

Backend (nach dem Projekt-Setup): `cd backend && ./mvnw verify`, Dev Mode: `./mvnw quarkus:dev`
Frontend: `cd frontend && npm ci && npm run lint && npm test && npm run build`
Infra: `cd infra/envs/dev && terraform fmt -recursive && terraform validate && terraform plan`

## Code-Qualität

Grundsätze für alle Teilprojekte:

- **Clean Code**: sprechende Namen, kurze Funktionen auf einer Abstraktionsebene, eine Verantwortung pro Klasse/Modul, keine Magic Numbers, kein toter Code, keine Duplikate. Kommentare erklären das *Warum*, nicht das *Was*.
- **SOLID und Komposition vor Vererbung.** Abhängigkeiten zeigen nach innen (Domäne kennt kein Framework, kein AWS-SDK, keine HTTP-Typen).
- **Design Patterns gezielt einsetzen**: Ein Pattern braucht einen konkreten Anlass im Code (z. B. austauschbarer LLM-Anbieter -> Strategy/Port-Adapter). Keine Patterns auf Vorrat (YAGNI), keine künstliche Abstraktion. Erst die einfachste saubere Lösung, bei wiederkehrender Variation (Rule of Three) refaktorieren. Wenn ein Pattern eine Architekturentscheidung ist, als ADR festhalten.
- **Fail fast**: Eingaben an den Systemgrenzen validieren, danach mit gültigen Objekten arbeiten.
- **Tests sind Teil der Qualität**: lesbar (Given/When/Then), testen Verhalten statt Implementierung, deterministisch, schnell.
- **Automatische Prüfungen** (Formatierung, Linting, Architekturtests) laufen lokal und in der CI. Details in den `CLAUDE.md` der Teilprojekte.
- Bei Review-Fragen („ist das sauber?“) ehrlich bewerten und konkrete Verbesserungen vorschlagen, nicht nur bestätigen.

## Harte Regeln

- **Kein `terraform apply`, `terraform destroy` oder schreibender AWS-CLI-Befehl ohne ausdrückliche Bestätigung.** Immer erst `terraform plan` zeigen und zusammenfassen (besonders IAM und öffentliche Zugriffe).
- IAM nach Least Privilege. Keine `*`-Rechte auf `*`-Ressourcen. S3-Buckets nie öffentlich.
- **Geldbeträge nie als `float`/`double`.** Java: `BigDecimal` oder Cent als `long` (am besten in einem `Money`-Wertobjekt); TypeScript: Cent als Integer.
- Jede Änderung an Parser, Validierung oder Preislogik bekommt Tests.
- Keine `.env`- oder `*.tfvars`-Dateien lesen oder committen.

## Arbeitsweise

**Paketweise arbeiten** (`docs/de/roadmap.md`): Zuerst einen kurzen Plan für das aktuelle Paket vorlegen, dann umsetzen, am Checkpoint auf die Prüfung des Entwicklers warten und erst danach das nächste Paket beginnen. Wichtige Entscheidungen mit Wirkung auf das Ziel ausdrücklich bestätigen lassen und als ADR festhalten, damit das Projekt nicht vom ursprünglichen Ziel abdriftet.

1. Erst Plan (Plan Mode), dann Umsetzung. Bei Unsicherheit fragen, nicht raten.
2. Kleine, abgeschlossene Aufgaben, ein Branch pro Aufgabe (`feature/<short-name>`), kleine Commits mit englischen Messages.
3. Vor dem Abschluss: Tests und Linter des betroffenen Teilprojekts ausführen, Doku in beiden Sprachen prüfen.
4. Architekturentscheidungen mit Alternativen als kurzes ADR in `docs/de/adr/` und `docs/en/adr/` festhalten.
5. Wenn du eine Regel hier ergänzen würdest, weil etwas wiederholt schiefging, schlage es vor.

## Konventionen

- Zeitzone für Bon-Daten: Europe/Berlin. Währung: EUR.
