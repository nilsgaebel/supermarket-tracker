# ADR 0003: Der Nutzer bestätigt jeden Bon, danach wird das Bild gelöscht

Englische Version: [`../../en/adr/0003-delete-receipt-images-after-confirmation.md`](../../en/adr/0003-delete-receipt-images-after-confirmation.md)

Status: Vorschlag (im Checkpoint von Paket 4b bestätigen)

## Kontext

Leitprinzip: **Der Nutzer ist immer Master der gespeicherten Daten.** Die automatische Erkennung liefert Vorschläge, kein Ergebnis.

Bon-Bilder sind personenbezogen (Einkaufsverhalten, Filiale, Uhrzeit, teils Kartendaten). Der Entwickler will sie nicht lange aufbewahren. Die Speicherkosten in S3 sind vernachlässigbar (bei ca. 20 verkleinerten Bildern pro Monat Bruchteile eines Cents), die Aufbewahrung ist nachrangig und darf nur keine nennenswerten Kosten verursachen.

Die erste nutzbare Version liest Markt, Datum, Gesamtsumme und die Positionen als Rohdaten (Name, Menge, Preis). Der Entwickler testet die Positionen ohnehin schon in Paket 2 und will sie von Anfang an speichern, damit der Preisverlauf mit dem ersten Bon beginnt. Kategorien und Produkt-Normalisierung folgen in den Paketen 5 und 6, damit die detaillierte Kategorisierung die erste Version nicht verzögert.

## Entscheidung

- Jeder Bon wird nach dem Auslesen vom Nutzer bestätigt oder korrigiert (Status `PENDING_CONFIRMATION`, dann `CONFIRMED`). Nichts wird automatisch bestätigt, auch nicht bei plausiblen Werten.
- Die Bestätigung ist ein Tipp: Das Bild steht neben den erkannten Werten. Sie ist direkt nach dem Foto möglich (der Papierbon ist noch zur Hand) oder später gesammelt aus der Bon-Liste.
- Mit der Bestätigung wird das Bild gelöscht. **Sicherheitsnetz:** Eine S3-Lifecycle-Regel löscht alle Bilder spätestens nach 7 Tagen. Ein dann noch unbestätigter Bon bleibt ohne Bild erhalten, seine Werte lassen sich weiter bestätigen oder ändern.
- Unbestätigte Bons werden in Auswertungen getrennt ausgewiesen („+ X € unbestätigt“) und nie stillschweigend als gesichert mitgezählt.
- Die Bestätigung umfasst ab Paket 4 auch die Positionen: Der Nutzer sieht sie neben dem Bild und kann sie ändern, löschen oder ergänzen. Die Summenprüfung (Summe der Positionen gegen Gesamtsumme) dient nur als Hinweis in der Bestätigungsansicht. Ab Paket 5 umfasst die Bestätigung auch die Kategorien.
- **Fallback:** Zeigt der Extraktions-Test (Paket 2), dass die Positionen nicht zuverlässig genug erkannt werden, startet Paket 4 nur mit Markt, Datum und Summe, und die Positionen rücken in ein eigenes Paket.
- Bilder liegen privat in S3 (nie öffentlich). Gespeichert werden die bestätigten Daten, nicht das Bild.

## Alternativen

- **Automatisch bestätigen, wenn die Summenprüfung besteht:** Weniger Aufwand pro Bon, aber der Nutzer wäre nicht mehr Master der Daten, und die Prüfung kontrolliert nur Beträge, nicht Namen.
- **Positionen ungeprüft mitspeichern** (nur Markt, Datum, Summe bestätigen): Weniger Aufwand pro Bon, aber ungeprüfte Daten, die der Nutzer nie bestätigt hat. Widerspricht dem Leitprinzip.
- **Aufbewahrung 30 Tage oder länger:** Erlaubt Neu-Auslesen, widerspricht aber der Datensparsamkeit.
- **Bild nie in S3 speichern** (direkt im Backend verarbeiten): Sehr datensparsam, aber keine Bild-Vorlage für die Bestätigung und keine Wiederholung bei Fehlern.

## Konsequenzen

- **Ein Tipp mehr pro Bon:** Die Nutzungshürde steigt leicht. Gegenmaßnahmen: Bestätigung direkt nach dem Foto, Sammelansicht, schneller Ablauf. Im Checkpoint von Paket 4b wird gemessen, ob die Hürde klein genug bleibt.
- **Mehr Aufwand pro Bon:** Neben Markt, Datum und Summe sind auch die Positionen zu prüfen. Die Summenprüfung hilft (passt sie, genügt ein Blick und ein Tipp), ein Bon mit 30 Positionen und Fehlern dauert aber länger. Im Checkpoint von Paket 4b wird die durchschnittliche Dauer gemessen. Ist sie zu hoch, greift der Fallback oder die Ansicht wird vereinfacht.
- **Keine Lücke bei der Preishistorie:** Alle bestätigten Bons ab Paket 4 enthalten Positionen. Kategorien (Paket 5) und `productKey` (Paket 6) werden rückwirkend zugeordnet.
- Bilder bleiben bis zu 7 Tage liegen, die Kosten sind vernachlässigbar (aktuelle AWS-Preise prüfen). Löschen und Lifecycle-Regeln kosten nichts Nennenswertes.
- Alte Bons lassen sich nicht aus dem Bild neu auslesen. Verbesserungen am Prompt wirken nur für neue Bons.
