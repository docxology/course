# Course examples

This directory contains standalone demonstrations and diagnostics for the
documentation generator. For an example of creating and assessing a lesson,
start with the [library walkthrough](../docs/library.md).

To inventory the current package, set up the [locked environment](../docs/quickstart.md)
and follow the [temporary documentation inventory](../docs/development/testing.md#temporary-documentation-inventory)
from the repository root. That procedure uses a temporary directory and
disables model calls. Use the [repository checks](../docs/development/testing.md#repository-checks)
to verify current behavior.

The older generator, Markdown export, search and question-answering scripts
assume the repository root as the working directory and use the
`docs/generated/` archive as their output or working directory. Some enable
model calls or rely on earlier model records. Review the [archive maintainer
guide](../docs/generated/AGENTS.md) before adapting a demonstration, and use
a temporary working directory for its outputs.
