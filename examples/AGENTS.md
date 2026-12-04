# Working on Course examples

Use the [examples guide](README.md) to locate the current library and
documentation workflows. Keep examples runnable from the repository root
with the [locked environment](../docs/quickstart.md) and document any
additional prerequisites next to the example.

Some older demonstrations use `docs/generated/` for input and output.
Preserve the [generated archive](../docs/generated/AGENTS.md). Use a temporary
output directory for generation and keep model calls disabled when testing
the extractor. Add automated coverage under `tests/` and follow the
[maintainer checks](../docs/development/testing.md).
