# Maintain the Course manuscript

- Update the [methods](03_methods.md) and [results](04_results.md) together when
  the library walkthrough, local health check, or offline inventory changes.
  Verify inventory counts against [the committed evidence](../../data/ast_inventory.json)
  before revising a reported number.
- Use the [reproduction guide](../development/manuscript.md) to run the checks
  and render from a detached Course worktree at `projects/working/course`.
  The guide carries the Template pin and the stage 03 and 04 commands.
  Inspect the PDF, HTML, and validation report under that worktree's
  `output/`.
- Keep publication metadata and formats in [the manuscript configuration](config.yaml)
  and citation entries in [the bibliography](references.bib). The manuscript
  render and the MkDocs site have separate build paths.
