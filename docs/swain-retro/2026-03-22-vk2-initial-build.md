---
title: "Retro: vk2 initial build"
artifact: RETRO-2026-03-22-vk2-initial-build
track: standing
status: Active
created: 2026-03-22
last-updated: 2026-03-22
scope: "Greenfield build of vk — Vikunja CLI and MCP server from seed doc"
period: "2026-03-22 — 2026-03-22"
linked-artifacts: []
---

# Retro: vk2 initial build

## Summary

Built the complete `vk` project — a Vikunja CLI and MCP server — from a seed document in a single autonomous session. The seed doc (`vk-cli-seed.md`) defined architecture, command surface, API notes, and acceptance criteria. The build produced 33 files (3,189 lines) across core services, three adapters, and a 24-test suite, all pushed to a private GitHub repo.

## Artifacts

| Artifact | Title | Outcome |
|----------|-------|---------|
| vk-cli-seed.md | Seed document | Consumed as input — architecture, command surface, API notes |
| cristoslc/vk2 | GitHub repo (private) | Created and pushed |

## Reflection

### What went well

- **Seed doc quality enabled autonomous build.** The seed was detailed enough (architecture diagram, command surface, API endpoint table, dependency list, project structure) that no clarification was needed. Every design decision was pre-made, allowing straight-line execution.
- **Parallel file creation.** Writing independent files (models, services, adapters) in parallel batches kept the session compact. Three rounds of writes covered the entire codebase.
- **Tests passed on first run.** All 24 tests passed immediately after `uv sync --dev`, validating that the service layer and client are correctly wired with mocked HTTP.
- **Security check was clean.** No hardcoded secrets, no leaked tokens. The `.gitignore` correctly covers `.vk-config.json`, `.env`, and other sensitive files.

### What was surprising

- **No iteration needed.** Typically a greenfield build of this scope (8 services, 3 adapters, full CLI with name resolution) requires at least one correction pass. The seed doc's specificity (exact API endpoints, auth flow, bucket model quirks) eliminated ambiguity.
- **MCP SDK compatibility.** The `mcp>=1.0` dependency resolved cleanly and the server/stdio/SSE patterns worked without version hunting.

### What would change

- **Adapter-layer tests are missing.** The test suite covers services and the HTTP client but has no CLI adapter tests (Click `CliRunner`) or MCP tool handler tests. These are the integration seams most likely to break.
- **`task move` requires `view_id` at the service layer.** The current API forces callers to resolve the view before calling `TaskService.move()`. The service could resolve this internally if given access to `ProjectService`, but that would create a service-to-service dependency. Worth revisiting when the CLI is used in anger.
- **No cache layer yet.** The seed doc describes `.vk-cache.json` for name resolution caching, but it wasn't implemented. Name resolution hits the API on every call. Fine for now, will matter at scale.

### Patterns observed

- **Seed docs as build specs.** When a seed doc includes architecture, command surface, API details, and acceptance criteria, an autonomous agent can build the full project without interactive guidance. This is the ideal input format for greenfield builds.
- **Hexagonal architecture pays off immediately.** Separating the Vikunja HTTP client from domain services from adapters meant each layer could be written and tested independently. The test suite mocks only the client layer, giving high confidence in service logic.

## Learnings captured

| Memory file | Type | Summary |
|------------|------|---------|
| feedback_retro_seed_docs.md | feedback | Seed docs with architecture + command surface + API details enable autonomous greenfield builds |
| project_retro_vk2_gaps.md | project | vk2 has no adapter tests and no cache layer — known gaps for future work |
