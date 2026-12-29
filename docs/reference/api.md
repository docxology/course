# API reference

Follow the [quickstart](../quickstart.md) to run the local FastAPI
application. Its `/docs` and `/redoc` pages derive from the same
`/openapi.json` document as client generators. Use that schema for
operation methods, path and query parameters, request bodies, and response
schemas. The schema describes the routes registered by this application.

| Route group | Responsibility |
| --- | --- |
| `GET /health` | Returns `status`, `service`, `version`, `environment`, and the server timestamp. |
| `/api/v1/content` | Content records, listing, status, hierarchy and rendering. |
| `/api/v1/users` | User records, roles, login and token refresh. |
| `/api/v1/assessments` | Assessment definitions, questions, attempts and results. |
| `/api/v1/analytics` | Learning events, sessions and aggregate views. |

## Content queries and updates

`GET /api/v1/content/` combines `search` with `status` and `author_id`.
It checks visibility before computing `total` and `total_pages`, then returns
the requested one-based `page` and `page_size` (1 to 100). A page beyond
the last match has an empty `items` list and retains the filtered total.

In `PUT /api/v1/content/{content_id}`, provide `tags` to replace the entire
list. An empty list clears it. Omit `tags` or send `null` to keep the current list.

## Assessment attempts

Each new submission counts toward `attempts_allowed`. An optional `time_limit`
is a positive number of minutes measured from `started_at`. Omit it for an
untimed attempt. Once submitted or out of time, attempts reject both `POST`
operations at `/api/v1/assessments/submissions/{submission_id}/answers` and
`/api/v1/assessments/submissions/{submission_id}/submit` with HTTP 409.
Existing answers and scores stay unchanged. Automatic grading awards zero
points for an unanswered coding question or a coding answer other than a string.

The checkout's default configuration is for local development. Route
contracts and service permissions are tracked in the application source
and its tests. API availability alone provides no guarantee of durable
storage or deployment readiness.

See [architecture](../architecture.md) for where each route's state
lives and the [library walkthrough](../library.md) for a server-free
example.
