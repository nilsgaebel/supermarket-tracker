# Architecture: Supermarket Tracker

Status: draft for MVP 1. Cost is the most important criterion; check prices and free-tier conditions before starting, as they change.

German version (source): [`../de/architecture.md`](../de/architecture.md)

## Goals

- Track supermarket spending in € per month from photographed receipts
- Store line items: price history per product, comparison of brand products vs. Aldi private labels
- Notify when spending rises over the months (e.g. because of price increases)
- Used by two people on an iPhone, operated in AWS for 0 to a few € per month
- High code quality (clean code, sensible use of design patterns), public repository

## Overview

```
iPhone (React PWA)
   |  1. Login (Cognito)          2. Request presigned URL
   v                                   |
CloudFront + S3 (static frontend)      v
                              API (Quarkus Lambda)
   3. Upload photo directly ----------> S3 (receipt images, deleted after confirmation)
      via presigned URL                  | S3 event
                                         v
                              Processing Lambda (Quarkus)
                                - Vision LLM: image -> structured JSON
                                - Plausibility and sum check
                                - Product normalization (mapping table + LLM)
                                         v
                                      DynamoDB
```

## Components

| Area | Choice | Rationale |
|---|---|---|
| Frontend | React + Vite + TypeScript, PWA | No app store needed, installed via Safari |
| Hosting | S3 + CloudFront | Very cheap, CloudFront has a generous free allowance |
| Backend | Quarkus on Lambda (native image) | Career stack, free tier, short cold starts |
| Backend architecture | Domain at the center (ports/adapters) | Testable, swappable adapters (LLM, storage) |
| Auth | Cognito, `quarkus-oidc` | Free tier, two users, relevant pattern |
| Storage | DynamoDB on-demand | Practically free at this data volume |
| Extraction | Vision LLM (Bedrock or Anthropic API) | Best recognition of line items, cents per receipt |
| Secrets | SSM Parameter Store (standard) | Free; Vault only locally for learning |
| IaC | Terraform | Fits the Vault interest |
| CI/CD | GitHub Actions with path filters | Selective builds in a monorepo; a public repo uses pipeline resources cheaply |

## Data model (draft)

Receipt (`Receipt`): `id`, `householdId`, `store` (e.g. ALDI), `purchasedAt`, `totalCents`, `status` (`PROCESSING`, `PENDING_CONFIRMATION`, `CONFIRMED`, `FAILED`), `imageKey`, `createdAt`.

Line item (`ReceiptItem`, from package 4):
- `rawName` (as printed on the receipt), `quantity`, `unitPriceCents`, `lineTotalCents`
- `discountCents`, `isDeposit` (bottle deposit)
- from package 5 (nullable before): `category`
- from package 6 (nullable before): `productKey` (normalized, e.g. `whole-milk-1l`), `brandType` (`PRIVATE_LABEL` or `BRAND`), `brandName`, `baseUnit` (`KG`/`L`/`PIECE`) and `pricePerBaseUnitCents` for comparisons

Mapping table (`ProductMapping`): `rawName` + `store` -> `productKey`, `category`, `brandType`. Maintained through user corrections; saves LLM calls and keeps the mapping stable.

DynamoDB (single-table draft, confirm as an ADR before implementation):
- Receipt: `PK=HH#<householdId>`, `SK=RECEIPT#<purchasedAt>#<id>`
- Items: `PK=RECEIPT#<id>`, `SK=ITEM#<nr>`, `GSI1PK=HH#<householdId>#PRODUCT#<productKey>`, `GSI1SK=<purchasedAt>` (price history per product)
- Mapping: `PK=HH#<householdId>`, `SK=MAP#<store>#<rawName>`

Evaluations (monthly totals, trends, brand comparison) are computed in memory by the Lambda. At roughly 500 to 1000 items per month this is sufficient.

## Receipt validation

- Sum check from package 4: `sum(lineTotal) - discounts + deposits == total`, exact to the cent. The result is only a hint in the confirmation view; nothing is ever confirmed automatically.
- Plausibility checks: date not in the future, items > 0, prices > 0.
- **The user confirms every receipt** (status `PENDING_CONFIRMATION`); from package 4 this covers store, date, total and line items. The image is deleted on confirmation, and an S3 lifecycle rule deletes it after 7 days at the latest (see ADR 0003). Unconfirmed receipts are shown separately in evaluations.
- Line items are read and stored as raw data from package 4. Categories (package 5) and `productKey` (package 6) are assigned retroactively, so the price history covers all confirmed receipts from package 4. Fallback: if the extraction test does not read line items reliably enough, package 4 starts with store, date and total only.
- From package 4b the user can correct store, date, total and line items; from package 5 also categories. Corrections of categories update the mapping table.

## Public repository

The repository is public. Consequences for the architecture:

- Security does not rely on secrecy: every endpoint is authenticated, IAM follows least privilege, buckets are never public.
- No secrets and no real account identifiers in code. Configuration via variables, secrets via SSM (possibly Vault later).
- No receipt photos in the repo; test data are sanitized JSON fixtures.
- GitHub Actions: minimal permissions, AWS access via OIDC, no `pull_request_target` with secrets.
- GitHub settings: secret scanning, push protection, branch protection, Dependabot.
- License: MIT (see ADR 0002).

## Cost (estimate, verify)

- Expectation: under 1 to 2 € per month. Largest item: LLM calls (roughly one to a few cents per receipt).
- Measures: downscale images, use the mapping table, limit log retention, S3 lifecycle, AWS budget alert at 2 €.
- No permanently running instances, no Aurora/RDS (too expensive for this project).

## Vault (learning goal)

- Production: SSM Parameter Store for the LLM API key.
- Local: HashiCorp Vault via Docker Compose with `quarkus-vault` (KV, AppRole, policies, dynamic secrets).
- Optionally later: Vault on a small EC2 instance that is started and stopped via Terraform only for learning sessions. It does not run permanently because of cost.

## Open decisions

- LLM provider: Bedrock or direct Anthropic API (cost, latency, secret management)
- API access: Lambda Function URL (behind CloudFront) or API Gateway HTTP API
- Quarkus Lambda variant: `quarkus-amazon-lambda` directly or the `-http`/REST adapter
- Terraform or AWS CDK (current leaning: Terraform)
- Aldi Süd and Aldi Nord have slightly different receipts: test both if both are used
- Digital receipts (e.g. Rewe eBon, Lidl Plus) as a later alternative to scanning
