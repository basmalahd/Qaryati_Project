# Engineering decisions register

The course specification leaves internal engineering choices to the team. This table lists each one, what we chose, and where the reasoning lives. Items marked **Planned** are not done yet and have an owner.

| Decision area | What we chose | Reasoning / where |
|---|---|---|
| Technology stack | FastAPI, SQLAlchemy 2.0 (sync), Alembic, PostgreSQL 16, Docker | ADR-001 |
| Architecture | Layered modular monolith: API -> Services -> Repositories -> Models; external systems behind ports | `docs/architecture.md`, ADR-001 |
| Module boundaries | One router, service and repository per concern; one generic child service for village-owned content | ADR-008, developer guide |
| DTOs, validation, mapping | Pydantic schemas per resource (request/response separate from ORM models); validation at the edge, business rules in services | `app/schemas`, developer guide |
| Error responses | One unified error shape with `traceId`; typed `AppError` subclasses translated by global handlers | ADR-003 |
| Transactions | One public service method = one transaction; the service commits once, so a change and its audit entry are atomic | ADR-004 |
| Data conflicts / provenance | Conflicting population values are kept (not overwritten); mandatory source; verification workflow | ADR-005 |
| Audit trail | Single `audit_logs` table with before/after JSON, written in the same transaction | ADR-004 |
| Names and geography | Alternative names and nearby places as separate tables | ADR-007 |
| External API | Geocoding behind a port with timeout, retries, throttling to the provider limit, TTL cache and graceful failure | ADR-006 |
| Authentication / authorization | JWT access (15 min) + refresh (7 days), Argon2id hashing, four roles via `require_roles` | ADR-002 |
| Raw SQL | Two native-SQL cases, both read-only and fully parameterised: villages-by-governorate aggregation (`village_repository.count_by_governorate`) and latest population per village using a window function (`population_repository.latest_per_village`); ORM everywhere else | `app/repositories` |
| Testing | Unit tests with fakes (no DB/network) + integration tests over HTTP; coverage gate 90% | ADR-009, `docs/testing-strategy.md` |
| Git workflow | Feature branches, PRs, reviewer rotation, focused commits | `CONTRIBUTING.md` |
| Configuration | `pydantic-settings` from environment/`.env`; secrets never committed; JWT secret must be 32+ chars | `.env.example` |
| Rate limiting (API) | Per-IP sliding window in memory (login 5/min, register 3/min, general 120/min), HTTP 429 with `Retry-After`; per process, so a shared store such as Redis is needed for exact limits with several workers | ADR-010, ADR-012 |
| Structured logging | Structured logging implemented | ADR-011 |
| CORS, environment configs, CI, Docker production setup | Implemented: secure CORS, environment configuration, GitHub Actions CI, and production Docker setup | PRs #14, #16, #18 |
| Database indexing | No search index added: `EXPLAIN ANALYZE` showed the database takes about 2 % of the request time, so a `pg_trgm` index could not remove the measured latency. The bottleneck was a single uvicorn process, fixed with 4 workers | ADR-012, `docs/performance.md` |
| Caching | **Cached:** geocoding responses (24 h for hits, 1 h for empty results; failures never cached), because the provider is slow, rate-limited and its data rarely changes. **Not cached:** village, population and content reads, which must show edits and verification status immediately; caching them would need invalidation tied to the audit log and verification workflow, for no measured gain. Caches are per process | ADR-006, ADR-012 |
| Load testing and performance report | Implemented: k6 load tests, benchmark results and local production validation report | PRs #19, #22, `docs/performance.md` |
