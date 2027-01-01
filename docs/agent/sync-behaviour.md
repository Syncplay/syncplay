# Syncplay Runtime Behaviour

**Status:** Authoritative runtime behaviour.  
**Overrides behaviour?** Yes. If implementation details, architecture notes, patch workflow, coding style guidance, or feature-specific specs conflict with this document, this document wins.

This section codifies the **intended** Syncplay behaviour for common actions and edge cases involving playlists, file loading, play/pause state, and seeking.

Historically, some of this behaviour was **emergent rather than intentional**, and in some cases varied depending on media player quirks. The purpose of this section is to make Syncplay’s behaviour **predictable, explainable, and minimally disruptive**, while remaining compatible with existing protocol and client/server design.

This section is descriptive first (what Syncplay should do), and only secondarily prescriptive (how code should implement it).

---

## Core concepts and separation of concerns

Syncplay manages several pieces of state which users often mentally conflate, but which must be treated as **distinct**:

1. **Room playstate**  
   - Whether playback is paused or playing  
   - The shared playback position (timestamp)

2. **Shared playlist contents**  
   - The ordered list of files known to the room

3. **Shared playlist selection**  
   - Which playlist item is currently selected

4. **Locally opened media file**  
   - What the local media player actually has loaded  
   - This may differ from the shared playlist selection due to availability, filenames, or user actions

These must not be implicitly coupled. Changes to one do **not automatically imply** changes to the others unless explicitly stated below.

---

## Behavioural invariants

The following invariants define the intended behaviour and should remain true as the code evolves:

- **I1 — Room playstate is authoritative for syncing**  
  When other users are present, clients should converge to the room’s paused/playing state and playback position.

- **I2 — Shared playlists are authoritative only where explicitly relevant**  
  Playlist updates should not unexpectedly interrupt playback unless:
  - The user explicitly performs a playlist action (e.g. selecting an item), or
  - The system is handling an expected playlist transition (e.g. end-of-file advance).

- **I3 — Playlist selection implies starting that item at 0:00**  
  Changing the playlist selection resets playback position to 0:00 by default.

- **I4 — File changes should preserve the paused state**  
  Loading or switching files should not implicitly toggle play/pause unless explicitly requested.

- **I5 — Joining a room should not disrupt an ongoing session**  
  Initial sync on join should align with the room’s current state, not rewind or restart playback.

---

## Trigger classification

Playlist, file-loading, seek, and reset logic must identify why an action is happening before deciding whether to seek, select, pause, play, or load media.

The canonical trigger categories are:

1. **Initial sync on join** — must not reset playback position or override room pause/play state.
2. **Explicit local user action** — may reset position where the user action clearly implies it, such as selecting a playlist item.
3. **Expected system transition** — may reset position where expected, such as EOF playlist advance, subject to readiness and room-state rules.
4. **Remote update** — applies server/room state without reclassifying it as a local user action.

If the trigger category is ambiguous, the change is high-risk and should be clarified before patching.

---

## Scenario-driven expected behaviour

Unless stated otherwise, these scenarios assume the user is able to control the room they are in.

### A) Launch Syncplay with shared playlists disabled
- If alone in a room:  
  - Open media (if specified), pause at **0:00**.
- If others are present:  
  - Converge to the room’s paused/playing state and playback position.

### B) Join a room after already connecting
- If nobody else is in the room:  
  - Pause at **0:00**.
- If others are present:  
  - Converge to the room’s paused/playing state and playback position.
- If shared playlists are enabled:  
  - Attempt to align the local file with the room’s current playlist selection if it can be located, without disrupting others.

### C) Launch with media specified into a room with an empty shared playlist
- Add the media to the playlist.
- Open at **0:00**.
- Remain **paused**.

### D) Launch with media specified into a room with an existing shared playlist
- If the file is not already in the playlist:
  - Add it to the end of the playlist.
- If the currently playing playlist item is unavailable locally:
  - If the user-specified file is not in the playlist, assume it may be an alternate version and open it locally **without changing the playlist**.
- In all cases:
  - Do **not** interrupt active playback.
  - Converge to the room’s paused/playing state and playback position.

### E) Reaching the end of a file with shared playlists enabled
- Advance to the next playlist item.
- Reset playback position to **0:00**.
- Auto-play after a short delay, unless:
  - Someone in the room is marked as not “ready”, or
  - You are the only user in the room.
- If automatic removal of watched playlist items is enabled:
  - The completed item may be removed from the shared playlist after the room has successfully moved to the expected next item.
  - Removal must not interfere with the EOF transition or remove an item while clients are still using it.

(The exact timing and readiness logic are implementation details; this defines intent.)

### F) Selecting a different file from the playlist
- Change the shared playlist selection.
- Reset playback position to **0:00**.
- Do **not** implicitly change play/pause state:
  - If the room was playing, playback continues.
  - If the room was paused, it remains paused.

### G) Manually opening a new media file while shared playlists are enabled
- If the file exists in the shared playlist:
  - Treat this as selecting that playlist item.
- If the file does **not** exist in the shared playlist:
  - Open it locally without modifying:
    - Shared playlist contents
    - Shared playlist selection
    - Room playstate
- If a later playlist update makes the intended playlist item available:
  - Syncplay may automatically switch back to the playlist item to restore shared intent.

Opening files outside the playlist while Syncplay is running is generally discouraged, except when correcting filename or availability mismatches.

---

## Initial playlist selection on join

When joining a room, the **first playlist selection received** must **not** reset playback position.

Rationale:
- The room may already be mid-playback.
- Resetting to 0:00 would be highly disruptive.
- The correct behaviour on join is to converge to the room’s current state.

After initial join, later playlist selection changes use the normal selection semantics and reset playback position to 0:00. A receiving client must still classify a server-originated selection change as a **remote update**, not reclassify it as a fresh local user action.

---

## Design rationale

These behaviours are guided by the following principles:

- **Simplicity**  
  Cover the main use cases clearly rather than attempting to handle every possible edge case.

- **Consistency and predictability**  
  Identical observable circumstances should always lead to the same outcome.

- **Intentionality**  
  Explicit user actions should have clear, understandable effects.

- **Disruption minimisation**  
  Avoid changing the currently playing file or position mid-playback unless the user clearly requested it.

- **Functionality and focus**  
  Syncplay exists to help people watch together, not manage state.

- **Responsiveness**  
  Act on user actions promptly, and tell the user when what they asked for is not possible.

- **Privacy**  
  Avoid making it easy for users to share private information unintentionally, especially from the clipboard.

- **Compatibility**  
  Behaviour should remain stable across clients, servers, and media players wherever possible.

---

## Scope note

This section defines **intended behaviour**, not exact implementation details.

Implementation must:
- Respect existing protocol structure.
- Preserve backwards and forwards compatibility.
- Prefer configuration switches over silent behavioural changes.
- Avoid coupling behaviour to media-player-specific quirks where possible.

When behaviour must change, it should be done intentionally and documented here.


## Behaviour matrix (summary)

The table below summarises the intended effects of common user/system actions.
“Room state” refers to the shared paused/playing state and playback position.

| Action / Event | Shared playlist contents | Playlist selection | Seek position | Pause / play toggle |
|---------------|--------------------------|--------------------|---------------|---------------------|
| Launch Syncplay (alone, no media) | No change | No change | 0:00 | Paused |
| Launch Syncplay (alone, media specified) | +Add file (if playlists enabled) | Select file | 0:00 | Paused |
| Launch Syncplay (room already active) | No change | No change | Sync to room | Sync to room |
| Join room (playlist enabled) | No change | Sync to room selection | Sync to room | Sync to room |
| Join room (playlist disabled) | No change | No change | Sync to room | Sync to room |
| Select playlist item | No change | Change selection | Reset to 0:00 | No change |
| Reach end of file (playlist enabled) | No change by default; completed item may be removed if watched auto-removal is enabled | Advance to next | Reset to 0:00 | Auto-play\* |
| Manually open file (in playlist) | No change | Change selection | Reset to 0:00 | No change |
| Manually open file (not in playlist) | No change | No change | No implicit seek | No change |
| Playlist updated remotely | Replace playlist | No implicit change | No implicit seek | No change |

\* Auto-play after end-of-file is gated by readiness and room state; see notes below.

---

## Configuration flags affecting behaviour

The following configuration options influence how the above rules apply.  
Behaviour should always be interpreted **in combination with these flags**.

### Shared playlists
- **Shared playlists enabled**
  - Playlist contents and selection are synchronised.
  - End-of-file advancement applies.
  - Opening a file may interact with playlist state as described above.
- **Shared playlists disabled**
  - Playlist contents and selection are local-only.
  - End-of-file does not advance shared state.
  - File opens are treated as local actions only.

> This flag is the primary switch determining whether playlist-related behaviour applies at all.

### Readiness / auto-play gating
- If readiness tracking is enabled and one or more users are marked “not ready”:
  - Automatic playback (e.g. after end-of-file advance) should be suppressed.
- If readiness tracking is disabled:
  - Auto-play may proceed immediately when advancing the playlist.

### Initial sync vs explicit actions
- On **initial room join**, the first received playlist selection:
  - Does **not** reset playback position.
- On **explicit user actions** (e.g. clicking a playlist item):
  - Playback position **does** reset to 0:00.

This distinction is intentional and exists to minimise disruption when joining an already-playing room.

### Local watched detection
- A client's own genuine EOF may mark its local file as watched when watched handling is enabled.
- A remote pause, seek, or reconciliation caused by another client reaching EOF must not by itself be reclassified as that client's own EOF.
- For an ambiguous transition near the end of a file, watched detection should require evidence of actual local playback near EOF. Merely opening or seeking to the end and remaining paused is not sufficient evidence.
- Qualifying near-EOF playback may accumulate across separate periods; it does not need to be continuous. Time spent paused or outside the qualifying near-EOF region should not count.
- Exact timing thresholds are implementation details unless intentionally promoted to behaviour requirements.

### Watched playlist removal
- Automatic removal of watched playlist items is disabled by default.
- When enabled, removal happens only after an EOF-derived transition has settled on the expected next playlist item.
- If a safe transition cannot be confirmed, the playlist is left unchanged.
- Local watched state by itself must not alter room playstate, seek position, or playlist selection.

### Media-player capability limits
- If the media player cannot seek accurately or load a file immediately:
  - Syncplay should converge to the room state as soon as practical.
  - Temporary divergence is acceptable but should be corrected once possible.

This is a compatibility concern rather than a behavioural preference.

---

## Notes on auto-play and disruption minimisation

Automatic play/pause transitions should be treated conservatively:

- Syncplay should avoid toggling play/pause unless:
  - The user explicitly requested it, or
  - It is a clearly expected outcome (e.g. end-of-file advance with all users ready).
- File changes should **not** implicitly toggle play/pause.
- Playlist selection changes should preserve the existing play/pause state.

If Syncplay cannot perform an action as expected (e.g. file unavailable), it should:
- Prefer doing nothing over doing something disruptive.
- Notify the user where appropriate so intent is clear.

---

## Maintenance note

This matrix and the associated rules describe **intended behaviour**, not strict implementation requirements.

When modifying code that affects any row in the table:
- Confirm which cells change.
- Ensure changes are intentional.
- Update this table if the behaviour is deliberately altered.
- Prefer configuration flags over silent behaviour changes.
