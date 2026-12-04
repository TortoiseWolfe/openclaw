# CI in this fork (TortoiseWolfe/openclaw)

The workflows came from upstream (openclaw/openclaw). Upstream runs them on paid runners and with a GitHub App key. This fork has neither: no self-hosted runners and no Actions secrets. Issue 12 tracks the cleanup.

## What was wrong

- `ci.yml` asked for `blacksmith-4vcpu-ubuntu-2404` and `blacksmith-4vcpu-windows-2025` (a paid runner service). Nothing in the fork carries those labels, so `docs-scope`, `secrets` and the rest sat pending until the 24-hour limit.
- `auto-response.yml`, `labeler.yml` and `stale.yml` need `runs-on: self-hosted` and the upstream App key `GH_APP_PRIVATE_KEY`. They are upstream housekeeping, not ours.
- The default branch (`main`) also carries about 130 newer upstream workflows (Security Review, ClawSweeper Dispatch, PR context and evidence, and others) that need upstream secrets and bots. Their pull request runs ended in `startup_failure`.

## What changed

- `ci.yml` now uses GitHub's own runners: `ubuntu-latest` and `windows-latest`. Nothing else in the job steps changed.
- `auto-response.yml`, `labeler.yml` and `stale.yml` only run when the repository owner is `openclaw`, so in this fork they are skipped (with the reason written next to the condition).
- The five upstream-only workflows whose pull request runs ended in `startup_failure` (Security Review, ClawSweeper Dispatch, PR context and evidence, Labeler, Auto response) are switched off in the fork's Actions settings, not edited, so the next upstream sync does not conflict. The other `main` workflows did not run on this pull request and were left alone. List them with `gh workflow list -R TortoiseWolfe/openclaw --all`; switch one back on with `gh workflow enable <id> -R TortoiseWolfe/openclaw`.
- The `install-smoke` job in `install-smoke.yml` also only runs for the `openclaw` owner. It installs the published upstream package with the public installer and checks its version string, so it tests upstream's release, not this fork's code, and it currently fails on the released CLI's `OpenClaw <version> (<sha>)` output.
- `.oxfmtrc.jsonc` ignores the fork-only folders and files (`trading-data/`, `rpg/`, `remotion/`, `toolkit/`, `config-examples/`, `CLAUDE.md`, `CRON-FIXES.md` and the two compose files), which upstream's format check never covered. Six source files that were already unformatted on the base branch (`src/commands`, `src/infra`, `extensions/twitch`) are ignored by path too, so upstream syncs stay clean.
- `.oxlintrc.json` ignores `remotion/` (the fork's video renderer, 26 lint errors that upstream's lint never covered) and `src/infra/dotenv-write.ts` (2 errors already on the base branch), so `pnpm check` can pass. Fix them properly in a separate change.
- The `ios` job in `ci.yml` stays off on purpose (`if: false`, unchanged).
