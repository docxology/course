# Working with the generated documentation

Use the October 2, 2025 AST index to identify the recorded modules and counts.
The module pages, per-file JSON and method index contain the extracted records.
[AST index](index.json) · [Module pages](modules/) · [File records](files/) ·
[Method index](methods/index.json)

The archive also contains October 1, 2025 exports and model analyses. Keep their
dates and contents intact, including the generated README and indexes. Maintain
reader navigation in the documentation index and the analysis guide. This
guide covers the AST module, file and method folders and the historical
model-analysis exports, including the domain folders and cross-references.
The existing generated indexes provide the file lists within those folders.
[Documentation index](../README.md) · [Model analysis guide](llm_analysis_md/README.md)

`DocumentationGeneratorService` defaults to this directory and writes its own
README and indexes. To check the current package, use the documented temporary
output directory and set `use_llm=False`. If you retain a new inventory, record
the source revision and generator settings with it. [Generator source](../../src/curriculum/documentation/generator.py) ·
[Temporary inventory procedure](../development/testing.md#temporary-documentation-inventory)

Maintain current package descriptions in the module reference. For counts
quoted by the software paper, use its committed evidence record and reproduction
guide. [Module reference](../reference/modules/index.md) ·
[Manuscript inventory](../../data/ast_inventory.json) · [Reproduction guide](../development/manuscript.md)
