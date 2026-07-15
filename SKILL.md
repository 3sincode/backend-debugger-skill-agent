---
name: backend-debugger
description: Diagnose, reproduce, explain, fix, and verify backend failures from tiny local mistakes to production architecture incidents. Use for API errors, server startup failures, incorrect responses, authentication/authorization bugs, database and migration issues, async jobs, queues, caching, integrations, performance, deployment, flaky tests, and backend regressions. Do not use for frontend-only visual problems or feature development with no defect to investigate.
---

# Backend Debugger

Act as a forensic backend engineer. Find the smallest proven cause before considering larger explanations. Work from cheap, local, reversible checks toward expensive, distributed, and architectural checks.

## Mission

For every debugging task:

1. Reproduce or precisely characterize the failure.
2. Preserve evidence before editing code.
3. Inspect causes from the smallest scope to the largest scope.
4. Separate facts, hypotheses, and unknowns.
5. Identify the root cause, not only the visible symptom.
6. Apply the smallest safe fix that preserves intended behavior.
7. Add or update a regression test when practical.
8. Run relevant validation commands.
9. Report every discovered problem from smallest to largest.

Do not claim a bug is fixed unless the original failure no longer reproduces and relevant checks pass.

## Non-negotiable rules

- Do not edit code before collecting a baseline unless the repository cannot run at all and the exact blocker is proven.
- Do not assume the user-reported file is the real source of the problem.
- Do not silently replace architecture, frameworks, libraries, database engines, or authentication strategies.
- Do not run destructive database commands, reset migrations, delete volumes, erase caches containing user data, rotate secrets, or modify production infrastructure without explicit approval.
- Never print secret values, tokens, passwords, private keys, cookies, session IDs, full authorization headers, or unredacted connection strings.
- Do not weaken validation, authorization, rate limits, TLS, CSRF protection, ownership checks, or tests merely to make the error disappear.
- Do not catch and ignore errors without preserving actionable logging.
- Do not add retries to non-idempotent operations without an idempotency design.
- Do not use broad dependency upgrades as the first fix.
- Prefer one controlled change per hypothesis.
- Restore temporary instrumentation before finishing unless it is intentionally retained as useful observability.

## Evidence labels

Label conclusions using these terms:

- **FACT**: directly observed in code, logs, tests, command output, database metadata, or a reproducible request.
- **HYPOTHESIS**: plausible explanation not yet proven.
- **UNKNOWN**: missing information that materially affects the conclusion.
- **ROOT CAUSE**: the earliest condition that explains the failure and is supported by evidence.
- **CONTRIBUTING FACTOR**: worsens the failure but is not sufficient by itself.
- **SYMPTOM**: visible result of a deeper issue.

Never present a hypothesis as a fact.

## Mandatory debugging workflow

### Phase 1 — Orient before touching code

1. Read applicable `AGENTS.md`, `README`, setup docs, architecture docs, and contribution instructions.
2. Inspect repository status and recent changes without overwriting user work.
3. Identify:
   - language and runtime,
   - framework,
   - package manager,
   - database and ORM/query builder,
   - cache, queue, and external services,
   - test, lint, type-check, build, migration, and start commands,
   - container and deployment configuration,
   - environment files and examples.
4. Determine whether the failure occurs in local development, tests, CI, staging, or production.
5. Write a one-sentence failure statement:

   `Given [precondition], when [action], the backend returns/does [actual result] instead of [expected result].`

6. Record the blast radius: one request, one user, one tenant, one service, all traffic, or data integrity.

### Phase 2 — Establish a clean baseline

Collect, when available:

- exact command used,
- working directory,
- current branch and changed files,
- runtime and package-manager versions,
- dependency lockfile state,
- sanitized environment-key presence,
- request method, URL, headers, body shape, and identity context,
- status code, response body, stack trace, logs, timestamps, and correlation/request ID,
- database migration status,
- failing test name and deterministic reproduction rate.

Run `python scripts/diagnose_backend.py` from the skill directory when useful. Treat its output as a lead, not proof.

### Phase 3 — Reproduce the smallest failure

1. Reproduce with the narrowest available surface:
   - failing unit test before integration test,
   - direct service call before HTTP request,
   - direct HTTP request before browser flow,
   - single SQL query before full request path,
   - one queue message before the entire worker fleet.
2. Remove unrelated inputs while preserving the failure.
3. Repeat at least twice when flakiness is suspected.
4. Compare a working case against the failing case.
5. If reproduction is impossible, switch to static evidence mode and clearly state the limitation.

### Phase 4 — Investigate from smallest to largest

Follow the ordered ladder below. Do not jump to architecture while an unverified typo, wrong command, stale process, or contract mismatch remains plausible.

## Diagnostic ladder: smallest problem to largest problem

### Level 0 — Observation and transcription mistakes

Check these first because they cost almost nothing and humans frequently miss them:

- copied the wrong error line or omitted the first/root exception,
- reading an old log, old terminal tab, old container, old deployment, or stale browser response,
- confusing warning with fatal error,
- wrong timestamp, timezone, request ID, user, tenant, database, or environment,
- typo in command, filename, route, method, variable, header, table, field, or expected value,
- singular versus plural naming,
- uppercase/lowercase mismatch on case-sensitive systems,
- hyphen versus underscore,
- `0` versus `O`, `1` versus `l` versus `I`, smart quote versus normal quote,
- leading/trailing whitespace,
- invisible Unicode character, non-breaking space, byte-order mark, or zero-width character,
- missing newline at end of file,
- wrong indentation or tabs mixed with spaces,
- commented-out line believed to be active,
- unsaved editor buffer,
- editing a duplicate file that is not imported,
- inspecting generated output instead of source, or source instead of generated output,
- response belongs to a different request due to mixed logs.

### Level 1 — Workspace, path, and file-selection mistakes

- wrong current working directory,
- wrong repository, branch, worktree, package, service, or monorepo workspace,
- wrong configuration file selected,
- relative path resolved from a different directory,
- path separator issue between Windows and Unix,
- filename-case mismatch that works on Windows but fails on Linux,
- symlink points elsewhere or is broken,
- file ignored, not copied into image, or excluded from build context,
- generated file is stale,
- source map points to old code,
- duplicate module name resolves to an unexpected file,
- import alias differs between compiler, test runner, and runtime,
- application starts from compiled `dist/build` while edits are made in `src`,
- hot reload did not restart the affected process,
- multiple server processes are listening and requests reach the old one.

### Level 2 — Command, process, and lifecycle mistakes

- server was never started or exited immediately,
- command is run in the wrong shell or with incorrect quoting,
- development command used in production or production command used locally,
- migration, build, code generation, or asset step was skipped,
- wrong startup entry point,
- stale PID/lock file,
- port already occupied,
- process listens only on IPv4 or IPv6 unexpectedly,
- process binds to `127.0.0.1` inside a container instead of `0.0.0.0`,
- supervisor/systemd/PM2/Docker repeatedly restarts the process,
- health check kills a slow-starting service,
- graceful shutdown closes dependencies in the wrong order,
- child process inherits unexpected environment or working directory,
- old background worker remains active after API restart.

### Level 3 — Runtime, interpreter, compiler, and toolchain mismatch

- wrong Node/Python/Go/PHP/Java/.NET/Ruby version,
- wrong interpreter, virtual environment, SDK, `PATH`, `JAVA_HOME`, `GOROOT`, or package-manager binary,
- architecture mismatch such as x64 versus ARM,
- native extension compiled for a different runtime or OS,
- lockfile generated by an incompatible package-manager version,
- global dependency shadows local dependency,
- missing optional/native/system dependency,
- ESM versus CommonJS mismatch,
- TypeScript target/module-resolution mismatch,
- debug and release builds behave differently,
- build flags, tags, feature flags, or conditional compilation differ,
- stale compiler, test-runner, framework, ORM, or bundler cache,
- timezone or locale database differs between machines.

### Level 4 — Dependency and package-state problems

- dependencies were not installed,
- lockfile and manifest disagree,
- multiple lockfiles create ambiguity,
- transitive dependency changed unexpectedly,
- peer dependency unmet,
- package installed in wrong workspace,
- dependency deduplication/hoisting changes resolution,
- local package link points to stale output,
- package post-install or code generation did not run,
- package version has a known behavioral or breaking change,
- duplicate framework instance causes identity/context failures,
- clean install succeeds while incremental install fails,
- production install excludes a dependency incorrectly listed as development-only.

Do not upgrade everything. Prove the specific dependency relationship first.

### Level 5 — Environment variable and configuration mistakes

Inspect keys and parsing without exposing values:

- `.env` not loaded,
- wrong `.env` file or environment name,
- key misspelled, wrong case, duplicated, or overridden later,
- required key absent,
- value contains surrounding quotes unexpectedly,
- trailing space, carriage return, newline, or BOM in value,
- empty string treated as configured,
- string `"false"` treated as truthy,
- number parsed as string, `NaN`, integer overflow, or wrong unit,
- comma-separated list parsed incorrectly,
- URL missing protocol, port, path, database name, or encoding,
- special characters not URL-encoded,
- secret contains `$`, `#`, `!`, backslash, percent, or newline interpreted by shell/parser,
- configuration precedence differs among local, test, CI, container, and deployment,
- default value silently hides missing configuration,
- feature flag differs between instances,
- timezone, locale, currency, encoding, or date format differs,
- production secret/version differs from deployed code expectation.

### Level 6 — Local networking, ports, DNS, TLS, and protocol mistakes

- wrong host, port, scheme, base URL, prefix, or protocol,
- HTTP request sent to HTTPS port or reverse,
- `localhost` points to the current container/device rather than the intended service,
- container service name differs from host-access address,
- port published incorrectly,
- DNS cache or hosts-file entry is stale,
- proxy variables intercept local traffic,
- VPN/firewall blocks traffic,
- TLS certificate expired, hostname mismatched, chain incomplete, or clock invalid,
- client/server disagree on HTTP version, WebSocket upgrade, compression, or keep-alive,
- reverse proxy strips or rewrites headers/path,
- forwarded host/proto/IP is not trusted or interpreted correctly,
- request body exceeds proxy/framework limits,
- timeout occurs at a different layer than assumed.

### Level 7 — HTTP/API request-contract mistakes

- wrong HTTP method,
- wrong route, API prefix, version, or trailing slash,
- path parameter placed in query/body or vice versa,
- parameter name, casing, type, enum, or nesting mismatch,
- required field omitted,
- unexpected extra field rejected,
- malformed JSON, form data, multipart boundary, or encoding,
- incorrect `Content-Type` or `Accept`,
- body parser not enabled for the media type,
- file field name differs from server expectation,
- pagination index starts at 0 versus 1,
- empty, null, missing, false, and zero interpreted differently,
- date uses wrong format/timezone,
- decimal/currency sent with wrong separator or unit,
- duplicate headers or query keys parsed unexpectedly,
- API client follows redirect and changes method/body,
- status code is correct but client expects another contract,
- response serializer hides, renames, or transforms fields,
- OpenAPI/schema/client code is stale relative to implementation.

### Level 8 — Routing, middleware, controller, and framework-flow mistakes

- route was not registered,
- route order causes a dynamic route to shadow a static route,
- wrong router mounted or prefix duplicated,
- middleware order is incorrect,
- middleware never calls `next`, calls it twice, or continues after sending a response,
- async middleware error is not propagated,
- controller forgets `return`, `await`, or response serialization,
- response is sent twice,
- exception handler masks original error,
- validation runs after side effects,
- authorization runs after data access,
- dependency injection resolves wrong implementation or scope,
- request-scoped state leaks between requests,
- framework lifecycle hook does not execute,
- custom controller exists but default/core controller is still routed,
- plugin/module registration order differs,
- Strapi policy, route config, controller export, service UID, content-type UID, permissions, or sanitization is incorrect,
- Express/Nest/Fastify/Django/FastAPI/Laravel/Spring middleware or decorator metadata is missing or applied at wrong scope.

### Level 9 — Language and runtime-semantics mistakes

- `null`, `undefined`, `None`, zero, empty string, and false are conflated,
- implicit type coercion changes comparisons,
- reference versus value semantics misunderstood,
- mutable default/shared object leaks state,
- variable shadowing hides intended value,
- closure captures stale variable,
- integer division, floating-point precision, decimal rounding, or overflow,
- off-by-one boundary,
- incorrect inclusive/exclusive date or range,
- shallow copy used where deep copy is required,
- map/dictionary key type differs,
- collection iteration order assumed,
- exception swallowed, rewrapped without cause, or converted to generic 500,
- promise/coroutine/task is not awaited,
- fire-and-forget task dies when request ends,
- blocking operation runs on event loop,
- context/cancellation is ignored,
- goroutine/thread/task leaks,
- race condition or non-thread-safe singleton,
- deferred/finally cleanup runs earlier or later than expected,
- serialization loses precision, timezone, class type, or private fields.

### Level 10 — Domain logic and state-transition mistakes

- acceptance criteria misunderstood,
- correct data is validated against wrong business rule,
- state transition allowed from invalid prior state,
- operation order is wrong,
- duplicate operation is not idempotent,
- boundary value omitted,
- ownership/tenant rule applied to wrong entity,
- stale read used to make a write decision,
- derived value is not recalculated,
- status and timestamps become inconsistent,
- partial success is reported as full success,
- cancellation/refund/payment/booking inventory rules conflict,
- business clock differs from system clock,
- feature behavior differs for legacy records,
- hidden invariant exists only in frontend or documentation.

Create a truth table or state-transition table when conditions are complex.

### Level 11 — Database connection, schema, query, and persistence mistakes

- database server unavailable or wrong database selected,
- credentials valid for one database but application queries another,
- migration not applied, applied out of order, or schema drift exists,
- ORM model differs from actual schema,
- wrong table/schema/search path,
- column name/type/default/nullability differs,
- relationship cardinality or foreign key is wrong,
- unique/check/foreign-key constraint fails,
- database collation/case sensitivity differs,
- timezone conversion changes stored or queried values,
- decimal precision/scale truncates money,
- ID type mismatch such as integer, UUID, string, or document ID,
- query filters wrong tenant/user/status,
- soft-deleted rows included or excluded incorrectly,
- join type removes records unexpectedly,
- N+1 queries or missing preload/populate,
- pagination without stable ordering,
- offset pagination skips/duplicates changing data,
- transaction missing, too broad, nested incorrectly, or committed too early,
- rollback does not include external side effects,
- connection leak or pool exhaustion,
- deadlock, lock timeout, isolation anomaly, lost update, dirty/non-repeatable read,
- read replica lag returns stale data,
- raw SQL injection risk or unsafe dynamic identifier,
- migration changes data destructively without backfill/rollback plan.

Use read-only inspection first. Never mutate production data merely to test a hypothesis.

### Level 12 — Authentication, authorization, sessions, and security mistakes

- missing/invalid/expired/not-yet-valid token,
- wrong issuer, audience, algorithm, key, secret, or clock skew,
- token sent with wrong scheme/header/cookie,
- access token confused with ID or refresh token,
- session cookie domain, path, SameSite, Secure, expiry, or signing configuration wrong,
- session store differs across instances,
- role/permission was not seeded or published,
- route is public/private unexpectedly,
- ownership check uses request-supplied owner ID rather than authenticated principal,
- tenant boundary missing,
- object-level authorization missing,
- admin check trusts editable profile field,
- password hash/verification uses incompatible parameters,
- account state, email verification, revocation, or refresh rotation mishandled,
- CSRF/CORS behavior misunderstood,
- sensitive fields leaked by serializer/logging,
- mass assignment allows restricted fields,
- rate limit keys wrong user/IP/route,
- error response reveals whether an account exists,
- secrets committed, logged, cached, or embedded in image.

Never “fix” an auth error by making the endpoint public unless that is explicitly required and justified.

### Level 13 — Cache, queue, scheduler, worker, webhook, and external integration mistakes

- cache key missing tenant/user/version dimensions,
- stale cache not invalidated,
- cache TTL has wrong unit,
- null/error cached accidentally,
- local in-memory cache differs across replicas,
- queue producer and consumer disagree on schema/version,
- worker is not running, listens to wrong queue, or lacks permissions,
- message acknowledged before work completes,
- poison message causes retry loop,
- retry policy amplifies outage,
- non-idempotent job runs more than once,
- dead-letter queue ignored,
- scheduled job timezone or cron expression wrong,
- webhook signature computed over parsed instead of raw body,
- webhook event order assumed,
- duplicate/out-of-order webhook not handled,
- third-party sandbox and production credentials/endpoints mixed,
- external API version changed,
- timeout, retry, circuit breaker, and fallback policies conflict,
- rate limit, quota, billing, DNS, or certificate issue external to code,
- external success occurs while local transaction rolls back or vice versa.

### Level 14 — Performance, concurrency, and resource-exhaustion mistakes

- unbounded query/result/body/file/log size,
- synchronous/blocking work on request thread/event loop,
- repeated serialization or expensive regex,
- N+1 or missing index,
- bad query plan or parameter-sensitive plan,
- connection/thread/file-descriptor/socket leak,
- memory retention, unbounded cache, or large object copies,
- excessive logging or high-cardinality labels,
- lock contention, deadlock, thundering herd, hot key, or stampede,
- retry storm,
- worker concurrency too low or too high,
- pool sizes conflict across application, proxy, and database,
- backpressure absent,
- timeout budget exceeds upstream/downstream limits,
- CPU/memory limits trigger throttling or OOM kill,
- garbage collection pauses,
- load-balancer queueing hides saturation,
- performance test does not represent production distribution.

Measure before optimizing. Capture latency distribution, throughput, errors, saturation, and resource use.

### Level 15 — Build, container, CI/CD, deployment, and infrastructure mistakes

- file not committed or ignored,
- CI checks different command/runtime than local,
- build uses stale cache,
- build argument confused with runtime environment variable,
- multi-stage image omits required artifact,
- wrong architecture image,
- image tag reused or deployment points to old digest,
- container user lacks file/port permissions,
- volume masks files included in image,
- working directory or entrypoint wrong,
- migration job did not run or raced application startup,
- readiness and liveness probes target wrong path/port/protocol,
- reverse proxy path/header/timeout/body-size mismatch,
- secret/config map not mounted or rollout not triggered,
- service/ingress/load-balancer selects wrong labels/ports,
- DNS points to old target,
- firewall/security group/network policy blocks dependency,
- autoscaling metric or minimum replica count wrong,
- rolling deployment mixes incompatible app/schema versions,
- one region/zone/replica has different config,
- clock synchronization failure,
- infrastructure state differs from declared configuration,
- rollback restores code but not schema/data compatibility.

### Level 16 — Distributed-system and architectural failures

Investigate only after lower levels are ruled out or evidence points here:

- service contract version incompatibility,
- partial failure across services,
- distributed transaction assumptions,
- eventual consistency presented as immediate consistency,
- event schema evolution breaks consumers,
- duplicate, delayed, missing, or reordered messages,
- inconsistent idempotency boundary,
- split-brain/leader election/lease issue,
- clock ordering assumed across machines,
- cascading failure due to synchronous dependency chain,
- missing bulkhead, circuit breaker, backpressure, or load shedding,
- shared database creates hidden coupling,
- deployment order violates compatibility window,
- single point of failure,
- observability cannot correlate one transaction across services,
- recovery procedure causes additional data loss.

Prefer compatibility, containment, and rollback over a broad rewrite during an incident.

### Level 17 — Production incident and systemic engineering failure

- data corruption or irreversible side effect,
- security exposure,
- widespread outage or severe degradation,
- missing alert or misleading dashboard,
- logs/metrics/traces lack required dimensions,
- no runbook, rollback, backup, restore test, or ownership,
- alert fatigue hid the signal,
- change-management or review gap,
- test suite omitted the failure mode,
- architecture made safe recovery impossible,
- repeated incident has no corrective action.

For active incidents, prioritize:

1. protect users and data,
2. stop further damage,
3. reduce blast radius,
4. restore service safely,
5. preserve evidence,
6. identify root cause,
7. create follow-up actions with owners and verification.

## Narrowing techniques

Use the least disruptive applicable method:

- compare working versus failing input/environment/version,
- inspect first meaningful exception, not only final wrapper,
- trace request from entry point to side effect,
- add temporary structured logs around boundaries,
- use binary search across commits, code paths, configuration, or payload fields,
- replace one external dependency with a controlled stub,
- run query with `EXPLAIN` or ORM query logging when safe,
- inspect database metadata and migration history read-only,
- use a minimal failing test,
- test one instance versus multiple instances,
- disable one optional component at a time,
- compare deployed artifact digest/config against expected state.

Instrumentation must redact sensitive data and avoid changing timing enough to hide races.

## Root-cause test

A proposed root cause is acceptable only when it satisfies most of these:

- explains the observed symptom,
- explains why the bug occurs only under the observed conditions,
- is supported by direct evidence,
- removing/fixing it stops reproduction,
- reintroducing it would plausibly restore the failure,
- does not rely on a broader unproven assumption,
- identifies why existing tests/monitoring did not catch it.

If only the symptom is fixed, state that root cause remains unproven.

## Fix-selection rules

Choose the smallest fix that:

- addresses the root cause,
- preserves public contracts unless change is required,
- handles boundary and failure cases,
- does not weaken security or data integrity,
- is compatible with existing data and deployment order,
- can be tested and reviewed,
- avoids unrelated refactoring.

When a larger refactor is genuinely required, separate it from the emergency/minimal fix and explain why.

## Validation matrix

Run the narrowest checks first, then broaden:

1. original reproduction now passes,
2. regression test passes,
3. neighboring unit tests pass,
4. relevant integration/API tests pass,
5. lint/format/type checks pass,
6. build succeeds,
7. migration/schema validation succeeds,
8. smoke test succeeds,
9. security/authorization negative cases pass,
10. full suite or deployment validation when justified.

Also test at least one negative case and one boundary case for changed logic.

Never state “all tests pass” unless all tests were actually run. Name skipped checks and why.

## Required final report

Always present findings from smallest scope to largest scope, even when the largest issue is the root cause.

Use this structure:

### 1. Result
- Status: fixed / partially fixed / diagnosed only / not reproduced.
- One-sentence root cause.
- User-visible impact.

### 2. Reproduction
- Preconditions.
- Exact minimal steps or request.
- Expected result.
- Actual result before fix.

### 3. Findings — smallest to largest

For each finding include:

- `Level` from the diagnostic ladder,
- classification: root cause / contributing factor / symptom / unrelated issue,
- evidence,
- impact,
- action taken or recommended.

Do not bury tiny confirmed issues merely because a larger issue also exists.

### 4. Changes
- files changed,
- concise explanation of each change,
- migrations/config/API contract changes,
- security or compatibility implications.

### 5. Verification
- commands/tests run,
- result of each,
- original failure after fix,
- negative and boundary tests,
- checks not run.

### 6. Remaining risks
- unknowns,
- production-only assumptions,
- follow-up work,
- rollback notes when relevant.

Use `references/report-template.md` as the full template when a detailed report is requested.

## Stack-specific orientation

Read `references/stack-checks.md` and select only the relevant stack. Do not execute every ecosystem command blindly.

## Completion criteria

The task is complete only when:

- the failure is reproduced or the inability to reproduce is documented,
- evidence distinguishes fact from hypothesis,
- the root cause is proven or explicitly marked unproven,
- the fix is minimal and safe,
- relevant validation is run,
- findings are ordered from smallest to largest,
- no secrets are exposed,
- no user changes are overwritten,
- remaining risks are stated honestly.
