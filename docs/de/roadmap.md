# Roadmap

Englische Version: [`../en/roadmap.md`](../en/roadmap.md)

## Worum es geht

- Die App erfasst Supermarkt-Ausgaben über fotografierte Kassenbons, z. B. direkt im Laden. Sie zeigt, wohin das Geld geht und wie sich die Preise einzelner Produkte entwickeln.
- Das Projekt dient auch zum Lernen (AWS, Quarkus, React, Terraform, Vault, Arbeiten mit Agenten). Der Lerneffekt zählt mehr als der Funktionsumfang, die App soll aber dauerhaft nutzbar sein.
- Das größte Risiko ist, dass die Nutzung einschläft. Das Foto muss deshalb in wenigen Sekunden erledigt sein. Alles andere läuft im Hintergrund oder später.
- Die App macht nur Vorschläge. Was gespeichert wird, bestätigt oder korrigiert immer der Nutzer, auch wenn alle automatischen Prüfungen passen.
- Die erste Version liest Markt, Datum, Gesamtsumme und die einzelnen Positionen (Name, Menge, Preis). Kategorien und das Zusammenführen gleicher Produkte kommen später und halten die erste Version nicht auf. Erkennt der Test in Paket 2 die Positionen nicht zuverlässig genug, startet Paket 4 nur mit Markt, Datum und Summe.
- Entwicklungszeit: etwa 3 Stunden pro Woche, im Urlaub mehr. Einen festen Termin gibt es nicht.
- Die Bilder der Bons werden nach der Bestätigung gelöscht (siehe ADR 0003). Sie aufzubewahren ist nebensächlich, es darf vor allem nichts kosten.
- Erfolg nach drei Monaten: Die App wird bei jedem Einkauf genutzt, sie gibt einen besseren Überblick über die Ausgaben, und im Projekt wurde viel gelernt.

## Vorgehen pro Paket

1. Vor dem Start gibt es einen kurzen Plan für das Paket.
2. Umgesetzt wird in kleinen Schritten, mit einem Branch pro Aufgabe.
3. Am Ende steht ein Checkpoint: Das Ergebnis wird geprüft, erst danach beginnt das nächste Paket.
4. Entscheidungen, die das Ziel betreffen, werden als ADR festgehalten.

## Paket 1: Fundament (erledigt)

- [x] ZIP entpackt, Git initialisiert, Projektordner in VS Code geöffnet
- [x] Öffentliches Repo `supermarket-tracker` auf GitHub angelegt und den ersten Commit gepusht
- [x] Secret Scanning, Push Protection, Dependabot und Branch-Protection für `main` eingeschaltet
- [x] AWS-Account abgesichert: MFA, Root nur noch für Konto- und Billing-Einstellungen, Alltagszugang über IAM Identity Center
- [x] Budget-Alarm eingerichtet (2 USD pro Monat)
- [x] Geprüft, dass nichts Privates im Repo liegt (Account-ID, E-Mail-Adresse, Bon-Fotos)

**Checkpoint erreicht:** Das Repo ist öffentlich, die Schutzfunktionen sind aktiv, und die Anmeldung läuft über eine kurzlebige Sitzung mit MFA statt über Root.

## Paket 2: Bons auslesen testen (sobald echte Bons da sind)

- [ ] 10 bis 20 Aldi-Bons fotografieren (flach, dunkler Untergrund, gutes Licht) und nur lokal in `testdata/receipts/_raw/` ablegen
- [ ] Die richtigen Werte (Markt, Datum, Gesamtsumme, Positionen) von Hand eintragen, persönliche Angaben entfernen (Filiale, Uhrzeit, Karten- und Kundendaten) und als JSON in `testdata/receipts/` einchecken
- [ ] Prompt und JSON-Schema für Markt, Datum, Gesamtsumme und Positionen entwickeln (Name, Menge, Einzelpreis, Zeilensumme, Rabatt, Pfand)
- [ ] Messen: Wie oft stimmen Gesamtsumme, Markt und Datum? Wie oft die Positionen? Wie oft geht die Summenprüfung auf? Was kostet ein Bon?

**Checkpoint:** Entscheidung über Ansatz und Modell und darüber, ob Paket 4 die Positionen gleich mitliest. Wichtig ist auch, wie oft korrigiert werden muss, denn davon hängt ab, wie sich das Bestätigen anfühlt (siehe ADR 0003).

## Paket 3: Grundgerüst in AWS (mehrere Sitzungen)

- [ ] Terraform: State-Backend (S3 mit Locking)
- [ ] S3 für das Frontend, CloudFront, S3 für die Bon-Bilder (privat), DynamoDB, Cognito
- [ ] Quarkus-Lambda „Hello“ (JVM) mit JWT-Prüfung und eine React-PWA mit Login
- [ ] Backend-Gerüst mit `domain`, `application` und `adapter`, dazu Spotless, ArchUnit und JaCoCo
- [ ] CI-Workflows laufen mit Path-Filtern

**Checkpoint:** Der Login funktioniert auf dem iPhone, die API antwortet, die Kosten liegen bei etwa 0 €, und die CI ist grün.

## Paket 4: Erste nutzbare Version

**4a: Foto hochladen und auslesen**

- [ ] Foto aufnehmen, im Browser verkleinern und per Presigned-URL hochladen. Das muss schnell gehen, damit es im Supermarkt funktioniert
- [ ] Verarbeitungs-Lambda: Markt, Datum, Gesamtsumme und Positionen auslesen (als Rohdaten), auf Plausibilität prüfen (Datum nicht in der Zukunft, Summe über 0), die Summe der Positionen mit der Gesamtsumme vergleichen und speichern
- [ ] Jeder Bon bekommt den Status `PENDING_CONFIRMATION`. Nichts wird automatisch bestätigt
- [ ] Bon-Liste mit Markt, Datum, Summe, Status und Anzahl der Positionen

**Checkpoint 4a:** Das Foto ist im Markt in wenigen Sekunden hochgeladen, und kurz darauf erscheint der Bon mit Markt, Datum, Summe und Positionen.

**4b: Bestätigen und auswerten**

- [ ] Bestätigungsansicht: Das Bild steht neben den erkannten Werten und Positionen, und das Ergebnis der Summenprüfung wird als Hinweis gezeigt. Der Nutzer bestätigt mit einem Tipp oder korrigiert Werte und Positionen (ändern, löschen, ergänzen). Danach wird das Bild gelöscht
- [ ] Schneller Ablauf: Bestätigen ist direkt nach dem Foto möglich, solange der Papierbon noch zur Hand ist, und später gesammelt aus der Liste
- [ ] Monatssumme: Bestätigte Bons zählen. Unbestätigte stehen getrennt daneben („+ X € unbestätigt“)
- [ ] S3-Lifecycle als Sicherheitsnetz: Bilder sind spätestens nach 7 Tagen gelöscht

**Checkpoint 4b:** Die App wird 1 bis 2 Wochen bei echten Einkäufen genutzt. Ist die Hürde klein genug, auch mit dem Bestätigen der Positionen? Wie lange dauert es im Schnitt? Sind die Bilder wirklich gelöscht?

## Paket 5: Kategorien

- [ ] Kategorien (zum Beispiel Obst, Gemüse, Milchprodukte, Süßigkeiten, Getränke, Haushalt): Die App schlägt eine vor, der Nutzer korrigiert sie in der App (zum Beispiel Obst zu Süßigkeiten). Ab jetzt gehören die Kategorien zur Bestätigung
- [ ] Korrekturen werden gemerkt (Rohname zu Kategorie) und gelten auch rückwirkend für bereits bestätigte Positionen aus Paket 4
- [ ] Ausgaben pro Kategorie und Monat

**Checkpoint:** Die meisten Kategorien stimmen, eine Korrektur dauert nur wenige Sekunden und wirkt auch auf bereits bestätigte Positionen.

## Paket 6: Produkte zusammenführen und Preisverlauf

- [ ] `productKey`, Marke oder Eigenmarke, Preis pro kg bzw. l, auch rückwirkend für alle bestätigten Positionen ab Paket 4
- [ ] Preisverlauf pro Produkt (nur aus bestätigten Positionen) und Vergleich von Marke und Eigenmarke
- [ ] Hinweis, wenn Preise oder die Monatsausgaben steigen

**Checkpoint:** Gleiche Produkte werden zusammengeführt, und eine echte Preissteigerung wird richtig angezeigt.

## Lernpakete (einplanbar nach Paket 4a)

- **L1: Native Image und Deployment über CI/CD** mit einer OIDC-Rolle und manueller Freigabe. Checkpoint: Das Deployment läuft ohne Access Keys, und der Kaltstart ist gemessen.
- **L2: HashiCorp Vault lokal** (Docker Compose, `quarkus-vault` mit KV, AppRole und Policies). Checkpoint: Der LLM-Key kommt lokal aus Vault, und das Modell lässt sich erklären.
- **L3: Review- und Test-Subagents, Skills und Hooks** in Claude Code. Checkpoint: Ein Review-Agent findet in einem Pull Request nachweislich echte Probleme.

## Später (Backlog)

- Mehrere Haushalte, Nutzung durch Freunde und Familie
- Weitere Ideen wie Export oder weitere Märkte
- Digitale Bons (Rewe eBon, Lidl Plus) zusätzlich zum Fotografieren
