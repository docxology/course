# Versioning and releases

New development uses `YYYY.MM.DD` with an optional numeric suffix for a
second version on the same day. The planned version is `2026.12.29`.
Keep the package, application default, lockfile, citation, CodeMeta,
manuscript and planned changelog heading aligned. Regenerate the API
index with `python scripts/build_api_docs.py --write` after a version change.
The [0.1.0 release notes](../releases/v0.1.0.md) keep their original date.

Before release: run the checks in [../verification.md](../verification.md), add
or update release notes under `docs/releases/`, and tag only with maintainer
authorization. Never move or delete tags or minted DOIs.
