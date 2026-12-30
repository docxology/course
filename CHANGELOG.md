# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
New development uses calendar versions.

## [Unreleased]

### Fixed

- Reject answer changes and repeat submissions after an attempt closes. Enforce
  positive minute limits from the start of each timed attempt. Grade only
  submitted attempts and award zero for omitted or non-string coding answers (#50).
- Replace the full tag list on updates and apply visibility, status and author
  filters before paging content searches (#51, #52).
- Align manuscript links with the current numbered sources (#53).
- Record UTC progress updates, first access and attempts per learner and item (#54).

### Security hardening (#34–#39)

- Restrict public registration to student accounts and require `USER_CREATE`
  for privileged role assignment.
- Require authentication and content permissions on content mutations.
- Reject default or short JWT signing keys in production and require
  `SECRET_KEY` in the bundled Compose stack.
- Accept passwords and refresh tokens only in JSON request bodies.
- Remove the unreachable `content_id_path` parameter from content update and
  status routes.
- Require authentication for assessment reads and hide answer explanations
  from users without `ASSESSMENT_GRADE`.

### CI and service contract repairs (#12)

- Align Flake8 with Black, replace wildcard exports, and repair strict source typing.
- Make documentation fallbacks structured, cache analyses across instances, serialize
  concurrent snapshots, publish cache entries atomically, index AST symbols, and
  preserve distinct Markdown exports.
- Restore AI, communication, learning, search, database, and API service contracts;
  repair async and registered-entity fixtures without skipping tests.
- Use signed, expiring PyJWT tokens with separate access/refresh validation and
  salted PBKDF2 password verification.
  Legacy placeholder tokens and plaintext-style password records are rejected.
- Build CI and Docker from the shared lock, validate each matrix interpreter,
  enforce dependency auditing, build strict MkDocs, and execute all performance tests.


### Added

- Comprehensive test suite with 663+ tests across 33 test files
- GitHub Actions CI/CD pipeline with automated testing and security scanning
- Docker containerization with multi-service setup (PostgreSQL, MongoDB, Redis, Elasticsearch)
- Documentation generation system with LLM-enhanced analysis
- Modular architecture with 15+ specialized services
- Educational metadata standards (Dublin Core, LRMI, xAPI)
- Multi-format content rendering (HTML, PDF, Markdown, SCORM)
- Learning analytics and progress tracking
- Accessibility features (WCAG 2.1 compliance)
- Mobile and offline learning capabilities
- AI-powered content creation and analysis
- Research tools with citation management
- Communication and collaboration features
- Search and discovery functionality
- Integration capabilities (LMS, external APIs)

### Changed

- Migrated from setup.py to pyproject.toml as single source of truth
- Improved test organization with proper markers and fixtures
- Enhanced error handling and validation throughout
- Updated dependencies to latest stable versions
- Improved code quality with type hints and linting
- Refreshed pinned dependencies, GitHub Actions versions and Docker/Elasticsearch images
- Replaced archived `actions/create-release` / `actions/upload-release-asset` with `softprops/action-gh-release`
- Corrected repository URLs, branch workflow, Python version claims and contacts in README, CONTRIBUTING and CODE_OF_CONDUCT
- Replaced deprecated `datetime.utcnow()` examples in module guides with `datetime.now(timezone.utc)`

### Removed

- `PyPDF2` dependency (unused and superseded upstream by `pypdf`)
- Undeclared `pydantic-to-markdown` pin that made `pip install -r requirements.txt` unresolvable
- `alembic` (no migration environment or configuration exists in this repository)
- Stray nested `uv` project under `src/` (`src/pyproject.toml`, `src/uv.lock`, `src/main.py`, `src/.python-version`)
- Superseded `CRITICAL_FIXES_NEEDED.md` (every listed fix is recorded in the [fixes report](docs/archive/reviews/FIXES_APPLIED.md))
- Stale `*.py.backup` copies of test files

### Fixed

- Import errors blocking test execution
- Duplicate fixture definitions across test files
- Missing dependency declarations
- Inconsistent test patterns and assertions

## [2026.12.29] (planned)

### Changed

- Align the application default, package, citation and manuscript with the planned calendar version. Generate the API index version from project metadata.

## [0.1.0] - 2025-01-01

### Added

- Initial release of Curriculum Repository System
- Core content management functionality
- Basic user authentication and authorization
- Assessment creation and grading
- Learning analytics tracking
- Documentation generation framework

### Known Issues

- Some external dependencies may require manual installation
- Docker configuration may need customization for production use
- Performance optimizations needed for large-scale deployments

---

## Contributing

When contributing to this project, please update the changelog with your changes. Follow the format above and categorize changes appropriately.

For more information on contributing, see [CONTRIBUTING.md](CONTRIBUTING.md).

