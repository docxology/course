# Getting started

Python toolkit for organizing learning materials, scoring assessments, recording learning events, and generating package documentation, with typed models and service classes usable independently of the FastAPI development server.

## Setup and checks

```bash
uv sync --locked --extra dev
uv run --no-sync pytest tests/ -m 'not integration and not slow' -q
```

- Documentation map: [Documentation overview](../index.md)
- Verification commands: [../verification.md](../verification.md)
- Standard contract: [../repository-standard.md](../repository-standard.md)
- Manuscript: [../manuscript/README.md](../manuscript/README.md)
