# Architektur: Supermarket Tracker

Stand: Entwurf für MVP 1. Kosten sind das wichtigste Kriterium; Preise und Free-Tier-Bedingungen vor dem Start prüfen, sie ändern sich.

Englische Version: [`../en/architecture.md`](../en/architecture.md)

## Ziele

- Supermarkt-Ausgaben in € pro Monat über fotografierte Kassenbons erfassen
- Einzelpositionen speichern: Preisentwicklung pro Produkt, Vergleich Marke vs. Aldi-Eigenmarke
- Hinweis, wenn die Ausgaben über Monate steigen (z. B. wegen Preiserhöhungen)
- Nutzung durch zwei Personen auf dem iPhone, Betrieb in AWS für 0 bis wenige € pro Monat
- Hohe Code-Qualität (Clean Code, sinnvoll eingesetzte Design Patterns), öffentliches Repository

## Überblick

```
iPhone (React-PWA)
   |  1. Login (Cognito)          2. Presigned-URL anfordern
   v                                   |
CloudFront + S3 (statisches Frontend)  v
                              API (Quarkus-Lambda)
   3. Foto direkt per Presigned-URL ----> S3 (Bon-Bilder, Löschung nach Bestätigung)
                                           | S3-Event
                                           v
                              Verarbeitungs-Lambda (Quarkus)
                                - Vision-LLM: Bild -> strukturiertes JSON
                                - Plausibilitäts- und Summenprüfung
                                - Produkt-Normalisierung (Mapping-Tabelle + LLM)
                                           v
                                      DynamoDB
```

## Komponenten

| Bereich | Wahl | Begründung |
|---|---|---|
| Frontend | React + Vite + TypeScript, PWA | Kein App Store nötig, Installation über Safari |
| Hosting | S3 + CloudFront | Sehr günstig, CloudFront mit großem kostenlosem Kontingent |
| Backend | Quarkus auf Lambda (Native Image) | Karriere-Stack, Free Tier, kurze Kaltstarts |
| Backend-Architektur | Domäne im Zentrum (Ports/Adapter) | Testbar, austauschbare Adapter (LLM, Speicher) |
| Auth | Cognito, `quarkus-oidc` | Free Tier, zwei Nutzer, relevantes Muster |
| Speicher | DynamoDB On-Demand | Praktisch kostenlos bei dieser Datenmenge |
| Extraktion | Vision-LLM (Bedrock oder Anthropic API) | Beste Erkennung von Positionen, Cent-Beträge pro Bon |
| Secrets | SSM Parameter Store (Standard) | Kostenlos; Vault erst lokal zum Lernen |
| IaC | Terraform | Passt zu Vault-Interesse |
| CI/CD | GitHub Actions mit Path-Filtern | Selektive Builds im Monorepo; öffentliches Repo nutzt Pipeline-Ressourcen günstig |

## Datenmodell (Entwurf)

Bon (`Receipt`): `id`, `householdId`, `store` (z. B. ALDI), `purchasedAt`, `totalCents`, `status` (`PROCESSING`, `PENDING_CONFIRMATION`, `CONFIRMED`, `FAILED`), `imageKey`, `createdAt`.

Position (`ReceiptItem`, ab Paket 4):
- `rawName` (wie auf dem Bon), `quantity`, `unitPriceCents`, `lineTotalCents`
- `discountCents`, `isDeposit` (Pfand)
- ab Paket 5 (nullable davor): `category`
- ab Paket 6 (nullable davor): `productKey` (normalisiert, z. B. `vollmilch-1l`), `brandType` (`PRIVATE_LABEL` oder `BRAND`), `brandName`, `baseUnit` (`KG`/`L`/`PIECE`) und `pricePerBaseUnitCents` für Vergleiche

Mapping-Tabelle (`ProductMapping`): `rawName` + `store` -> `productKey`, `category`, `brandType`. Wird durch Nutzerkorrekturen gepflegt, spart LLM-Aufrufe und macht die Zuordnung stabil.

DynamoDB (Single-Table-Entwurf, vor der Umsetzung als ADR bestätigen):
- Bon: `PK=HH#<householdId>`, `SK=RECEIPT#<purchasedAt>#<id>`
- Positionen: `PK=RECEIPT#<id>`, `SK=ITEM#<nr>`, `GSI1PK=HH#<householdId>#PRODUCT#<productKey>`, `GSI1SK=<purchasedAt>` (Preisverlauf pro Produkt)
- Mapping: `PK=HH#<householdId>`, `SK=MAP#<store>#<rawName>`

Auswertungen (Monatssummen, Trends, Marken-Vergleich) rechnet die Lambda im Speicher. Bei grob 500 bis 1000 Positionen pro Monat reicht das.

## Validierung eines Bons

- Summenprüfung ab Paket 4: `sum(lineTotal) - discounts + deposits == total`, auf den Cent genau. Das Ergebnis ist nur ein Hinweis in der Bestätigungsansicht, bestätigt wird nie automatisch.
- Plausibilitätsprüfung: Datum nicht in der Zukunft, Positionen > 0, Preise > 0.
- **Der Nutzer bestätigt jeden Bon** (Status `PENDING_CONFIRMATION`), ab Paket 4 sind das Markt, Datum, Gesamtsumme und Positionen. Mit der Bestätigung wird das Bild gelöscht, spätestens nach 7 Tagen löscht es eine S3-Lifecycle-Regel (siehe ADR 0003). Unbestätigte Bons werden in Auswertungen getrennt ausgewiesen.
- Die Positionen werden ab Paket 4 als Rohdaten gelesen und gespeichert. Kategorien (Paket 5) und `productKey` (Paket 6) werden rückwirkend zugeordnet, der Preisverlauf deckt damit alle bestätigten Bons ab Paket 4 ab. Fallback: Liest der Extraktions-Test die Positionen nicht zuverlässig genug, startet Paket 4 nur mit Markt, Datum und Summe.
- Ab Paket 4b kann der Nutzer Markt, Datum, Summe und Positionen korrigieren, ab Paket 5 auch Kategorien. Korrekturen an Kategorien aktualisieren die Mapping-Tabelle.

## Öffentliches Repository

Das Repo ist öffentlich. Konsequenzen für die Architektur:

- Sicherheit beruht nicht auf Geheimhaltung: jeder Endpunkt ist authentifiziert, IAM folgt Least Privilege, Buckets sind nie öffentlich.
- Keine Secrets und keine echten Account-Kennungen im Code. Konfiguration über Variablen, Secrets über SSM (später ggf. Vault).
- Keine Bon-Fotos im Repo; Testdaten sind bereinigte JSON-Fixtures.
- GitHub Actions: minimale Rechte, AWS-Zugriff per OIDC, kein `pull_request_target` mit Secrets.
- GitHub-Einstellungen: Secret Scanning, Push Protection, Branch-Protection, Dependabot.
- Lizenz: MIT (siehe ADR 0002).

## Kosten (Schätzung, prüfen)

- Erwartung: unter 1 bis 2 € pro Monat. Größter Posten: LLM-Aufrufe (ca. ein bis wenige Cent pro Bon).
- Maßnahmen: Bild verkleinern, Mapping-Tabelle nutzen, Log-Retention begrenzen, S3-Lifecycle, AWS-Budget-Alarm bei 2 €.
- Keine dauerhaft laufenden Instanzen, keine Aurora/RDS (zu teuer für dieses Projekt).

## Vault (Lernziel)

- Produktiv: SSM Parameter Store für den LLM-API-Key.
- Lokal: HashiCorp Vault per Docker Compose mit `quarkus-vault` (KV, AppRole, Policies, dynamische Secrets).
- Optional später: Vault auf einer kleinen EC2-Instanz, die per Terraform nur für Lernsessions hoch- und heruntergefahren wird. Läuft dauerhaft nicht, wegen der Kosten.

## Offene Entscheidungen

- LLM-Anbieter: Bedrock oder direkte Anthropic API (Kosten, Latenz, Secret-Verwaltung)
- API-Zugang: Lambda Function URL (hinter CloudFront) oder API Gateway HTTP API
- Quarkus-Lambda-Variante: `quarkus-amazon-lambda` direkt oder `-http`/REST-Adapter
- Terraform oder AWS CDK (aktuelle Tendenz: Terraform)
- Aldi Süd und Aldi Nord haben leicht unterschiedliche Bons: beide testen, falls beide genutzt werden
- Digitale Bons (z. B. Rewe eBon, Lidl Plus) als spätere Alternative zum Scannen
