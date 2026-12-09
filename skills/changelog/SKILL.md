---
name: changelog
description: Write, update, review or release a CHANGELOG.md that strictly follows Keep a Changelog 1.0.0 (keepachangelog.com/en/1.0.0) and Semantic Versioning 2.0.0 (semver.org). Use whenever the user asks to create a changelog, add changelog entries, write release notes into CHANGELOG.md, cut or tag a release, choose the next version number (major/minor/patch, pre-release such as -alpha.1/-rc.1), mark a release as yanked, or check that an existing changelog or version string is compliant. Also for questions about the two specs (change types Added/Changed/Deprecated/Removed/Fixed/Security, the Unreleased section, ISO dates, SemVer precedence, 0.y.z, deprecations). Not for git commit messages or for generating a changelog from git log (the spec rejects that).
---

# Changelog: Keep a Changelog 1.0.0 + Semantic Versioning 2.0.0

Every rule below comes from the two specs, copied in `docs/`:

- `docs/keepachangelog-1.0.0.md`: the full 1.0.0 page, with the example changelog shown on it.
- `docs/semver-2.0.0.md`: the full SemVer 2.0.0 spec, BNF grammar, regexes and FAQ (verbatim).
- `scripts/changelog.py`: checker, version proposer and release helper (Python 3, standard library only).

When a rule is in doubt, **read the spec file, quote it, and don't guess**. Cite rules as "KaC <section>" or "SemVer <item>".

## Procedure (follow every step)

### 1. Read before writing
- Open the existing `CHANGELOG.md` (repository root). If there is none, create it from the template below. Never call the file `HISTORY`, `NEWS` or `RELEASES` (KaC FAQ).
- Run `python3 <skill>/scripts/changelog.py check CHANGELOG.md` and note any problems that are already there. Fix them only if the user asks, and tell them about the rest.
- Find the project's **public API** (SemVer 1): the CLI, library interface, file formats, config keys, or whatever users depend on. Every versioning decision is measured against it.

### 2. Collect the notable changes, not the commits
Use `git log` / diffs only as **raw material**. KaC "Commit log diffs" calls them noise: merge commits, commits with obscure titles, documentation changes. For each change ask: *would a user of this software care?* If yes, write **one entry per noteworthy difference**, merging related commits. Leave out refactors, CI, typo fixes, internal tests and similar.

### 3. Classify each entry under exactly one type
| Type | Meaning (KaC, verbatim) | Typical SemVer impact (x ≥ 1) |
|---|---|---|
| `Added` | for new features. | minor (SemVer 7) |
| `Changed` | for changes in existing functionality. | minor if compatible, **major if incompatible** (SemVer 8), patch only if it is a bug fix |
| `Deprecated` | for soon-to-be removed features. | **minor, MUST** (SemVer 7) |
| `Removed` | for now removed features. | **major** (SemVer 8) |
| `Fixed` | for any bug fixes. | patch (SemVer 6) |
| `Security` | in case of vulnerabilities. | patch if compatible |

No other section names (no "Breaking", "Improvements", "Misc", "Docs"…). Within a version, keep the order above. Each type appears at most once. Never leave a section empty: delete it.

### 4. Write each entry for humans
- One line per entry, starting with `- `, in plain language that says *what changed for the user*. Not "refactor foo", but "`foo --bar` now accepts relative paths."
- Name the public thing involved (command, function, option, key) in backticks.
- **Breaking changes must be painfully clear** (KaC "Ignoring Deprecations"). Put them under `Changed` or `Removed`, start the entry with `**BREAKING:**`, and say what users must do. The checker and `bump` treat that word as a major-version signal.
- A deprecation says what replaces it and, if known, when it will be removed. A removal refers back to the deprecation.
- `Security` entries name the vulnerability (CVE id if there is one) and what is affected.
- Don't invent changes, versions or dates. If something is unclear (is this change incompatible?), ask the user.

### 5. Where entries go
- New, unreleased work goes **only** under `## [Unreleased]` at the top (KaC "reduce the effort").
- Don't edit a released version's *list of changes* to describe new work: released contents are immutable (SemVer 3). Correcting a released entry is allowed and encouraged (KaC "Should you ever rewrite a changelog?"), especially to add a breaking change that was forgotten. Say that you did it.

### 6. Choosing the version number (SemVer)
Run `python3 <skill>/scripts/changelog.py bump CHANGELOG.md [--breaking] [--pre rc]`. It reads `[Unreleased]` and the latest release, and prints the version and the rules it used. Check its result against these rules:
1. Format `X.Y.Z`, non-negative integers, **no leading zeroes**, **no `v`**: "v1.2.3" is a tag name, not a semantic version (SemVer 2, FAQ).
2. Any backward incompatible public-API change (including a `Removed` entry) → **major**: `X+1.0.0` (SemVer 8).
3. Otherwise, new compatible functionality, or **any deprecation** → **minor**: `X.Y+1.0` (SemVer 7).
4. Otherwise, only compatible bug fixes → **patch**: `X.Y.Z+1` (SemVer 6).
5. Lower components reset to 0 (SemVer 7, 8). Numbers increase numerically: 1.9.0 → 1.10.0.
6. `0.y.z` is initial development. Anything MAY change (SemVer 4). Start at `0.1.0` and bump minor for each release (FAQ). Go to `1.0.0` when the software is used in production or has a stable API (FAQ).
7. Pre-release: `X.Y.Z-<ids>` (ASCII alphanumerics and hyphens, dot separated, no empty ids, no leading zeroes in numeric ids), e.g. `2.0.0-rc.1`. It ranks below `X.Y.Z` (SemVer 9, 11). Build metadata `+…` is ignored for precedence (SemVer 10). Don't put it in changelog headings.
8. A deprecation must ship in at least one minor release before the removal in a major release (SemVer FAQ "deprecating functionality").
9. If an incompatible change was released by mistake as minor/patch, release a new patch that restores compatibility. Never modify the bad release. Document it (SemVer FAQ).

If the user imposes a version that breaks these rules, tell them which rule it breaks before you write it.

### 7. Cutting a release
1. Make sure `[Unreleased]` has entries, then choose the version (step 6) and confirm it with the user if there is any doubt.
2. Run `python3 <skill>/scripts/changelog.py release CHANGELOG.md X.Y.Z --write` (`--date YYYY-MM-DD`, default today; `--repo-url` when there is no `[Unreleased]` link yet). It:
   - adds `## [X.Y.Z] - YYYY-MM-DD` below `## [Unreleased]`, moves its entries there, and leaves `[Unreleased]` empty;
   - rewrites `[Unreleased]: …/compare/vX.Y.Z...HEAD` and adds `[X.Y.Z]: …/compare/v<previous>...vX.Y.Z` (or `…/releases/tag/vX.Y.Z` for the first release).
3. Dates are always ISO 8601 `YYYY-MM-DD` (KaC "Confusing Dates"). Use the real release date.
4. If you tag, the tag is `vX.Y.Z` (or whatever prefix existing tags use). The heading stays `X.Y.Z`.

### 8. Yanked releases
A version pulled for a serious bug or security issue stays in the changelog, with its heading changed to `## [X.Y.Z] - YYYY-MM-DD [YANKED]` (KaC FAQ, the exact form). Never delete it. Don't reuse its number (SemVer 3): the fix ships as a new version.

### 9. Verify
Run `python3 <skill>/scripts/changelog.py check CHANGELOG.md`. It must report **0 errors**. Fix each warning or explain why it stays. Then show the user the diff of the changelog.

## Template (new `CHANGELOG.md`)

The layout follows the KaC 1.0.0 example: no blank line after a heading, and a blank line between sections.

```markdown
# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.0] - 2026-12-09
### Added
- `report --json` prints the report as JSON.

### Deprecated
- `report --xml`; use `--json`. It will be removed in 2.0.0.

### Fixed
- `load` no longer crashes on an empty input file.

## [1.0.0] - 2026-10-01
### Added
- First stable release of the public API.

[Unreleased]: https://github.com/OWNER/REPO/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/OWNER/REPO/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/OWNER/REPO/releases/tag/v1.0.0
```

If the project does **not** follow SemVer, the preamble must say so instead (KaC principle "Mention whether you follow Semantic Versioning"). The SemVer steps then don't apply.

## What `check` enforces

Errors (must be fixed): missing SemVer mention; missing, misplaced or duplicate `## [Unreleased]`; heading not `## [X.Y.Z] - YYYY-MM-DD[ [YANKED]]`; version not valid SemVer or prefixed with `v`; invalid date; versions not newest first; duplicate versions; unknown or duplicated `###` types; empty sections; content that is not a list item; released version with no changes; missing link definitions; `[Unreleased]` or version compare links pointing at the wrong versions; increments that break SemVer 6–8 for `x ≥ 1` (Added/Deprecated in a patch, Removed/**BREAKING** in a patch or minor, lower components not reset).

Warnings: title other than `# Changelog`; missing standard preamble sentences; non-canonical section order; `*`/`+` bullets; text outside a type section; skipped version numbers; dates going backwards; major increment with no breaking change listed; build metadata in headings; link definitions out of order or unused; first release without a tag link.

## Anti-patterns (refuse or correct)
- Pasting `git log` / commit lists as the changelog (KaC "Commit log diffs").
- Not listing deprecations, removals or breaking changes (KaC "Ignoring Deprecations").
- Regional dates such as `12/09/2026` or `9 Dec 2026` (KaC "Confusing Dates").
- Sections like `### Breaking`, `### Misc`, `### Docs`, or empty `### Fixed`.
- Versions out of order, versions with no date, or released changes still under `Unreleased`.
- Editing what a released version *contains* instead of releasing a new one (SemVer 3).
- `## v1.2.0`, `## [1.02.0]`, `## 1.2` (SemVer 2).
