# ADR 0002: MIT License

German version (source): [`../../de/adr/0002-mit-lizenz.md`](../../de/adr/0002-mit-lizenz.md)

Status: decided

## Context

The repository is public. The code should be free for everyone to use, with no hidden restrictions. Without a license, "all rights reserved" applies by default, so the code would not be legally free to use.

## Decision

All content of the repository (code and documentation) is released under the **MIT License** (see `LICENSE`).

## Alternatives

- **Apache 2.0**: similarly free, with an explicit patent clause and more formalities. Unnecessarily elaborate for a hobby project without patent concerns.
- **GPL/AGPL**: copyleft, obliges re-users to publish under the same license. Contradicts the goal of "no restrictions".
- **Unlicense/CC0**: waiver of all rights. Less clear than MIT in some jurisdictions.

## Consequences

- Anyone may use, modify, distribute and commercially use the code. The license text and copyright notice must be retained.
- Dependencies must be compatible with an MIT-licensed release. Check the license of new dependencies; copyleft licenses (GPL/AGPL) only after consultation.
- The tools (e.g. Terraform and Vault under the BUSL) are not affected as long as none of their code enters the repo. Free alternatives exist if needed (OpenTofu, OpenBao).
- The copyright line in `LICENSE` names the GitHub username `nilsgaebel`.
