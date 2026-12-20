# ADR 0002: MIT-Lizenz

Englische Version: [`../../en/adr/0002-mit-license.md`](../../en/adr/0002-mit-license.md)

Status: entschieden

## Kontext

Das Repository ist öffentlich. Der Code soll für alle kostenlos nutzbar sein, ohne versteckte Einschränkungen. Ohne Lizenz gilt standardmäßig „alle Rechte vorbehalten“, der Code wäre also rechtlich nicht frei nutzbar.

## Entscheidung

Der gesamte Inhalt des Repos (Code und Dokumentation) steht unter der **MIT-Lizenz** (siehe `LICENSE`).

## Alternativen

- **Apache 2.0**: ähnlich frei, mit ausdrücklicher Patentklausel und mehr Formalitäten. Für ein Hobbyprojekt ohne Patentthemen unnötig aufwendig.
- **GPL/AGPL**: Copyleft, verpflichtet Weiterverwender zur Offenlegung unter derselben Lizenz. Widerspricht dem Ziel „keine Einschränkungen“.
- **Unlicense/CC0**: Verzicht auf alle Rechte. In manchen Rechtsordnungen weniger eindeutig als MIT.

## Konsequenzen

- Jeder darf den Code nutzen, ändern, weitergeben und kommerziell verwenden. Lizenztext und Copyright-Hinweis müssen erhalten bleiben.
- Abhängigkeiten müssen mit einer MIT-lizenzierten Veröffentlichung vereinbar sein. Bei neuen Abhängigkeiten die Lizenz prüfen; Copyleft-Lizenzen (GPL/AGPL) nur nach Rückfrage.
- Die Werkzeuge (z. B. Terraform, Vault unter BUSL) sind davon nicht betroffen, solange kein Code von ihnen ins Repo kommt. Bei Bedarf gibt es freie Alternativen (OpenTofu, OpenBao).
- Die Copyright-Zeile in `LICENSE` nennt den GitHub-Benutzernamen `nilsgaebel`.
