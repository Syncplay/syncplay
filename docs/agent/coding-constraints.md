# Syncplay Coding Constraints

**Status:** Coding, compatibility, dependency, configuration, UI, and protocol constraints.  
**Overrides behaviour?** No. Runtime behaviour is defined by `sync-behaviour.md`.

Use this document when writing or reviewing code. Implementation recipes live in `feature-patterns.md`; patch mechanics and verification live in `patch-workflow.md`.

## Core principles

Syncplay is a long-lived user-facing application used across Windows, macOS, and Linux, in GUI and console modes, and in mixed-version client/server environments.

Prefer:
- stability over novelty;
- predictable behaviour over cleverness;
- compatibility over refactoring;
- small focused changes over broad cleanup.

Do not change unrelated lines merely because they could be improved.

## Python compatibility

- Follow the minimum Python version declared by the **live repository**, including its current CI/build configuration.
- While the project still supports Python 3.8, write to the **Python 3.8 feature level** by default.
- Do not use syntax or standard-library APIs newer than the currently declared minimum without making the minimum-version change explicit.
- A deliberate move from Python 3.8 to **Python 3.9** is acceptable when a 3.9 feature materially improves clarity, reliability, maintainability, or compatibility. Do not contort an implementation solely to preserve 3.8 if 3.9 is clearly the better project choice.
- If using a 3.9-only feature while the live tree still declares 3.8, treat the minimum-version bump as part of the change: update the relevant CI/build/dependency/documentation declarations rather than silently introducing incompatible code.
- Do not introduce the walrus operator (`:=`) merely because the active Python version permits it; it is outside the established project style unless the project deliberately changes that convention.
- Do not introduce structural pattern matching (`match` / `case`) unless the live minimum has moved to Python 3.10 or later and the style is deliberately accepted.
- Prefer the project's existing `.format()` style over introducing f-strings in new code.
- Follow existing local style and naming rather than modernising code opportunistically.

## Line layout and local style

Syncplay is often more willing than generic Python formatters to keep a conceptually simple statement on one line. Do not apply an automatic 79/88-character wrapping rule to new or edited code.

When editing an existing area:
- inspect nearby code before deciding whether to split a statement;
- prefer one line for simple assignments, ternaries, returns, message formatting, Qt calls, straightforward function calls, and simple conditions when that matches the surrounding code;
- do not turn a one-line local pattern into a vertically expanded block merely because a generic formatter or style guide would wrap it;
- use multiline layout where the expression is genuinely easier to understand that way, especially for structured data, long argument groups, or complex boolean logic;
- preserve existing line layout on untouched code and avoid formatting-only churn.

There is no project rule that every long line must be split. The goal is to match the established Syncplay style in the file being changed.

## Dependencies

- Reuse the standard library and dependencies already used by Syncplay.
- Do not add a third-party dependency without explicit project-level agreement.
- Do not add imports for trivial functionality that existing helpers already provide.

## Important code locations

- `syncplay/client.py` — high-level client logic, local state, reconciliation, and feature integration.
- `syncplay/watched.py` — client-local watched history/filesystem helper; it must not own server state or directly redefine room sync behaviour.
- `syncplay/server.py` — room coordination and server-side state.
- `syncplay/protocols.py` — client/server protocol handling.
- `syncplay/ui/gui.py` — main Qt GUI.
- `syncplay/ui/consoleUI.py` — console UI.
- `syncplay/ui/ConfigurationGetter.py` — configuration defaults, loading, merging, argument handling, and persistence.
- `syncplay/ui/GuiConfiguration.py` — GUI configuration dialog.
- `syncplay/constants.py` — constants/default thresholds/features.
- `syncplay/messages_*.py` — localised user-facing text.
- `syncplay/utils.py` — shared utilities.

For responsibility boundaries, use `architecture-map.md` rather than inferring ownership from filenames alone.

## Configuration constraints

- Persistent settings go through `ConfigurationGetter` and the established config machinery.
- Every new setting needs a safe default for old/missing config files.
- Settings that enable automatic filesystem changes, playback-affecting behaviour, or shared-playlist mutation should preserve existing behaviour by default; prefer disabled by default unless the behaviour is purely advisory or demonstrably harmless.
- Do not silently reuse an existing config key for a different meaning.
- Unknown configuration from another version should not become a reason to crash where the existing config system can safely ignore it.

The exact places to add a new option (`_config`, `_iniStructure`, `_serialised`, `_boolean`, CLI mapping, GUI) are listed in `feature-patterns.md`.

## User-visible text

- Do not hardcode user-visible strings in client, server, protocol, or UI logic.
- Add English text first and access it through `getMessage(...)`.
- Use the project's existing `.format(...)` style for interpolation rather than introducing f-strings into message handling.
- Never use translated/user-facing text as protocol data or a control-flow discriminator.
- Do not introduce duplicate message keys.

Read `i18n.md` whenever message files or user-facing text are changed.

## GUI and console safety

- Core/client code should communicate through the UI abstraction rather than importing GUI-specific behaviour.
- Any new method or interaction exposed through the common UI abstraction that can be invoked during console/no-GUI operation must have a safe console/no-GUI implementation; do not leave a GUI-only method on a shared interface that core/client code may call in console mode.
- Matching GUI/console methods should use the same method name and compatible signature.
- User input belongs in UI code; do not call `input()` from client/server core logic.
- Use Qt objects through `syncplay.vendor.Qt` and follow existing PySide/PySide6 compatibility patterns.
- Do not assume a GUI widget or Qt capability exists in console mode.

See `feature-patterns.md` for the integration recipe.

## Logging and diagnostics

- Do not add raw `print()` calls to core client/server/protocol logic.
- Use `showDebugMessage(...)` for developer diagnostics.
- Use `showErrorMessage(...)` when the user may need to act.
- Use `showMessage(...)` for normal notifications.
- In `SyncClientProtocol` / `SyncServerProtocol`, use the existing protocol error/drop mechanisms such as `dropWithError(...)` for serious protocol errors rather than inventing a parallel path, and make sure the user receives an appropriate UI error where needed.
- Avoid high-frequency debug output on normal status ticks.

## Protocol compatibility

- Do not remove or silently repurpose fields that older code may depend on.
- Prefer additive optional fields and capability flags.
- New clients need a safe fallback when optional data is absent.
- Unknown newer fields should be ignored safely where the protocol permits.
- Do not assume clients and servers upgrade together.
- Do not base protocol logic on translated text.
- Avoid unnecessarily frequent new wire updates.

When the feature is local-only, prefer no protocol change at all. See `architecture-map.md` and `feature-patterns.md`.

## Platform and player compatibility

- Consider Windows, macOS, and Linux for code that reaches platform-specific paths, installers, process launching, filesystem semantics, or Qt behaviour.
- Preserve both supported Qt bindings where the affected code is shared between them.
- Keep player-specific work in player adapters or clearly bounded compatibility code rather than leaking a player's quirks into general room semantics.
- Be conservative around filesystem locking, path handling, encodings, and permissions because these vary by platform/player.

## Local helper boundaries

A dedicated local helper is encouraged when it keeps substantial persistence/filesystem logic out of `client.py`, but:
- the helper must have a clear, narrow responsibility;
- storage corruption/failure should not prevent Syncplay starting unless the feature is essential;
- playback, room-state, seek, and shared-playlist actions remain under client/playlist control;
- automatic side effects should be opt-in or demonstrably safe.

## Common failure modes to avoid

- GUI-only changes that break console mode.
- Hardcoded user-facing strings.
- Config options that are not persisted because one config structure was missed.
- Python APIs newer than the live declared minimum without an explicit minimum-version change.
- Generic formatter-style line splitting that makes a small change look unlike the surrounding Syncplay code.
- New dependencies for work the project can already do.
- Large cleanup/refactors mixed into a bug fix.
- Treating a remote reconciliation as a local action.
- Assuming an old source snapshot is the live code.
- Assuming English UI text can be used as machine state.

## Final rule

Reliability is more important than elegance. Code that is clear, predictable, and slightly repetitive is preferable to code that is clever but harder to reason about.
