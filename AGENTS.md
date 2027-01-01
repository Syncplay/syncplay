# Syncplay Agent Instructions

**Status:** Canonical entry point for AI coding agents and similar tools.

Use this file as the documentation router. Do **not** load every reference document for every task. Read the minimum set that applies.

## Highest-priority rules

- Runtime behaviour is governed by `docs/agent/sync-behaviour.md`.
- Patch the **live working tree**, not a source snapshot, exported code dump, old patch, or handoff document.
- Preserve Syncplay's core goal: predictable group playback with minimal disruption.
- Classify behaviour-sensitive triggers as one of: **initial sync**, **explicit local user action**, **expected system transition**, or **remote update**.
- Initial sync on join must not reset an active room to 0:00 or override the room's pause/play state.
- Explicit playlist selection normally starts the selected item at 0:00 without implicitly toggling pause/play.
- File changes should preserve pause/play state unless the behaviour specification says otherwise.
- Follow the Python minimum declared by the live repository. If it is still Python 3.8, keep 3.8 compatibility by default, but a deliberate move to Python 3.9 is acceptable when it materially improves the implementation; never introduce 3.9-only code silently while the project still declares 3.8 support.
- Do not add third-party dependencies without explicit project-level agreement.
- Protect users' privacy: do not make it easy to share private information by accident, especially clipboard contents.
- Preserve Windows, macOS, Linux, GUI, and console compatibility where the affected code supports them.
- Preserve mixed-version client/server compatibility unless an intentional compatibility break has been agreed and documented.
- Keep changes minimal and focused. Do not combine unrelated cleanup or refactoring with a behavioural fix.
- Match Syncplay's existing local code shape. Do not reflow simple existing-style statements into multiline code merely to satisfy generic line-length or formatter conventions.
- All user-visible strings go through the messages system; do not make control-flow or protocol decisions from translated text.

## Scope: maintainability over feature completeness

Syncplay is maintained by a small number of volunteers, so maintainability takes priority over adding features. `CONTRIBUTING.md` sets out the project's priorities.

- Prefer the smallest change which solves the problem. Do not add features, options, or abstractions beyond what was asked for.
- Do not start any of the following unless a Syncplay org member has agreed to it in an issue. Tell the user that agreement is needed, and suggest a smaller alternative where there is one:
  - large changes, including rewrites, broad refactoring, and restructuring of the project;
  - new third-party dependencies;
  - new distribution measures, such as additional package formats, installers, containers, or build systems, including files to help others package Syncplay;
  - connections to any server other than `syncplay.pl` and the Syncplay server chosen by the user. These also need a strong justification and an explanation of how users would give their consent;
  - support for new media players. These are only considered if they are based on mpv and are likely to need little maintenance or testing.
- Before starting, check whether an existing issue or pull request already covers the change, and tell the user if so.
- Never tell the user that something was tested unless it was actually run. List what still needs to be tested by hand, including the platforms and media players.
- When preparing a pull request, complete `.github/PULL_REQUEST_TEMPLATE.md` accurately. State that AI was used and which tool. Leave the extent of manual review and the personal declarations in its checklist for the user to complete.
- Do not put security problems in a public issue, pull request, or commit message. Tell the user to report them privately, as described in `CONTRIBUTING.md`.

## Authority and conflict resolution

Use the document that owns the question rather than treating the live code as a blanket override of active project rules:

- `docs/agent/sync-behaviour.md` defines intended runtime behaviour.
- The live repository code defines what is currently implemented and is always the patch target. Existing code can contain the bug or constraint violation being fixed, so it does not override active behavioural, architecture, coding, or i18n rules.
- `docs/agent/architecture-map.md` defines responsibility boundaries and where logic belongs.
- `docs/agent/coding-constraints.md` defines coding, compatibility, dependency, UI, and config constraints.
- `docs/agent/i18n.md` defines message-key, translation, and placeholder rules.
- `docs/agent/feature-patterns.md` gives reusable implementation shapes.
- `docs/agent/patch-workflow.md` defines patch creation, review, application, and verification process.
- `docs/agent/decisions.md` records durable design rationale; it explains why but does not override current behaviour.

Historical handoffs, review notes, and source snapshots are context only. They never override the active suite or prove that a problem still exists.

Behavioural correctness wins over convenience, style, or patch mechanics.

## Read only what applies

### Join, seek, pause/play, playlist selection, resets, EOF, readiness, or sync behaviour
Read:
- `docs/agent/sync-behaviour.md`
- `docs/agent/architecture-map.md` if deciding where the change belongs

### Writing or modifying Python
Read:
- `docs/agent/coding-constraints.md`
- the relevant behaviour or architecture document if the change affects those concerns

### Local persistence, watched files, local caches, configuration settings, playlist-affecting helpers, or protocol capabilities
Read:
- `docs/agent/feature-patterns.md`
- `docs/agent/architecture-map.md` when responsibility boundaries matter
- `docs/agent/sync-behaviour.md` if playback, playlists, room state, join, seek, or EOF may change

### Producing, reviewing, or applying a patch
Read:
- `docs/agent/patch-workflow.md`
- the authoritative document for the behaviour or subsystem being changed

### Adding or editing user-visible text
Read:
- `docs/agent/i18n.md`
- `docs/agent/coding-constraints.md` for UI/console requirements if a new interaction is involved

### Understanding why an existing design looks unusual
Read:
- `docs/agent/decisions.md`
- then verify the current implementation in the live source

## Source and history rules

- Source snapshots are useful for pattern inspection only. They may be stale and must not be used as patch targets.
- Old handoff, review, or investigation documents may explain historical intent, but they do not prove that a problem still exists.
- Verify historical claims against the live working tree before proposing a fix.
- Do not let an old document override current behaviour, current code, or an explicit recorded decision.

## Before completing a code change

- State which project documents materially informed the change.
- State which behavioural scenarios are affected, if any.
- Verify the final diff contains no unrelated changes.
- When supplying a patch for the user to paste into PyCharm, provide a real unified diff built against the exact current base and verify that it applies cleanly where practical.
- Suggest a concise Syncplay-style commit title for each coherent patch unless the user asks otherwise. When PR/issue attribution is known, also give a separate changelog-ready line using the current Syncplay credit pattern (`#PR by @author, resolving #issue reported by @reporter`) rather than bloating the Git subject.
- Run the relevant compile/tests/checks available for the touched code.
- Perform targeted smoke tests for behaviour-sensitive changes rather than relying only on static inspection.
- If an intentional behaviour change is introduced, update `docs/agent/sync-behaviour.md` in the same change or immediately alongside it.
- If a durable design choice is made that future contributors would otherwise reopen, record it in `docs/agent/decisions.md`.
