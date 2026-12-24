# Install and run locally

Install Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).
From a terminal:

```bash
git clone https://github.com/docxology/course.git
cd course
uv python install
uv sync --locked --extra dev --extra docs
uv run --no-sync curriculum-server --help
```

The repository's `.python-version` selects the default development
interpreter. The dependency lock also supports running the library and
documentation checks with `uv sync --locked --python 3.14 --extra dev --extra docs`.

Start a local API with a fresh in-memory store:

```bash
uv run --no-sync curriculum-server serve --host 127.0.0.1 --port 8000
```

In a second terminal, run `curl -fsS http://127.0.0.1:8000/health`.
The response includes a healthy status, the application version and a
timestamp. Open `http://127.0.0.1:8000/docs` to inspect the routes. Stop
the process with Ctrl+C.

## Production configuration

Set `SECRET_KEY` before starting the service with `ENVIRONMENT=production`.
The value must be at least 32 characters and must not be one of the shipped
development placeholders. Generate one with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

The application refuses to start in production when `SECRET_KEY` is unset or
weak. The bundled `docker-compose.yml` requires the same variable to be
exported (or placed in a local `.env` file) before starting the stack.

The [library walkthrough](library.md) needs no running server, database
or model service. See [architecture](architecture.md) for the distinction
between the default local stores and separately configured integrations.
