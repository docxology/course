# Curriculum Repository System

Course is a Python toolkit for organizing learning materials, scoring
assessments, recording learning events, and generating package documentation.
It provides typed models and service classes that can be used independently
of its FastAPI development server. Install `curriculum-repository`, import
`curriculum`, or start the development server with `curriculum-server serve`.

- [Documentation](docs/index.md)
- [Install and run locally](docs/quickstart.md)
- [Library walkthrough](docs/library.md)
- [Python, commands, and HTTP interfaces](docs/api/README.md)
- [Software manuscript](docs/manuscript/README.md)
- [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Citation](CITATION.cff)

The source is available under the [MIT license](LICENSE).

<!-- docxology-public-standard -->
## Public-repository standard

This repository follows the docxology public-repository standard
([`docs/repository-standard.md`](docs/repository-standard.md)).

- **Documentation:** [`docs/README.md`](docs/README.md) · [`docs/documentation-index.md`](docs/documentation-index.md) · [`docs/verification.md`](docs/verification.md)
- **Guides:** [`docs/guides/getting-started.md`](docs/guides/getting-started.md) · [`docs/guides/testing.md`](docs/guides/testing.md) · [`docs/guides/manuscript-rendering.md`](docs/guides/manuscript-rendering.md) · [`docs/guides/versioning-and-releases.md`](docs/guides/versioning-and-releases.md)
- **Manuscript:** [`docs/manuscript/README.md`](docs/manuscript/README.md)
- **API reference:** [`docs/api/README.md`](docs/api/README.md)
- **Tests:** `uv run --no-sync pytest tests/ -m 'not integration and not slow' -q` (see [`tests/`](tests/) and CI under [`.github/workflows/`](.github/workflows/))
- **License:** see [`LICENSE`](LICENSE)
- **Citation:** see [`CITATION.cff`](CITATION.cff) and [`CHANGELOG.md`](CHANGELOG.md)

