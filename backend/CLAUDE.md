# Backend (Quarkus)

Zusätzlich zur Root-`CLAUDE.md`. Code, Kommentare und Commits auf Englisch.

## Stack

- Java 21, Quarkus, Maven. Ziel: Lambda-Deployment als **Native Image** (GraalVM). Fallback: JVM + SnapStart, falls der Native Build Probleme macht (dann ADR anlegen).
- Auth: JWT von Cognito, Validierung über `quarkus-oidc`. Jede Abfrage ist auf den Haushalt des Nutzers beschränkt.
- Secrets nur über Konfiguration/Secret-Store lesen (zunächst SSM Parameter Store, später ggf. Vault). Nie loggen.

## Architektur: Domäne im Zentrum

Schichten (Abhängigkeiten zeigen nach innen, Hexagonal/Ports-and-Adapters):

- `domain`: reines Java, **kein Framework, kein AWS-SDK**. Wertobjekte (`Money`, `ProductKey`), Entitäten (`Receipt`, `ReceiptItem`), Domänenlogik (z. B. Bon-Validierung, Preisvergleich), Ports (Interfaces wie `ReceiptRepository`, `ReceiptExtractor`).
- `application`: Anwendungsfälle (Services), orchestrieren Domäne und Ports.
- `adapter`: Implementierungen der Ports (REST/Lambda-Handler, DynamoDB, LLM-Client, SSM). Hier ist Framework-Code erlaubt.
- Keine Geschäftslogik in Handlern oder Adaptern.
- Die Schichtregeln werden mit **ArchUnit**-Tests abgesichert.

## Clean Code in Java

- Sprechende Namen, Methoden kurz und auf einer Abstraktionsebene, Klassen mit einer Verantwortung. Keine Magic Numbers, kein toter Code.
- **Unveränderlichkeit**: Wertobjekte als `record` oder mit `final`-Feldern, keine Setter ohne Grund.
- **Constructor Injection** (CDI), keine Field Injection. Abhängigkeiten als Interfaces.
- **Kein `null` als normaler Rückgabewert**: `Optional` für „kann fehlen“, Eingaben an der Grenze validieren (fail fast) und in gültige Domänenobjekte überführen.
- Exceptions: spezifisch und sprechend, Domänenfehler als eigene Exception-Typen, nie leer fangen, nicht zur Ablaufsteuerung verwenden.
- Geld nie als `double`: `BigDecimal` oder Cent (`long`) im `Money`-Wertobjekt.
- Kommentare erklären das *Warum*. Javadoc für öffentliche Schnittstellen nur, wenn es etwas ergänzt.
- Collections: Streams, wenn sie lesbarer sind, sonst einfache Schleifen. Keine verschachtelten Streams mit Seiteneffekten.

## Design Patterns (gezielt, nicht dekorativ)

Sinnvolle Kandidaten in diesem Projekt:

- **Port/Adapter** für LLM-Client, Speicher, Secret-Store (austauschbar, testbar).
- **Strategy** für Extraktions-/Normalisierungsvarianten (z. B. Bedrock vs. Anthropic API, Regel- vs. LLM-basierte Produktzuordnung).
- **Repository** für den DynamoDB-Zugriff.
- **Factory/Static Factory** für validierte Domänenobjekte (z. B. `Receipt.create(...)` prüft Invarianten).
- **Builder** nur für Objekte mit vielen optionalen Feldern.

Regeln: Ein Pattern braucht einen konkreten Anlass im Code. Keine Patterns auf Vorrat. Erst einfach bauen, bei wiederkehrender Variation refaktorieren. Entscheidungen mit Architekturwirkung als ADR dokumentieren.

## Werkzeuge

- **Spotless** (z. B. google-java-format) für einheitliche Formatierung, in CI als Check.
- **ArchUnit** für Schichtregeln, **JaCoCo** für Testabdeckung (Ziel, besonders in `domain`: hoch; kein Dogma).
- Optional: SpotBugs oder Error Prone für statische Analyse.

## Tests

- JUnit 5 und AssertJ. Given/When/Then, sprechende Testnamen, keine Logik im Test.
- Testen Verhalten, nicht Implementierungsdetails. Domäne ohne Framework testbar (schnelle Unit-Tests), wenige `@QuarkusTest` für die Integration.
- Bon-Validierung (Summe der Positionen minus Rabatte plus Pfand = Gesamtsumme) ist reine Domänenlogik und wird mit den Fixtures aus `../testdata/receipts/` abgesichert.
- LLM-Aufrufe in Tests immer durch eine Fake-Implementierung des Ports ersetzen.
- `./mvnw verify` muss grün sein. Native-Build nur in CI oder bei Bedarf lokal (`./mvnw package -Dnative`).
