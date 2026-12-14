# Changelog

## Unreleased — review fixes (December 2026)

### Security
- Placeholder `SECRET_KEY` values, including the one in `backend/.env.example`, are rejected in production.
- Deactivated users can no longer log in or use old tokens.
- Passwords must be 8–72 bytes; names cannot be blank; emails are case-insensitive.

### Fixed
- Unknown crops return 422 instead of being scored as rice.
- Impossible climate inputs (negative rain, humidity over 100 %, ...) return 422.
- Farm updates can clear optional fields; blank farm names are rejected.
- PostgreSQL URLs no longer receive the SQLite-only `check_same_thread` option.
- SQLite enforces foreign keys, so `ON DELETE CASCADE` works.
- NASA POWER outages are reported as 502 by the risk and advisory endpoints.
- JWT payloads are decoded as base64url in the frontend.
- Every frontend service uses the same backend URL setting.

### Added
- `/api/auth/token` OAuth2 form login for Swagger.
- `HEAD /` and `HEAD /health`; `CORS_ORIGINS`, `NASA_TIMEOUT_SECONDS`, `NASA_CACHE_SECONDS` settings.
- One retry and a one-hour cache for NASA POWER requests; one-year range limit.
- `note` in rank-crops when an ML request fell back to the rules.
- Farm CRUD and ownership tests and more; 111 tests in total.
- GitHub Actions for backend and frontend, backend Dockerfile, vendor chunk splitting.
