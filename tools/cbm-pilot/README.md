# XSV-362 — Codebase Memory MCP local pilot

Status: DRAFT / runtime not yet validated. Owner authorization 2026-12-13.
[Linear contract](https://linear.app/xsvlabs/issue/XSV-362/devex-codebase-memory-mcp-pilot-selthru-catalogged).
No change to the product, dependencies, CI, existing agent governance or production.

## Setup (one dedicated clean clone per repository / agent)

1. Use a disposable, access-controlled checkout containing only reviewed source files (no customer data, credentials, database snapshots, untracked or ignored data). Inspect tracked files too. Use no production environment variables; do not allow network egress beyond explicitly required agent-provider traffic. Do not mount other repositories or shared credentials. Do not use a linked worktree.
2. Download the platform archive and checksums from [immutable upstream v0.13.0](https://github.com/DeusData/codebase-memory-mcp/releases/tag/v0.13.0). Verify the archive SHA256 against the official checksums, inspect provenance and archive contents, extract to a private directory outside the clone. Record SHA256 of the extracted executable. Do not use a rolling installer, npx, plugin marketplace, or auto-update. Check for security advisories before approving execution.
3. With Python 3.11+ and Git available, from the dedicated clone root:
   ```sh
   python3 tools/cbm-pilot/configure.py --binary /absolute/path/to/codebase-memory-mcp --sha256 VERIFIED_BINARY_SHA256
   # Only after reviewing the dry run and binary:
   python3 tools/cbm-pilot/configure.py --binary /absolute/path/to/codebase-memory-mcp --sha256 VERIFIED_BINARY_SHA256 --apply
   ```
   The generator checks the executable digest, refuses dirty/ignored data or existing client config, and creates Git-ignored project configs for Claude Code and Codex. It does not execute the binary, install hooks, or modify global settings. Archive provenance and version are operator checks, not inferred from the digest. Use separate sanitized OS user/sandbox and client profiles; do not inherit an existing global CBM registration. Do not enable the UI or start a permanent daemon.
4. In the approved local CLI environment start Claude Code or Codex, review the project MCP configuration/trust prompt and verify the server/tools are listed with /mcp. Codex project configuration requires a trusted checkout; if unavailable in the actual runtime, stop rather than bypassing trust. Cloud Codex/Claude sessions are NOT assumed to share the local graph or binary.
5. Explicitly index only the current clone, confirm project/path, HEAD, coverage and freshness, then ask structural questions. Compare the returned paths/symbols to actual source. Verify the MCP process and its graph remain local; upstream documents a release-metadata update check, so block that external check and verify egress. Do not commit cache or graph artifacts. Stop on any unexpected access, paid inference, or cross-repo result.
6. Rollback: close both clients, confirm no CBM session/daemon remains, then discard the dedicated clone and its pilot-only cache per local data-retention policy. No changes to main, global configuration or live deployment.

## Pilot protocol

Use the same immutable product baseline for all tasks, same model, effort, subscription and fresh session per arm. In MCP arm use the graph first for exploration, verify source before assertions; control arm has no MCP registration. Record the exact commit, binary digest, client/model version, graph coverage, tool calls, input/cache/output token usage where exposed (including graph responses), time, correct references and misses; report missing usage metrics as unavailable, not zero. Run matched tasks in both repos and both clients, alternate arm order. No new paid API usage, scheduled jobs or recurring inference. If existing subscription allowance is insufficient, stop. Record indexing time, memory/disk cost and any recurring maintenance separately.

Suggested tasks:
- Selthru: trace snapshot-to-decision flow, locate tenant isolation and transaction boundaries, identify test coverage of decision persistence.
- Catalogged: trace webhook-to-snapshot flow, locate shop isolation and identity reconstruction, identify test coverage of variant change evidence.

Acceptance: at least 3 matched tasks per repo/client (12 pairs), median per-pair exploration token reduction >=30%, no reduction in independently scored correctness/completeness, no critical misses or additional charges. If metrics are unavailable, acceptance remains pending. Graph is never authoritative for absence of callers or runtime behavior; source, tests, exact SHA and independent review remain normative. No repeated review for non-material changes. No merge or rollout without owner acceptance.

## Validation to record

Generator: dry run creates no files, apply creates parseable ignored configs, wrong digest and dirty/ignored files refuse, existing configs remain untouched, no global changes. Use synthetic fixtures first, then actual clients in the sanitized environment. Run repository-required CI/checks and independent SHA-bound review. Product authenticated smoke is not claimed by this developer-only change; preserve all existing gates. Publish one evidence report in XSV-362.
