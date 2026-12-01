# Agent document conversion

An optional [document-convert](skills/document-convert/SKILL.md) skill for using
an explicitly approved conversion backend through MCP or a thin REST interface.
It covers capability discovery, data/credential boundaries, bounded transfers,
error handling and actual output acceptance. It is not a conversion service,
ConvertX installation, parser sandbox or credential broker.

Install the complete repository at an immutable commit. Procedure and synthetic
contract examples are bundled; private service/account settings, implementation,
credentials and customer documents are not. No upstream skill or conversion
engine is copied. Selected backends/engines need their own canonical immutable
source/artifact identities, licences and qualification before use.

Reading guidance requires no network or credentials. Python3.11+ standard library
runs offline packaging/contract tests:
`python3 -I -m unittest discover -s tests -v`.
Tests do not deploy a service, convert real content, qualify a backend, prove
privacy/retention guarantees or establish headless runtime support.

GPL-3.0-only. Assisted-by: Briar.
