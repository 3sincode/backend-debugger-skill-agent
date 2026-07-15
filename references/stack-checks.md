# Stack-Specific Backend Checks

Use only the section matching the detected repository. First read repository-specific commands from `AGENTS.md`, `README`, package scripts, Makefile, task runner, and CI configuration. Repository commands override generic examples below.

## Universal discovery

Look for:

- `package.json`, lockfiles, `tsconfig.json`
- `pyproject.toml`, `requirements*.txt`, `Pipfile`, `poetry.lock`
- `go.mod`, `go.sum`
- `composer.json`, `composer.lock`
- `pom.xml`, `build.gradle*`, Maven wrapper, Gradle wrapper
- `.csproj`, `.sln`, `global.json`
- `Gemfile`, `Gemfile.lock`
- `Dockerfile*`, `compose*.yml`, Kubernetes/Helm/Terraform files
- ORM migrations and schema files
- `.env.example`, configuration schemas, secret manifests

## Node.js / TypeScript

Check:

- `node --version` and package-manager version,
- package-manager chosen by lockfile and `packageManager` field,
- scripts in `package.json`,
- ESM/CommonJS mode (`type`, file extensions, compiler config),
- generated `dist/build` freshness,
- `NODE_ENV` and environment-loader order,
- unhandled promises, missing `await`, event-loop blocking,
- duplicate package versions and workspace resolution.

Typical commands, only when supported by the repository:

```bash
npm run
npm test
npm run lint
npm run typecheck
npm run build
```

Use the repository's package manager; do not replace it casually.

## Strapi

Check:

- exact Strapi major version,
- content-type UID and schema location,
- route prefix and custom-route load order,
- controller/service export shape,
- whether a custom controller is actually referenced,
- permissions for Public and Authenticated roles,
- policies and middlewares,
- sanitization and output transformation,
- `populate` behavior and relationship ownership,
- Draft & Publish state,
- generated types/build cache,
- migration/schema state and database compatibility,
- admin build versus backend runtime,
- environment-specific database config.

Common tiny Strapi failures:

- route filename/order prevents intended custom route from matching,
- singular/plural API IDs differ,
- code edits default controller while route uses custom action or vice versa,
- action name does not match route handler,
- endpoint exists but role permission is disabled,
- field is private or omitted by sanitization,
- relation receives wrong document/entity identifier for the installed version,
- content is draft and therefore absent from published queries.

## Express / Fastify / NestJS

Check:

- router/module registration,
- route ordering and prefixes,
- body-parser/content-type limits,
- middleware/guard/interceptor/filter order,
- dependency-injection token and provider scope,
- validation transform/coercion settings,
- exception filter masking root error,
- request-scoped versus singleton state.

## Python / Django / Flask / FastAPI

Check:

- `python --version` and the active virtual environment,
- executable used by server versus test runner,
- installed package location,
- settings module and environment-loader order,
- sync code inside async endpoints,
- missing `await`, background task lifetime, dependency scope,
- migration state,
- Django app and URL registration,
- serializer/Pydantic schema coercion and version differences,
- WSGI versus ASGI configuration.

Typical commands, only when applicable:

```bash
python -m pytest
python -m compileall .
python manage.py check
python manage.py showmigrations
python manage.py test
```

## Go

Check:

- `go version`, `go env`, module/workspace selection,
- build tags and OS/architecture constraints,
- ignored errors,
- nil pointers and zero values,
- context cancellation and deadlines,
- goroutine leaks and races,
- handler registration and method/path matching,
- JSON tags and omitted zero values,
- database transaction and row/resource closing.

Typical commands:

```bash
go test ./...
go test -race ./...
go vet ./...
go build ./...
```

Run race detection when concurrency is relevant and the environment supports it.

## PHP / Laravel / Symfony / plain PHP

Check:

- CLI PHP version versus web-server PHP version,
- required extensions,
- Composer autoload freshness,
- `.env` and configuration cache,
- web-server document root and rewrite rules,
- file permissions,
- route cache and middleware,
- PHP-FPM versus Apache module configuration,
- session storage and cookie settings,
- database PDO driver and charset.

Typical commands, when applicable:

```bash
php -v
composer validate
composer dump-autoload
php artisan about
php artisan route:list
php artisan test
```

Do not clear production caches without understanding the effect.

## Java / Spring

Check:

- JDK selected by shell, IDE, build tool, and runtime,
- active Spring profile,
- dependency convergence,
- component scanning and bean ambiguity,
- transaction proxy boundaries,
- lazy loading outside transaction,
- Jackson serialization/deserialization,
- configuration-property binding,
- database migration tool state.

Use project wrappers when present:

```bash
./mvnw test
./gradlew test
```

## .NET

Check:

- SDK from `global.json`,
- environment name and configuration provider order,
- dependency injection lifetime,
- middleware order,
- model binding and JSON settings,
- EF Core migration/schema state,
- async calls and cancellation tokens,
- publish output versus source.

Typical commands:

```bash
dotnet --info
dotnet restore
dotnet build
dotnet test
```

## Database-focused commands

Prefer application-provided migration/status commands. For direct database inspection:

- use read-only credentials when possible,
- inspect schema, indexes, constraints, active connections, locks, and query plans,
- redact data,
- do not modify production rows to test,
- do not reset or recreate databases without explicit approval and backup.

## Containers

Check:

- build context and ignored files,
- image digest and architecture,
- workdir/entrypoint/cmd,
- environment and secret mounting,
- network/service names,
- host/container ports,
- bind address,
- volume masking,
- health checks,
- user/file permissions,
- multi-stage copied artifacts,
- restart count and exit code.

## CI/CD

Compare local and CI for:

- runtime versions,
- environment variables,
- install flags,
- lockfile enforcement,
- working directory,
- services and health waits,
- test sharding/order,
- caches,
- timezone/locale,
- permissions,
- generated artifacts,
- deployment image digest and configuration revision.
