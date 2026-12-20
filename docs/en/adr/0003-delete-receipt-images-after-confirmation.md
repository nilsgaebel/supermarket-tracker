# ADR 0003: The user confirms every receipt, then the image is deleted

German version (source): [`../../de/adr/0003-bon-bilder-nach-bestaetigung-loeschen.md`](../../de/adr/0003-bon-bilder-nach-bestaetigung-loeschen.md)

Status: proposal (confirm at the checkpoint of package 4b)

## Context

Guiding principle: **The user is always the master of the stored data.** Automatic recognition provides suggestions, not results.

Receipt images are personal data (shopping behavior, store, time, sometimes card data). The developer does not want to keep them for long. The storage cost in S3 is negligible (for about 20 downscaled images per month, fractions of a cent); retention is secondary and just must not cause significant cost.

The first usable version reads store, date, total and the line items as raw data (name, quantity, price). The developer tests line items in package 2 anyway and wants to store them from the start, so that the price history begins with the first receipt. Categories and product normalization follow in packages 5 and 6, so that detailed categorization does not delay the first version.

## Decision

- Every receipt is confirmed or corrected by the user after extraction (status `PENDING_CONFIRMATION`, then `CONFIRMED`). Nothing is confirmed automatically, not even plausible values.
- Confirming takes one tap: the image is shown next to the recognized values. It is possible right after taking the photo (the paper receipt is still at hand) or later, collectively, from the receipt list.
- The image is deleted on confirmation. **Safety net:** an S3 lifecycle rule deletes all images after 7 days at the latest. A receipt that is still unconfirmed by then is kept without its image; its values can still be confirmed or changed.
- Unconfirmed receipts are shown separately in evaluations ("+ X € unconfirmed") and never silently counted as verified.
- From package 4, confirmation also covers line items: the user sees them next to the image and can change, delete or add them. The sum check (sum of items against total) serves only as a hint in the confirmation view. From package 5, confirmation also covers categories.
- **Fallback:** If the extraction test (package 2) shows that line items are not recognized reliably enough, package 4 starts with store, date and total only, and line items move into their own package.
- Images are stored privately in S3 (never public). The confirmed data is stored, not the image.

## Alternatives

- **Confirm automatically when the sum check passes:** less effort per receipt, but the user would no longer be the master of the data, and the check only verifies amounts, not names.
- **Store line items unverified** (confirm only store, date, total): less effort per receipt, but unverified data the user never confirmed. Contradicts the guiding principle.
- **Retention of 30 days or longer:** allows re-extraction, but contradicts data minimization.
- **Never store the image in S3** (process it directly in the backend): very data-minimizing, but no image reference for the confirmation and no retry on errors.

## Consequences

- **One more tap per receipt:** the usage barrier rises slightly. Countermeasures: confirmation right after the photo, a collective view, a fast flow. The checkpoint of package 4b measures whether the barrier stays low enough.
- **More effort per receipt:** besides store, date and total, the line items must be checked too. The sum check helps (if it matches, a glance and one tap are enough), but a receipt with 30 items and errors takes longer. The checkpoint of package 4b measures the average duration. If it is too high, the fallback applies or the view is simplified.
- **No gap in the price history:** all confirmed receipts from package 4 contain line items. Categories (package 5) and `productKey` (package 6) are assigned retroactively.
- Images stay for up to 7 days; the cost is negligible (verify current AWS pricing). Deleting and lifecycle rules cost nothing significant.
- Old receipts cannot be re-extracted from the image. Prompt improvements only apply to new receipts.
