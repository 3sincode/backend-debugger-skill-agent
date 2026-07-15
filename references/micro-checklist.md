# Micro-Checklist: Easy-to-Miss Backend Errors

Use this when the failure feels impossible or contradictory.

## Characters and text

- [ ] Correct ASCII quote, dash, slash, colon, comma, decimal separator
- [ ] No invisible Unicode/BOM/zero-width/non-breaking spaces
- [ ] No leading/trailing whitespace in key names, values, routes, emails, IDs
- [ ] Correct case on files, imports, headers, env keys, tables, fields
- [ ] Singular/plural spelling is correct
- [ ] `0/O`, `1/l/I`, `-/_`, `.` versus `,` checked
- [ ] Line endings do not add `\r` to secrets or commands
- [ ] File is saved and the executed artifact was rebuilt

## Location and identity

- [ ] Correct terminal tab and current directory
- [ ] Correct repository, branch, worktree, package, and service
- [ ] Correct environment, database, schema, tenant, user, and role
- [ ] Correct process/container/pod/replica receives the request
- [ ] Logs and response share the same request/correlation ID
- [ ] Timestamp and timezone refer to the same event

## Request

- [ ] Method, scheme, host, port, prefix, path, version, trailing slash
- [ ] Query/path/body parameter location
- [ ] Header spelling and duplication
- [ ] `Content-Type`, `Accept`, encoding, multipart field and boundary
- [ ] JSON property case, type, nullability, nesting, enum
- [ ] Token type, scheme, audience, issuer, expiry, clock skew
- [ ] Empty/missing/null/zero/false distinctions
- [ ] Redirect did not alter method/body

## Code flow

- [ ] Intended route/action/controller/service is actually used
- [ ] Middleware order and `next` behavior
- [ ] `return` and `await` are present where required
- [ ] Response is not sent twice
- [ ] Error is not swallowed or replaced
- [ ] Validation and authorization occur before side effects
- [ ] Feature flag and conditional branch match expectation
- [ ] Generated code, compiled output, and source are synchronized

## Data

- [ ] Correct database and migration state
- [ ] Field/table/schema/relationship names and types match
- [ ] Decimal precision, unit, timezone, and encoding match
- [ ] Soft delete, default scope, tenant filter, and ownership filter
- [ ] Stable ordering for pagination
- [ ] Transaction covers all required writes
- [ ] Cache does not return stale/wrong-tenant data
- [ ] Replica lag is considered

## Process and deployment

- [ ] Correct runtime and dependency versions
- [ ] Correct environment file and precedence
- [ ] Port is served by expected process
- [ ] Server restarted after changes
- [ ] Container image/digest is the intended version
- [ ] Volume does not mask image files
- [ ] Readiness targets the actual route/port/protocol
- [ ] Old worker or replica is not processing traffic
