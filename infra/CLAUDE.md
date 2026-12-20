# Infrastruktur (Terraform, AWS)

Zusätzlich zur Root-`CLAUDE.md`. Das Repo ist öffentlich: Der Code darf nichts enthalten, was nicht öffentlich sein soll.

- Struktur: `modules/` (wiederverwendbar), `envs/dev/` (Wurzel mit Backend- und Provider-Konfiguration). Erstmal nur eine Umgebung `dev`.
- Terraform-State liegt nicht im Repo. Ziel: S3-Backend mit Locking, einmalig per Bootstrap angelegt.
- **Keine Account-IDs, echten ARNs, Bucket-Namen mit persönlichen Bezügen oder Domains hart codieren.** Alles über Variablen und `data`-Quellen (z. B. `aws_caller_identity`). Beispielwerte nur in `terraform.tfvars.example`; echte `*.tfvars` sind ignoriert.
- Zugriff über ein eigenes AWS-Profil mit eingeschränkten Rechten (IAM Identity Center), nie Root-Zugangsdaten. Für GitHub Actions: OIDC-Rolle mit minimalen Rechten, keine langlebigen Access Keys.
- Alle Ressourcen bekommen die Tags `project=supermarket-tracker` und `env=dev`.
- Kostenregeln: DynamoDB On-Demand, Lambda statt dauerhaft laufender Instanzen, Bon-Bilder löscht das Backend nach der Bestätigung (ADR 0003), zusätzlich eine S3-Lifecycle-Regel als Sicherheitsnetz (Löschung nach 7 Tagen), CloudWatch-Log-Retention begrenzen (z. B. 14 Tage), AWS-Budget-Alarm bei 2 €.
- Sicherheit: S3 Block Public Access, Verschlüsselung aktiv, IAM-Policies mit konkreten Ressourcen. CloudFront greift per Origin Access Control auf S3 zu. Sicherheit beruht nicht auf Geheimhaltung des Codes.
- Code-Qualität: kleine, klar benannte Module mit eindeutigen Ein- und Ausgaben, Variablen mit Beschreibung und Typ, keine Duplikate. `terraform fmt` ist Pflicht, `tflint` ist empfohlen.
- Vor jeder Änderung: `terraform fmt -recursive`, `terraform validate`, `terraform plan`. Den Plan zusammenfassen, kritisch auf IAM und Netzwerk-Öffnungen prüfen. **Kein `apply` ohne Bestätigung.**
