# Working on Course documentation

- Maintain the rendered site's home page in [`index.md`](index.md) and its
  navigation in [`mkdocs.yml`](../mkdocs.yml). [`README.md`](README.md) helps
  readers find their starting point from the GitHub directory. Keep it focused
  on the main reader tasks.
- Put library and server setup in the [quickstart](quickstart.md), maintainer
  checks in [development](development/README.md), and API and module descriptions in
  [reference overview](reference/README.md). Add new maintained site pages to the MkDocs
  navigation. The [API index](api/README.md) complements the maintained
  reference as a source checkout index.
- Use [`manuscript/`](manuscript/README.md) for authored paper sources and the
  [reproduction guide](development/manuscript.md) for build instructions.
- Preserve the historical AST and model-analysis outputs and the review
  records outside the maintained site. Follow the local guides when editing
  their navigation. [Generated documentation](generated/AGENTS.md) ·
  [Review archive](archive/AGENTS.md)
- Prepare the locked `docs` extra using the [quickstart](quickstart.md). Run
  `uv run --no-sync mkdocs build --clean --strict` from the repository root
  after changing site pages or navigation. Check relative links in GitHub-only
  files against the tracked tree.
