# Roadmap: Work packages and checkpoints

German version (source): [`../de/roadmap.md`](../de/roadmap.md)

## Goal and framework

- **Goal:** Two people photograph supermarket receipts, ideally right in the store. The app shows the household budget, where the money goes and how the prices of individual products develop.
- **Learning over usefulness:** The learning effect (AWS, Quarkus, React, Terraform, Vault, agent workflows) outweighs feature completeness. The app must still be used consistently.
- **The biggest risk is the usage barrier:** upload in seconds, processing in the background, correction later. Taking the photo must be quick, otherwise usage fades.
- **The user is the master of the data:** Every receipt is confirmed or corrected by the user after extraction, regardless of automatic checks. The automation only provides suggestions and hints.
- **Scope of the first version:** Store, date, total and the line items as raw data (name, quantity, price) are read. Categories and product normalization follow in packages 5 and 6 and do not delay the first usable version. If the extraction test (package 2) shows that line items are not recognized reliably enough, package 4 starts with store, date and total only.
- **Time:** about 3 hours per week (more during vacations). No fixed deadline.
- **Images:** Storage is secondary; it just must not cause significant cost. Images are deleted after confirmation (see ADR 0003).
- **Success after 3 months:** the app is used for every shopping trip, the overview of finances is better, and a lot has been learned.

## Way of working per package

1. **Plan:** Before starting, Claude presents a short plan for the package.
2. **Implementation** in small steps, one branch per task.
3. **Checkpoint:** The developer reviews the result. Only then does the next package start.
4. **Decisions** that affect the goal are confirmed explicitly and recorded as an ADR.

## Package 1: Foundation (about 2 to 3 hours)

- [ ] Unpack the ZIP, `git init -b main`, open the project folder in VS Code
- [ ] Create the public GitHub repo `supermarket-tracker` under `nilsgaebel`, push the first commit
- [ ] Enable secret scanning and push protection, branch protection for `main`, Dependabot active
- [ ] Secure the AWS account: MFA, no everyday root use, IAM Identity Center or a restricted user
- [ ] Set up and test an AWS budget alert at 2 €
- [ ] Verify nothing private is in the repo (account IDs, receipt photos)

**Checkpoint:** Repo is public, protections are active, the budget alert email was tested, sign-in with restricted permissions works.

## Package 2: Extraction test (once real receipts are available)

- [ ] Photograph 10 to 20 Aldi receipts (flat, dark background, good light) and keep them **locally** in `testdata/receipts/_raw/`
- [ ] Verify the expected values (store, date, total, line items) by hand, sanitize them (no store branch, time, card or customer data) and commit them as JSON fixtures in `testdata/receipts/`
- [ ] Develop the extraction prompt and JSON schema for store, date, total and line items (name, quantity, unit price, line total, discount, deposit)
- [ ] Measure: share of correctly recognized totals, stores and dates, share of correctly recognized line items, share of receipts passing the sum check, cost per receipt

**Checkpoint:** Decision on approach and model, and on whether package 4 reads line items from the start. We also measure how often a correction is needed, because that determines how confirmation feels (see ADR 0003).

## Package 3: Infrastructure skeleton (several sessions)

- [ ] Terraform: state backend (S3 with locking)
- [ ] S3 (frontend), CloudFront, S3 (receipt images, private), DynamoDB, Cognito
- [ ] Quarkus Lambda "Hello" (JVM) with JWT validation, React PWA with login
- [ ] Backend skeleton `domain` / `application` / `adapter`, Spotless, ArchUnit, JaCoCo
- [ ] CI workflows running (path filters)

**Checkpoint:** Login works on the iPhone, the API responds, cost at about 0 €, CI green.

## Package 4: First usable version

**4a: Upload and processing**

- [ ] Capture a photo, downscale in the browser, upload via presigned URL (fast, usable in the store)
- [ ] Processing Lambda: extraction of store, date, total and line items (raw data), plausibility check (date not in the future, total > 0) and sum check (sum of items against total), storing
- [ ] Every receipt lands in status `PENDING_CONFIRMATION`. Nothing is confirmed automatically
- [ ] Receipt list with store, date, total, status and number of line items

**Checkpoint 4a:** A photo is uploaded in the store within a few seconds, and the receipt appears shortly afterwards with store, date, total and line items.

**4b: Confirm and evaluate**

- [ ] Confirmation view: image next to the recognized values and line items, sum check result as a hint. Confirm with one tap or correct values and items (change, delete, add), then delete the image
- [ ] Fast flow: confirmable right after the photo (the paper receipt is still at hand), and later, collectively, from the list
- [ ] Monthly total: confirmed receipts count, unconfirmed ones are shown separately ("+ X € unconfirmed")
- [ ] S3 lifecycle as a safety net (images gone after 7 days at the latest)

**Checkpoint 4b:** You use the app for 1 to 2 weeks on real shopping trips. Is the barrier low enough, including confirming line items per receipt? How long does it take on average? Are the images really deleted?

## Package 5: Categories

- [ ] Categories (e.g. fruit, vegetables, dairy, sweets, drinks, household): the app suggests a category, the user corrects it in the app (e.g. fruit to sweets). From now on the confirmation also covers categories
- [ ] Corrections are remembered (mapping raw name to category) and also apply retroactively to already confirmed items from package 4
- [ ] Spending per category and month

**Checkpoint:** Most categories are right, a correction takes a few seconds and also applies to already confirmed items.

## Package 6: Product normalization and price history

- [ ] `productKey`, brand vs. private label, price per kg or l, retroactively for all confirmed items from package 4
- [ ] Price history per product (confirmed items only), brand vs. private-label comparison
- [ ] Alerts for price increases and rising monthly spending

**Checkpoint:** Identical products are merged, and a real price increase is displayed correctly.

## Learning packages (schedulable after package 4a)

- **L1: Native image and CI/CD deployment** via an OIDC role with manual approval. Checkpoint: deployment works without access keys, cold start measured.
- **L2: HashiCorp Vault locally** (Docker Compose, `quarkus-vault`: KV, AppRole, policies). Checkpoint: the LLM key comes from Vault locally, and you can explain the model.
- **L3: Review and test subagents, skills, hooks** in Claude Code. Checkpoint: a review agent demonstrably finds real problems in a pull request.

## Later (backlog)

- Multiple households, use by friends and family
- Further extensions (export, more stores)
- Digital receipts (Rewe eBon, Lidl Plus) as a complement to scanning
