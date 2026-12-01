---
name: document-convert
description: Use an approved conversion API or MCP backend with explicit capabilities, private data boundaries and verified document or media outputs.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Document and media conversion

Use for an explicitly requested conversion/ingest task, not ongoing service
monitoring or arbitrary uploads. This skill provides no backend, engine or
credentials. Read the [backend contract](reference.md) before selecting a route.
The [project contract](project-contract.json) records required provider evidence
and bundled references separately from marketplace dependency declarations.

## Select the approved route

1. Identify input file identity/classification, requested output format, quality
   requirements and permitted processing destination. Personal/confidential data
   needs the host's relevant privacy review before upload; an authenticated or
   local-network service is not automatically an approved data processor.
2. Resolve only the project-approved backend/tool and protected credential route.
   Prefer its actual supported MCP interface when appropriate; a REST multipart
   interface can avoid base64/context overhead for larger binaries. Neither route
   permits different recipients, broader credentials or a new endpoint by default.
3. Use a task-relevant readiness/capability check, such as `convert_health` and
   `list_formats`, once when needed. Discover actual supported input/output pairs,
   engine options, sizes and execution limits rather than assuming any pair of
   advertised extensions works. Missing capability means unsupported, not guessed.
4. Bind exact backend identity/version, selected engine/dependency lock, input
   hash and intended output path. Private host addresses, tokens, tunnels and
   deployment details belong to the owning installation, not public skill text.

## Convert and verify

- `convert_file` may use base64 for appropriately bounded payloads; enforce the
  backend's real request/response limits and account for encoding expansion.
  Keep document bodies and encoded binaries out of the model context/logs.
- REST `/v1/convert`, if implemented by the qualified adapter, uses the declared
  authenticated multipart contract. Inject credentials through approved protected
  plumbing, never a secret-file shell recipe, chat text or printed header.
- Missing bearer/secondary access authentication, denial or an identity mismatch
  stops the operation. Do not weaken authentication, scrape UI cookies, export
  refresh tokens or substitute a browser/another provider as an automatic fallback.
- Keep output separate from originals; no overwrite without actual scope.
  Record request/result identifiers and reconcile uncertain completion before
  retrying. An unsupported pair or engine error needs a concrete correction and
  any new destination/data authority, not blind retries.
- Validate actual returned bytes, type, decodeability, completeness and relevant
  content/visual/audio fidelity. A 200 response or filename extension is not proof
  of a usable conversion. Preserve original inputs and state limits: tables,
  fonts, embedded media, page breaks or transcripts can degrade by engine/format.
- Return a concise result and actual artifact path, with failures or unverified
  properties explicit. Verify deletion/retention only through the supported route
  and actual scope; never promise a remote service discards data from its name.

The [synthetic capability example](examples/capabilities.json) is a schema
illustration, not a real provider, endpoint, implementation or qualification.
Installing this skill neither starts a tunnel/service nor grants processing,
publication, account access or operations authority.
