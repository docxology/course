# Working on Course documentation

- Maintain the rendered site's home page in [`index.md`](index.md) and its
  navigation in [`mkdocs.yml`](../mkdocs.yml). [`README.md`](README.md) helps
  readers find their starting point from the GitHub directory. Keep it focused
  on the main reader tasks.
- Put library and server setup in the [quickstart](quickstart.md), maintainer
  checks in [development](development/README.md), and API and module descriptions in
  [reference overview](reference/README.md). Add new maintained site pages to the MkDocs
  navigation.
- Use [`manuscript/`](manuscript/README.md) for authored paper sources and the
  [reproduction guide](development/manuscript.md) for build instructions.
- Treat `generated/` as the recorded AST snapshot. Use the [temporary inventory
  procedure](development/testing.md) to check current source and the [module index](reference/modules/index.md)
  for maintained documentation. Preserve the snapshot and the
  [review archive](archive/reviews/README.md) outside the maintained site.
- Run `uv run --no-sync mkdocs build --clean --strict` from the repository root
  after changing site pages or navigation. Check relative links in GitHub-only
  files against the tracked tree.
