# ADR 0001: DynamoDB statt relationaler Datenbank

Englische Version: [`../../en/adr/0001-dynamodb-instead-of-sql.md`](../../en/adr/0001-dynamodb-instead-of-sql.md)

Status: Vorschlag (vor MVP-1-Umsetzung bestätigen)

## Kontext

Das Projekt hat zwei Nutzer und grob 500 bis 1000 Bon-Positionen pro Monat. Kosten sind das wichtigste Kriterium. Wir brauchen Persistenz für Preisverläufe über Monate, aber keine komplexen Abfragen.

## Entscheidung

DynamoDB im On-Demand-Modus. Auswertungen (Monatssummen, Trends, Marken-Vergleich) werden in der Lambda im Speicher berechnet.

## Alternativen

- **Aurora Serverless / RDS**: Laufende Kosten oder zeitlich begrenztes Free Tier, für ein Hobbyprojekt zu teuer.
- **SQLite-Datei in S3**: Sehr günstig, aber Concurrency und Locking sind unhandlich, wenig Lerneffekt für AWS.
- **Nur JSON-Dateien in S3**: Einfach, aber Abfragen nach Produkt und Zeitraum sind umständlich.

## Konsequenzen

- Zugriffsmuster müssen vorab bekannt sein (Single-Table-Design, GSI für Preisverlauf pro Produkt).
- Ad-hoc-Abfragen sind unbequemer als in SQL. Bei steigender Datenmenge oder neuen Anforderungen neu bewerten.
- Praktisch kostenlos im erwarteten Umfang.
