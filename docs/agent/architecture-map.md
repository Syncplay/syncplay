# Syncplay Architecture Map

**Status:** Responsibility boundary and implementation location guide.  
**Overrides behaviour?** No. Runtime behaviour is defined by `sync-behaviour.md`.

Use this document to answer **where a change belongs**. For coding rules use `coding-constraints.md`; for recurring implementation recipes use `feature-patterns.md`.

## Mental model

Syncplay has three distinct concerns:

1. **Sync semantics** — what being in sync means: room position, pause/play state, readiness, file identity, playlist contents, and playlist selection.
2. **Coordination** — the protocol and server coordinate room state between clients.
3. **Local execution** — each client controls its player, maps local files, maintains device-local state where needed, and presents UI.

Determine which concern owns a problem before changing code.

## Responsibility boundaries

### Server: authoritative room coordination

Typically owns:
- room membership and join/leave coordination;
- canonical room state such as pause/play, position, playlist state, and readiness;
- broadcasting state changes to clients;
- simple validation or normalisation of incoming events.

The server should not:
- make assumptions about client filesystem paths;
- track client-local watched history, watched subfolders, local caches, or local file moves;
- make client-side UI decisions;
- depend on a particular media player's capabilities.

### Client: local playback and reconciliation

Typically owns:
- driving the local media player;
- reconciling local playback with room state;
- local file selection, path mapping, and missing-file handling;
- device-local helper state such as watched history or caches;
- converting protocol state into local actions;
- deciding when local events should be sent to the server;
- requesting UI notifications through the UI abstraction.

The client should not:
- unilaterally redefine canonical room state;
- reset playback during initial join unless `sync-behaviour.md` explicitly allows it;
- assume all clients or servers support identical capabilities.

### Protocol: wire representation and capability negotiation

The existing wire protocol is JSON-based and line-delimited. `SyncClientProtocol` talks to `SyncplayClient`; `SyncServerProtocol` talks to `SyncplayServer`.

Typically owns:
- serialising and parsing client/server messages;
- transporting state and feature information;
- tolerating optional or unknown fields where compatibility requires it.

Protocol code should not contain UI policy or local filesystem behaviour.

### Player adapters: media-player-specific execution

Typically own:
- sending player-specific commands;
- translating player events/status into Syncplay's player interface;
- handling genuine player capability differences.

Player-specific quirks should not silently redefine room semantics. Normalise them at the adapter/client boundary where possible.

### UI: presentation and user input

Typically owns:
- displaying information, warnings, errors, and debug output;
- presenting current room/local state;
- collecting user input and forwarding actions to client/core methods.

UI code should not:
- contain core sync semantics;
- become a second source of truth for room state;
- mutate shared playlist or playback state except by calling the appropriate client/core action.

### Local filesystem helpers

Use dedicated client-side helpers for substantial local persistence or filesystem side effects, such as `syncplay/watched.py`.

A helper may:
- read/write local history or cache data;
- validate and move local files;
- compute advisory local state;
- expose a narrow API to `SyncplayClient`.

A helper should not directly:
- seek, pause, play, or redefine room state;
- redefine playlist selection semantics;
- mutate shared playlist contents outside existing client/playlist methods.

If a local helper requests a shared-playlist or playback-affecting change, route it through the existing client/playlist layer and classify the trigger explicitly.

## Trigger and data-flow boundaries

### Explicit local user action

1. UI receives the action.
2. Client classifies it as an explicit local action.
3. Client performs the appropriate local action and sends the corresponding protocol update when required.
4. Server coordinates the new room state.
5. Other clients apply the broadcast as a **remote update**, not as a new local action.

### Initial sync on join

1. Client connects/joins.
2. Server supplies canonical room state.
3. Client applies it as **initial sync**.
4. Client converges without causing a new reset, seek, or play/pause action that disrupts the room.

### Expected system transition

Example: local player reaches EOF.

1. Player reports the event/status.
2. Client classifies it as an expected system transition.
3. Client applies the behaviour defined in `sync-behaviour.md`.
4. Resulting room state is sent/propagated through normal coordination paths.

### Remote update

1. Client receives room state from the server.
2. Client classifies it as a remote update.
3. Client reconciles local playback.
4. The reconciliation must not be reclassified as a fresh local action or expected transition merely because the local player reports the resulting state.

If the trigger cannot be identified confidently, treat the change as high risk and inspect/instrument the decision boundary before patching.

## State concepts that must remain separate

### Room playstate versus local player state

Room state is the coordinated truth for the group. Local player state is the client's current execution state. Sync logic reconciles them; they are not interchangeable.

### Playlist contents versus playlist selection

Changing the list does not necessarily mean changing the selected item. Changing the selected item has its own reset semantics defined in `sync-behaviour.md`.

### Initial sync versus later selection

The first playlist selection received during join is part of initial convergence and must not be treated like a later explicit selection.

### Position reset versus file load

A file load does not by itself justify seeking to 0:00. The trigger determines whether a reset is correct.

### Readiness versus playstate

Readiness can gate autoplay or user actions, but UI readiness state should not become hidden room-playstate logic.

## Common ownership decisions

### Join, seek, pause/play, playlist selection, EOF

These are behaviour-sensitive client/server coordination areas. Read `sync-behaviour.md` first, then change the smallest layer that actually owns the incorrect decision.

### File matching or unavailable files

Keep server state filename/protocol based. Local path discovery, alternate-file mapping, and filesystem availability belong on the client.

### Watched state and local filesystem actions

Watched history, watched subfolders, and local file moves remain client-local. A watched helper may request a playlist action, but the playlist/client layer owns the shared change and its safety checks.

### Protocol field or capability

Use protocol/client/server code only when the feature genuinely requires shared wire state. Purely local features should not gain a protocol dependency.

### User-visible interaction

Presentation and input live in the UI implementations; behaviour-changing work should be delegated to core/client methods. See `feature-patterns.md` for the GUI/console integration pattern.

## Compatibility boundary for protocol changes

When protocol data must change:
- prefer additive optional fields over changing existing field meanings;
- use explicit capabilities/version negotiation where absence cannot safely mean the old behaviour;
- make new clients behave sensibly when a field is missing;
- make older clients able to ignore newer data where the protocol permits;
- test mixed-version behaviour when practical.

Detailed coding constraints are in `coding-constraints.md`.

## Debugging map

For sync problems, instrument boundaries rather than noisy per-tick state:

- inbound protocol event;
- trigger classification;
- decision and reason to seek/play/pause/load/select;
- outbound protocol event;
- player command or player event when relevant.

Prefer consistent debug messages. Avoid per-status-tick log spam.

## High-risk areas

Treat these as behaviour-sensitive and keep patches especially small:

- join and initial sync;
- playlist selection/reset logic;
- EOF advance and readiness gating;
- play/pause and seek propagation;
- protocol meaning or feature negotiation;
- player-specific handling that can affect common sync semantics;
- local helpers that can indirectly mutate shared playlist contents, such as watched auto-removal.

## Decision rule

When unsure where a change belongs:

1. Identify the intended behaviour in `sync-behaviour.md` if runtime semantics are involved.
2. Identify the trigger category.
3. Identify the authoritative state and the layer currently making the wrong decision.
4. Change the smallest appropriate layer.
5. Add boundary-level diagnostics if the current flow is ambiguous.
6. Re-check the affected behaviour scenarios after the change.

Stability and predictability come first.
