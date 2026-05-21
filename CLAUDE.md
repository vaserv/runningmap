# Project AI Playbook

This is the thin project entrypoint for Claude, Codex, and other coding agents.

## Shared AI Assets Location

```
$AI = ~/.agents/
```

All `$AI` references below resolve to this path.
Update this single line if the shared assets are moved.

Generic reusable assets live at `$AI`:

```text
$AI/agents/
$AI/skills/
$AI/standards/
```

Project-specific rules live in `docs/`.

## Required Reading

Before planning or implementing non-trivial work, read all files in `docs/`.

This folder contains all project-specific documentation — architecture, domain rules, coding standards, testing strategy, security specs, and decision history. Every file is relevant. Do not skip files because their name seems unrelated to the current task.

Use generic standards from:

- `$AI/standards/clean-architecture.md`
- `$AI/standards/code-quality.md`
- `$AI/standards/testing.md`
- `$AI/standards/documentation.md`
- `$AI/standards/security.md`
- `$AI/standards/time-and-timezones.md`

Use reusable workflows from `$AI/skills/`.
Use role guidance from `$AI/agents/`.

## Project Summary

A running route planner that lets users search for a location on an OpenStreetMap-based map and generate running routes of a specified distance as either an out-and-back or a loop. Includes an elevation profile chart showing ascent/descent along the generated route.

Current stack:

- **Backend**: Python / FastAPI serving static frontend and API (runs in Docker container)
- **Frontend**: Vanilla HTML/JS with Leaflet (OpenStreetMap), OSRM routing, Open-Elevation API
- **Database**: SQLite (local), abstracted for future multi-DB support
- **Testing**: Playwright (browser-based e2e, regression + functional)
- **Deployment**: Generic Docker / Docker Compose containers (cloud-agnostic)

Core features:

- Location search (Nominatim geocoding)
- Current location via browser geolocation
- Route generation (out-and-back or loop) at a target distance (km or miles)
- Route snapped to real paths via OSRM
- Elevation profile graph with gain/loss summary
- Optional user authentication (JWT + password-based login)
- Pre-cached amenity search (toilets, shops, water)


## Non-Negotiable Project Rules
- Always ask clarifying questions when the instructions are ambiguous, or when multipe implementation options are available
- Preserve clean architecture and strict layering.
- Provider-specific logic stays in infrastructure/provider adapters.
- Frontend renders backend-calculated product truth; it does not compute canonical metrics.
- Persisted timestamps are timezone-aware UTC.
- Calendar date logic uses the configured application timezone.
- Tests are required for meaningful behavior changes.
- Do not commit or push unless the user explicitly asks.



## Documentation Rule

When making structural or architectural changes, update the relevant files in `docs/`.

Keep `docs/` accurate and current. If behavior, architecture, or decisions change, the corresponding documentation must reflect it.

## Definition Of Done

A task is complete only if:

- architecture boundaries are respected
- code is readable and maintainable
- relevant tests are added/updated and pass
- security impact is considered
- docs are updated when needed
- remaining risks are clearly stated
