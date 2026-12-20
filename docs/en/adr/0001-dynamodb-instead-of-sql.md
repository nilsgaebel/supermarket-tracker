# ADR 0001: DynamoDB instead of a relational database

German version (source): [`../../de/adr/0001-dynamodb-statt-sql.md`](../../de/adr/0001-dynamodb-statt-sql.md)

Status: proposal (confirm before MVP 1 implementation)

## Context

The project has two users and roughly 500 to 1000 receipt line items per month. Cost is the most important criterion. We need persistence for price histories over months, but no complex queries.

## Decision

DynamoDB in on-demand mode. Evaluations (monthly totals, trends, brand comparison) are computed in memory in the Lambda.

## Alternatives

- **Aurora Serverless / RDS**: ongoing cost or a time-limited free tier, too expensive for a hobby project.
- **SQLite file in S3**: very cheap, but concurrency and locking are awkward, little AWS learning value.
- **Plain JSON files in S3**: simple, but queries by product and time range are cumbersome.

## Consequences

- Access patterns must be known up front (single-table design, GSI for price history per product).
- Ad-hoc queries are less convenient than in SQL. Re-evaluate if data volume grows or new requirements appear.
- Practically free at the expected volume.
