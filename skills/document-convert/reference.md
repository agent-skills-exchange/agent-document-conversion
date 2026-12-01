# Conversion backend contract

## Provider qualification

Select a project-owned approved service or local tool adapter. Record canonical
implementation/source, immutable revision/artifact digest, transitive engine
dependencies, licences, accepted inputs, sandbox/resource controls, output
semantics, account/data region and retention. The service and engines remain
upstream or in their owning project; this skill does not copy their implementation.

Retain every first-party client/helper, schema, test, fixture and dependency lock
needed by the selected adapter in recoverable project custody. A temporary cloud
kit path alone is not recovery proof. Missing required source/configuration,
rights, supported authentication or qualified capability blocks dependent use;
do not invent a bundled implementation or silently change processing route.

The original installation's private service settings and cloud-agent notes must
remain private and recoverable. This generic procedure provides no deployment
recipe or actual server-source backup claim. External service custody is separate
from skill source availability and from a provider's permission to process data.

## Interface responsibilities

| Interface | Required behaviour |
| --- | --- |
| convert_health | Bounded task-relevant readiness/version result; not evidence of processing permission or conversion fidelity |
| list_formats | Actual input/output pairs, selected/available engine identities, supported options and real transfer/execution limits |
| convert_file | Explicit input identity/type, target pair/options, bounded binary transport, authenticated request/result binding and validated output artifact |
| REST adapter, if selected | Documented method/path, multipart field names, authentication layers, status/error semantics and streaming/output limits; no assumption that every provider implements /v1/convert |

Formats such as Markdown, text, PDF, DOCX, PNG, JPEG, WAV or MP3 are possibilities,
not a guarantee that every pair or a particular backend is supported. Preserve
unsupported/unknown states. Do not add a dependency merely because an engine
could theoretically process the format; selected actual implementations need pins.

## Failure handling

- Connection refused can mean unavailable approved transport/service; diagnose
  within actual scope. It does not authorise starting services or changing tunnels.
- A secondary-access denial, HTML403, JSON401 or missing identity/authentication
  is a stop condition. Error bodies may contain private content; reduce diagnostics.
- An engine failure or unsupported pair is not repaired by relabelling an extension.
  Preserve the result and change only a diagnosed, supported parameter/implementation
  within approved data, cost and execution scope.
- A timeout may leave processing active. Reconcile the original request/result
  identifier before replay; do not infer completion or absence of charges.
- Reject malformed/truncated/undecodable output and unexpected active content.
  Use the installation's qualified parser/sandbox; inspection must not execute
  embedded macros or scripts. This repository supplies no such sandbox.

## Acceptance and privacy

Check output type/bytes and meaningful content, not only exit code. For documents,
sample actual pages, headings, tables, figures and text completeness; for images,
dimensions/orientation/colour/transparency as required; for audio, listen for
content and quality with appropriate duration/channel/codec checks. State what
was actually reviewed. A packaging test is not a real conversion.

Keep source originals and metadata, sensitive documents, protected credentials,
request bodies, encoded responses and provider logs out of public packages and
model context. Credential custody and privacy decisions stay with the host's
existing approved mechanisms. No secret lookup, live provider call, service
startup, upload or conversion occurs by reading these files or running package tests.
