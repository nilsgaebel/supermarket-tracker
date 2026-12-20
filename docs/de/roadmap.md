# Roadmap: Pakete und Checkpoints

Englische Version: [`../en/roadmap.md`](../en/roadmap.md)

## Ziel und Rahmen

- **Ziel:** Zwei Personen fotografieren Kassenbons, am besten direkt im Supermarkt. Die App zeigt das Haushaltsbudget, wo das Geld bleibt und wie sich die Preise einzelner Produkte entwickeln.
- **Lernen vor Nutzen:** Der Lerneffekt (AWS, Quarkus, React, Terraform, Vault, Agent-Workflows) wiegt mehr als der Funktionsumfang. Die App muss aber dauerhaft genutzt werden.
- **Größtes Risiko ist die Nutzungshürde:** Upload in Sekunden, Verarbeitung im Hintergrund, Korrektur später. Das Foto muss schnell gehen, sonst schläft die Nutzung ein.
- **Der Nutzer ist Master der Daten:** Jeder Bon wird nach dem Auslesen vom Nutzer bestätigt oder korrigiert, unabhängig von automatischen Prüfungen. Die Automatik liefert nur Vorschläge und Hinweise.
- **Scope der ersten Version:** Gelesen werden Markt, Datum, Gesamtsumme und die Positionen als Rohdaten (Name, Menge, Preis). Kategorien und Produkt-Normalisierung folgen in den Paketen 5 und 6 und verzögern die erste nutzbare Version nicht. Zeigt der Extraktions-Test (Paket 2), dass die Positionen nicht zuverlässig genug erkannt werden, startet Paket 4 nur mit Markt, Datum und Summe.
- **Zeit:** ca. 3 Stunden pro Woche (im Urlaub mehr). Kein fester Termin.
- **Bilder:** Die Speicherung ist nachrangig, sie darf nur keine nennenswerten Kosten verursachen. Bilder werden nach der Bestätigung gelöscht (siehe ADR 0003).
- **Erfolg nach 3 Monaten:** Die App wird bei jedem Einkauf genutzt, der Überblick über die Finanzen ist besser, es wurde viel gelernt.

## Arbeitsweise pro Paket

1. **Plan:** Vor dem Start legt Claude einen kurzen Plan für das Paket vor.
2. **Umsetzung** in kleinen Schritten, ein Branch pro Aufgabe.
3. **Checkpoint:** Der Entwickler prüft das Ergebnis. Erst danach beginnt das nächste Paket.
4. **Entscheidungen** mit Wirkung auf das Ziel werden ausdrücklich bestätigt und als ADR festgehalten.

## Paket 1: Fundament (ca. 2 bis 3 Stunden)

- [ ] ZIP entpacken, `git init -b main`, Projektordner in VS Code öffnen
- [ ] Öffentliches GitHub-Repo `supermarket-tracker` unter `nilsgaebel` anlegen, ersten Commit pushen
- [ ] Secret Scanning und Push Protection aktivieren, Branch-Protection für `main`, Dependabot aktiv
- [ ] AWS-Account absichern: MFA, kein Root im Alltag, IAM Identity Center oder eingeschränkter Benutzer
- [ ] AWS-Budget-Alarm bei 2 € einrichten und testen
- [ ] Prüfen, dass nichts Privates im Repo liegt (Account-IDs, Bon-Fotos)

**Checkpoint:** Repo öffentlich, Schutzfunktionen aktiv, Budget-Alarm per E-Mail getestet, Anmeldung mit eingeschränkten Rechten funktioniert.

## Paket 2: Extraktions-Test (sobald echte Bons da sind)

- [ ] 10 bis 20 Aldi-Bons fotografieren (flach, dunkler Untergrund, gutes Licht), **lokal** in `testdata/receipts/_raw/` ablegen
- [ ] Erwartete Werte (Markt, Datum, Gesamtsumme, Positionen) von Hand prüfen, bereinigen (ohne Filiale, Uhrzeit, Karten-/Kundendaten) und als JSON-Fixture in `testdata/receipts/` einchecken
- [ ] Extraktions-Prompt und JSON-Schema für Markt, Datum, Gesamtsumme und Positionen (Name, Menge, Einzelpreis, Zeilensumme, Rabatt, Pfand) entwickeln
- [ ] Messen: Anteil korrekt erkannter Gesamtsummen, Märkte und Daten, Anteil korrekt erkannter Positionen, Anteil Bons mit bestandener Summenprüfung, Kosten pro Bon

**Checkpoint:** Entscheidung für Ansatz und Modell und dafür, ob Paket 4 die Positionen von Anfang an liest. Gemessen wird auch, wie oft eine Korrektur nötig ist, denn davon hängt ab, wie sich die Bestätigung anfühlt (siehe ADR 0003).

## Paket 3: Infrastruktur-Skelett (mehrere Sitzungen)

- [ ] Terraform: State-Backend (S3 mit Locking)
- [ ] S3 (Frontend), CloudFront, S3 (Bon-Bilder, privat), DynamoDB, Cognito
- [ ] Quarkus-Lambda „Hello“ (JVM) mit JWT-Validierung, React-PWA mit Login
- [ ] Backend-Gerüst `domain` / `application` / `adapter`, Spotless, ArchUnit, JaCoCo
- [ ] CI-Workflows laufen (Path-Filter)

**Checkpoint:** Login auf dem iPhone funktioniert, die API antwortet, Kosten bei ca. 0 €, CI grün.

## Paket 4: Erste nutzbare Version

**4a: Upload und Verarbeitung**

- [ ] Foto aufnehmen, im Browser verkleinern, per Presigned-URL hochladen (schnell, im Markt nutzbar)
- [ ] Verarbeitungs-Lambda: Extraktion von Markt, Datum, Gesamtsumme und Positionen (Rohdaten), Plausibilitätsprüfung (Datum nicht in der Zukunft, Summe > 0) und Summenprüfung (Summe der Positionen gegen Gesamtsumme), Speichern
- [ ] Jeder Bon landet im Status `PENDING_CONFIRMATION`. Nichts wird automatisch bestätigt
- [ ] Bon-Liste mit Markt, Datum, Summe, Status und Anzahl Positionen

**Checkpoint 4a:** Ein Foto ist im Markt in wenigen Sekunden hochgeladen, der Bon erscheint kurz danach mit Markt, Datum, Summe und Positionen.

**4b: Bestätigen und auswerten**

- [ ] Bestätigungsansicht: Bild neben den erkannten Werten und Positionen, Ergebnis der Summenprüfung als Hinweis. Mit einem Tipp bestätigen oder Werte und Positionen korrigieren (ändern, löschen, ergänzen), danach Bild löschen
- [ ] Schneller Ablauf: direkt nach dem Foto bestätigbar (der Papierbon ist noch zur Hand), außerdem später gesammelt aus der Liste
- [ ] Monatssumme: bestätigte Bons zählen, unbestätigte werden getrennt ausgewiesen („+ X € unbestätigt“)
- [ ] S3-Lifecycle als Sicherheitsnetz (Bilder spätestens nach 7 Tagen weg)

**Checkpoint 4b:** Ihr nutzt die App 1 bis 2 Wochen im echten Einkauf. Ist die Hürde klein genug, auch mit der Bestätigung von Positionen pro Bon? Wie lange dauert sie im Schnitt? Sind die Bilder tatsächlich gelöscht?

## Paket 5: Kategorien

- [ ] Kategorien (z. B. Obst, Gemüse, Milchprodukte, Süßigkeiten, Getränke, Haushalt): Die App schlägt eine Kategorie vor, der Nutzer korrigiert sie in der App (z. B. Obst zu Süßigkeiten). Die Bestätigung umfasst ab jetzt auch die Kategorien
- [ ] Korrekturen werden gemerkt (Mapping Rohname zu Kategorie) und wirken auch rückwirkend auf bereits bestätigte Positionen aus Paket 4
- [ ] Ausgaben pro Kategorie und Monat

**Checkpoint:** Die Kategorien stimmen größtenteils, eine Korrektur dauert wenige Sekunden und wirkt auch auf bereits bestätigte Positionen.

## Paket 6: Produkt-Normalisierung und Preisverlauf

- [ ] `productKey`, Marke vs. Eigenmarke, Preis pro kg bzw. l, rückwirkend für alle bestätigten Positionen ab Paket 4
- [ ] Preisverlauf pro Produkt (nur aus bestätigten Positionen), Vergleich Marke vs. Eigenmarke
- [ ] Hinweis bei Preissteigerungen und steigenden Monatsausgaben

**Checkpoint:** Gleiche Produkte werden zusammengeführt, und eine echte Preissteigerung wird korrekt angezeigt.

## Lernpakete (einplanbar nach Paket 4a)

- **L1: Native Image und CI/CD-Deployment** per OIDC-Rolle mit manueller Freigabe. Checkpoint: Deployment läuft ohne Access Keys, Kaltstart gemessen.
- **L2: HashiCorp Vault lokal** (Docker Compose, `quarkus-vault`: KV, AppRole, Policies). Checkpoint: Der LLM-Key kommt lokal aus Vault, du kannst das Modell erklären.
- **L3: Review- und Test-Subagents, Skills, Hooks** in Claude Code. Checkpoint: Ein Review-Agent findet nachweislich reale Probleme in einem Pull Request.

## Später (Backlog)

- Mehrere Haushalte, Nutzung durch Freunde und Familie
- Weitere Erweiterungen (Export, weitere Märkte)
- Digitale Bons (Rewe eBon, Lidl Plus) als Ergänzung zum Scannen
