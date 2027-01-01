# Syncplay Feature Patterns

**Status:** Reusable implementation recipes.  
**Overrides behaviour?** No. Runtime behaviour is defined by `sync-behaviour.md`.

Use this file after responsibility has been classified with `architecture-map.md`. These patterns describe known-safe implementation shapes; they do not replace behavioural or coding constraints.

## Pattern: Local client-side persistence or filesystem feature

Use when a feature stores/manages device-local state and should not require a server protocol change.

Examples:
- watched history or watched folders (`syncplay/watched.py`);
- local playlist persistence;
- local caches or recovery metadata.

Preferred structure:
- put substantial feature logic in a dedicated helper module rather than growing `client.py` indefinitely;
- give the helper a clear boundary and narrow public API;
- let `SyncplayClient` own one helper instance and call it at explicit lifecycle points;
- let the helper read, write, list, validate, and perform local filesystem operations;
- route any playback, seek, room-state, playlist-selection, or shared-playlist mutation through existing client/playlist methods;
- keep GUI code to presentation and user input;
- persist configuration through `ConfigurationGetter`;
- keep user-facing strings in the messages system.

Safeguards:
- automatic behaviour should be disabled by default unless clearly harmless;
- corrupt or missing local data should not prevent Syncplay starting;
- local persistence should not directly seek, pause, play, or redefine room state;
- advisory local warnings should not mutate room state by themselves;
- console/no-GUI mode must remain safe;
- version local JSON/cache formats if future migration is plausible.

Reference example: watched history and file moves remain in a local helper, while any shared playlist action is requested through client/playlist logic.

## Pattern: Playlist-affecting feature

Use when a change may affect shared playlist contents, playlist selection, file loading, seek position, or EOF advance.

Before coding, classify the trigger:
1. initial sync on join;
2. explicit local user action;
3. expected system transition;
4. remote update.

Rules:
- initial sync must not reset playback position;
- explicit playlist selection normally resets to 0:00;
- file changes preserve pause/play unless the behaviour spec says otherwise;
- remote updates must not be turned into local actions merely because the player reports the reconciled state;
- when intent is ambiguous, prefer not to disrupt active playback;
- automatic playlist mutation from a local helper should only be treated as an expected system transition when it is clearly tied to an allowed transition such as EOF and the relevant option is enabled;
- advisory warnings such as skipped-episode/order warnings do not change playlist contents by themselves.

Review against the matrix and scenarios in `sync-behaviour.md`.

## Pattern: New configuration option

Persistent client configuration is managed by `ConfigurationGetter`.

Typical locations:

1. Add the option with a sane default in `ConfigurationGetter._config`.
2. Add it to the appropriate `_iniStructure` section so it is persisted.
3. Add it to `_serialised` if stored as a stringified Python literal such as a list/dict; this mechanism is re-parsed with `ast.literal_eval`.
4. Add it to `_boolean` if it uses the project's boolean normalisation.
5. Add a CLI argument in `ConfigurationGetter.__init__` only if the option genuinely needs CLI exposure.
6. Map parsed argument names to config keys in `_overrideConfigWithArgs` where naming differs (for example a CLI-style name may map to a camelCase config key).
7. Add GUI exposure in `GuiConfiguration.py` if the setting is user-configurable there.
8. Add user-facing labels/tooltips through `messages_en.py` and `getMessage()`.

Constraints:
- defaults must preserve existing behaviour;
- automatic filesystem, playback, or shared-playlist side effects should normally be off by default;
- do not combine unrelated behaviours under an ambiguous setting;
- console/no-GUI mode must still receive a valid default;
- do not silently change the meaning of an existing key.

## Pattern: New UI interaction

Use when core/client code needs a new user-facing action, prompt, or notification.

Preferred shape:
- expose a method through the common UI abstraction;
- implement the GUI side in `gui.py` or `GuiConfiguration.py` as appropriate;
- implement a safe console equivalent in `consoleUI.py` when the common interface can be called there;
- keep method names/signatures compatible across UI implementations;
- core/client code calls `self.ui.methodName(...)` rather than importing GUI classes;
- keep `input()` and Qt widget handling inside their respective UI implementations;
- use widgets through `syncplay.vendor.Qt` so PySide/PySide6 compatibility remains centralised;
- for one-item-per-line text areas, prefer the existing `utils.getListAsMultilineString` / `convertMultilineStringToList` helpers where they fit;
- follow the layout patterns of nearby configuration sections rather than inventing a new visual structure;
- console prompts should use simple keyboard choices and remain behaviourally analogous to the GUI action;
- keep behaviour-changing decisions in client/core methods, not widget event handlers;
- when text is transformed for display (for example decoding, credential removal, elision, localisation, or shortening), do not assume the displayed string remains suitable as behavioural data;
- if later actions need the original identifier, retain the canonical value separately in widget/model data, use a named project constant for any custom Qt role, and make action handlers read the canonical value rather than reconstructing it from displayed text.

All visible text follows `i18n.md`.

## Pattern: New user-facing message

Use for any new text visible to users.

1. Add the English key first in `messages_en.py`.
2. Use `getMessage()` from code.
3. Use `.format()` with positional `{}` placeholders, in the project's existing style.
4. Keep the number, order, and meaning of placeholders the same across translations.
5. Do not guess translations when confidence is low; English fallback/missing translation is preferable to a wrong translation.
6. Check touched language files for duplicate keys.

See `i18n.md` for the full rules.

## Pattern: New protocol capability

Use only when the feature genuinely needs shared wire data or capability negotiation.

Preferred shape:
- avoid a protocol change for purely local features;
- add optional fields rather than changing existing field meaning;
- use explicit feature/capability negotiation when behaviour cannot safely be inferred;
- let older clients ignore unknown data where possible;
- give new clients a safe fallback when newer data is absent;
- keep protocol parsing/serialisation separate from UI and filesystem behaviour;
- test mixed-version client/server combinations where practical.

Do not use translated strings as protocol state.

## Pattern: Automatic action with side effects

Use when Syncplay may automatically move a file, change a playlist, restore state, or otherwise act without a fresh explicit user command.

Rules:
- preserve old behaviour by default unless the action is clearly harmless;
- make the trigger and safety condition explicit;
- distinguish expected system transitions from remote updates;
- prefer conservative failure: leave state unchanged rather than guessing;
- temporary local failures may be retried when retrying is safe and does not spam the user;
- manual actions should normally report failure immediately rather than silently becoming background retries;
- shared changes must go through the authoritative client/playlist path, not a local helper shortcut.

The watched feature provides concrete examples of these distinctions; durable rationale is recorded in `decisions.md`.
