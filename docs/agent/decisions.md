# Syncplay Decisions and Project Memory

**Status:** Durable design rationale and accepted project memory.  
**Overrides behaviour?** No. Runtime behaviour is defined by `sync-behaviour.md`.

Use this file when the source shows **what** Syncplay does but the reason for a non-obvious design choice is needed. Verify implementation details against the live source because code may evolve after a decision is recorded.

## Decision: Runtime behaviour stays in a separate authority document

**Status:** Current  
**Applies to:** documentation, behaviour changes

`sync-behaviour.md` remains separate and higher precedence than implementation style, patch workflow, feature patterns, or historical rationale.

Reasoning:
- behaviour rules need to be easy to find and hard to dilute accidentally;
- process/architecture documents can point to behaviour without redefining it;
- intentional behaviour changes should be reviewed and documented explicitly.

## Decision: Local convenience features should usually use helper modules

**Status:** Current  
**Applies to:** client-local persistence, caches, filesystem helpers

For substantial local features that persist or manage device-local state, prefer a dedicated helper module over adding large amounts of logic to `client.py`.

Reasoning:
- keeps `SyncplayClient` from becoming a dumping ground;
- makes persistence and side-effect boundaries easier to audit;
- allows local storage/filesystem logic to be reviewed separately;
- preserves the distinction between local helper state and room behaviour.

Examples include watched-file/folder helpers and proposed local playlist state helpers.

The watched helper is the concrete reference pattern: local history and filesystem work live in the helper, while playback or shared-playlist actions remain routed through client/playlist logic.

## Decision: Automatic restore or mutation behaviour must be conservative

**Status:** Current  
**Applies to:** automatic restore, playlist mutation, filesystem actions, playback-affecting features

Automatic behaviour that can affect playlists, files, seek position, or play/pause state should normally be disabled by default unless clearly harmless.

Reasoning:
- Syncplay's primary value is predictable group playback;
- silent restore/resume/mutation behaviour can disrupt other users;
- explicit user actions are easier to reason about and review;
- when an automatic action cannot be confirmed safe, leaving state unchanged is preferable to guessing.

## Decision: Project documentation separates authority, boundaries, constraints, patterns, workflow, and memory

**Status:** Current  
**Applies to:** agent documentation

The active agent documentation is intentionally split by role:
- routing and precedence: `../../AGENTS.md`;
- behaviour authority: `sync-behaviour.md`;
- responsibility boundaries: `architecture-map.md`;
- coding/compatibility constraints: `coding-constraints.md`;
- reusable implementation recipes: `feature-patterns.md`;
- patch and verification process: `patch-workflow.md`;
- translation/message hygiene: `i18n.md`;
- durable rationale: `decisions.md`.

Reasoning:
- agents should load only the context relevant to the task;
- one document should own each kind of rule wherever practical;
- behaviour must not be buried in process guidance;
- project memory must not become a second behaviour authority;
- reducing duplication lowers the chance that near-identical rules drift apart.

## Decision: Historical handoffs are context, not instructions

**Status:** Current  
**Applies to:** old reviews, handoffs, investigation notes, source snapshots

Historical documents may be retained for investigative value, but they must not be treated as current acceptance criteria or proof that an issue still exists.

Reasoning:
- old handoffs often contain concerns that were later fixed, rejected, or superseded;
- source snapshots and review notes can become stale while still sounding authoritative;
- live code and the active documentation suite must win over historical context.

Historical claims should be verified against the live repository before acting on them.

## Decision: Watched history uses filenames as identifiers

**Status:** Current  
**Applies to:** watched history

Watched history identifies entries by filename rather than storing full local paths.

Reasoning:
- Syncplay shared playlists identify files by filename;
- local paths are device-specific and may differ between users;
- avoiding full paths limits unnecessary local path information in history;
- files with the same filename in different directories are therefore treated as the same watched item, which is an accepted limitation of this model.

## Decision: Automatic and manual watched moves have different failure behaviour

**Status:** Current  
**Applies to:** watched subfolder file moves

Automatic moves to the watched subfolder are best-effort. If a file is temporarily unavailable or locked, the move remains queued and Syncplay retries later.

Manual mark-watched and mark-unwatched actions are immediate. If the requested move cannot be completed, the user is told rather than the operation silently becoming a queued retry.

Reasoning:
- automatic EOF handling should not produce unnecessary user errors for temporary player file locks;
- manual actions should give immediate feedback about whether the requested action succeeded.

## Decision: Near-EOF watched detection requires observed playback

**Status:** Current  
**Applies to:** watched detection, EOF-adjacent transitions

Natural EOF can mark a file watched directly.

For ambiguous transitions near the end of a file, elapsed wall-clock time at an end position is not enough. Detection should use actual observed playback near EOF so opening or seeking to the end and leaving the player paused does not count as watching the file.

Qualifying playback may accumulate across separate periods; it does not need to be continuous. Time spent paused or outside the qualifying near-EOF region should not count as observed near-EOF playback.

## Decision: Preserve canonical media identifiers separately from display representations

**Status:** Current  
**Applies to:** URLs, filenames, playlist entries, user-list presentation, OSD, notifications

URLs and filenames used for playlist identity, playback, protocol state, matching, copying/recovery, trust checks, and other behavioural operations should preserve their canonical value. Presentation code may derive a temporary human-readable form, but that display value must not replace the canonical value used for actions.

For URLs:
- do not blanket-`unquote()` a URL before adding it to a playlist or opening it; percent-encoded reserved characters can change URL semantics when decoded (for example, `%23` becoming a fragment delimiter);
- decode URLs only in temporary presentation values where human readability is desired.

Reasoning:
- URL escaping is part of resource identity, not merely cosmetic formatting;
- presentation transformations must not silently alter what media Syncplay opens or shares;
- retaining canonical data separately prevents UI formatting from feeding back into behaviour.
