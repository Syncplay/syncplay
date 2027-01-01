# Syncplay Patch Workflow

**Status:** Patch creation, review, application, and verification process.  
**Overrides behaviour?** No. Behavioural acceptance criteria come from `sync-behaviour.md`.

Use this document when preparing or reviewing a patch. Do not duplicate behavioural rules here; load the relevant authority through `../../AGENTS.md`.

## 1. Confirm the patch target

- Work against the **live repository working tree**.
- Do not generate a patch against exported JSON/source snapshots, old handoffs, or stale copied files.
- If an old document or PR discussion suggests a bug, verify it still exists in the live code before fixing it.
- Check the current branch/rebase state so the patch does not accidentally revert newer work.

## 2. Identify what the change affects

Before editing, state which of these are involved:
- runtime behaviour;
- client/server responsibility boundaries;
- configuration;
- UI/console interaction;
- messages/translations;
- protocol compatibility;
- local filesystem/persistence;
- packaging/platform-specific code.

For behaviour-sensitive changes, identify the relevant scenario/invariant in `sync-behaviour.md` and classify the trigger as initial sync, explicit local action, expected system transition, or remote update.

If the intended change deliberately alters behaviour, update `sync-behaviour.md` rather than treating current code as the authority.

## 3. Inspect before editing

- Read the complete relevant function/class, not only the line reported in an issue.
- Search all call sites for behaviour-changing helpers.
- Search all references before renaming/removing a constant, field, message key, method, or config option.
- When changing how a value is displayed in a widget/model, search for code that later reads that displayed value back to perform an action; preserve the canonical value separately when display formatting is lossy.
- Check adjacent platform/UI/protocol branches before resolving a merge conflict; newer unrelated fixes must not be discarded.
- Prefer existing project helpers/patterns over adding parallel mechanisms.

## 4. Make the smallest coherent change

- Change only code required for the requested behaviour/fix.
- Avoid unrelated refactors, formatting churn, import cleanup, or translation cleanup.
- Keep separate concerns in separate commits when practical.
- Do not "fix" unrelated pre-existing problems merely because they were noticed; report them and handle separately unless they block the requested change.
- Preserve existing naming/style unless a rename is part of the necessary change.

## 5. Patch format for PyCharm

Producing a patch that can be pasted directly into PyCharm is a **hard requirement** when the user asks for a patch. Do not substitute a pseudo-diff, illustrative snippet, or list of edits.

Use a standard unified diff suitable for PyCharm's **Paste Patch from Clipboard** workflow.

Requirements:
- build the patch against the exact current base. If the user supplied current files specifically as the base, generate the diff from those files rather than from an older excerpt or stale upstream copy;
- paths relative to the repository root;
- valid `diff --git`, `---`, `+++`, and `@@` hunk headers;
- preserve the base file's indentation and unchanged context exactly;
- LF line endings in the patch;
- no smart quotes, ellipses, omitted sections, commentary, or wrapped diff lines inside the patch;
- enough unchanged context for reliable application;
- no unrelated whitespace-only changes or opportunistic reformatting;
- one coherent change per patch/commit unless the user explicitly asks to bundle them;
- when changing multiple files, provide one continuous unified diff that contains every required file change.

When the exact base files are available, **verify the patch applies before handing it over**. Prefer `git apply --check` against a scratch copy/repository containing that exact base, or an equivalent dry-run check. A syntactically plausible diff is not enough if PyCharm cannot apply it.

After verifying application, inspect the applied diff again and run the relevant syntax/compile checks.

If PyCharm cannot locate the files, first check that the diff paths match the repository layout. If a patch no longer applies after a rebase/merge, rebuild it from the current files rather than forcing stale line numbers or carrying old conflict resolutions forward.

## 6. Mechanical verification

Known low-cost checks from the repository root:

```text
git diff --check
python -m compileall syncplay
```

For a small patch, `python -m py_compile <changed .py files>` is also useful. When compatibility with the current minimum Python version matters, run the syntax check under that minimum; compiling under a newer interpreter does not prove compatibility with the declared floor. If the change intentionally raises the floor from 3.8 to 3.9, verify the coordinated version/build changes as part of the same change set.

Platform packaging and build commands change over time. Use the live `.github/workflows/build.yml` and current `ci/` scripts as the source of truth rather than copying platform commands into this document.

Use the checks appropriate to the touched files:
- compile changed Python modules with the supported interpreter where practical;
- run relevant automated tests/checks if present;
- search for obsolete names after renames/removals;
- check for unused imports or unresolved references introduced by the patch;
- inspect the final diff for accidental edits;
- for message changes, follow the duplicate-key and placeholder checks in `i18n.md`.

Do not claim a test was run if it was only reasoned about.

## 7. Behavioural smoke tests

Choose tests from the behaviour actually touched rather than running a generic checklist blindly.

For sync/playlist changes, typical cases include:
- join an active room and converge without resetting it;
- join a paused room and preserve the room pause state;
- explicit playlist selection starts the selected item at 0:00 without an unintended play/pause toggle;
- remote playlist/state updates do not become fresh local actions;
- EOF advance follows `sync-behaviour.md`, including readiness/autoplay rules;
- missing local files or alternate local paths do not cause unexpected shared-state changes.

For local persistence/filesystem changes, also test:
- missing/corrupt local state;
- permissions/locked files where relevant;
- GUI and console/no-GUI safety;
- safe behaviour when the feature is disabled.

For protocol changes, test new-client/old-server and old-client/new-server combinations where practical.

For cross-platform changes, test on at least one supported platform and explicitly reason about/check the affected platform-specific branches; test additional platforms when the risk justifies it.

## 8. Suggest a Syncplay-style commit title and changelog credit line

For each coherent patch, suggest a commit title unless the user asks not to. When the relevant PR, issue, author, and reporter are known, also provide a changelog-ready version with Syncplay-style attribution.

Prefer the style used by Syncplay's maintained history and [public changelog](https://syncplay.pl/changelog/):
- short, descriptive, sentence case;
- usually start with an action such as `Fix`, `Add`, `Improve`, `Support`, `Restore`, `Avoid`, `Update`, `Remove`, or `Do not`;
- describe the user-visible or maintenance outcome rather than the implementation mechanism where practical;
- no Conventional Commit prefixes such as `feat:` or `fix:` unless the repository deliberately adopts them;
- avoid vague titles such as `Update client.py`, `Changes`, or `Misc fixes` when a more informative title is possible;
- keep one main idea per title.

Keep the Git commit subject concise. Do not normally stuff contributor attribution into the subject just to make it look like a changelog entry. Instead, when attribution information is available, provide a separate changelog-ready line using the recent Syncplay pattern.

Preferred attribution forms:
- PR implements the change and resolves a reported issue: `Fix ... (#777 by @soredake, resolving #769 reported by @soredake)`
- PR implements the change without a linked issue: `Fix ... (#767 by @Namyts)`
- Maintainer implements the fix directly for a reported issue: `Fix ... (@Et0h, resolving #770 reported by @RineshZzz)`
- Relationship is relevant but not a direct resolution: use wording such as `relating to #...` rather than claiming `resolving`.
- If earlier or additional contributors materially contributed, credit them separately with wording such as `following earlier work in #... by @...`, `based on code suggested by @...`, or `with additional work by @...` as appropriate.

Use the actual GitHub roles rather than guessing from discussion participation:
- `#<PR> by @<author>` identifies the pull request and its author;
- `resolving #<issue> reported by @<reporter>` identifies the issue and the person who opened/reported it;
- credit both even when the same person authored the PR and reported the issue;
- do not describe an issue as resolved unless the change genuinely resolves it;
- preserve multiple issue/reporting credits when they are materially relevant, but do not turn the entry into an exhaustive discussion history.

Examples of commit subjects:
- `Fix automatic reconnection after server timeout`
- `Support mpv version strings containing a v prefix`
- `Improve invalid TLS certificate error message`
- `Avoid blurry Windows installers`
- `Add manual reconnect button to File menu`

Example changelog-ready forms:
- `Fix automatic reconnection after a server timeout, including cases occurring after a PC wakes from sleep (#777 by @soredake, based on code suggested by @Et0h, resolving #769 reported by @soredake)`
- `Restore TLS compatibility with pyOpenSSL 26.2.0 (#775 by @Et0h, resolving #774 reported by @gavtroy)`
- `Fix M3U8 playlist loading by skipping comment and metadata lines beginning with # (#767 by @Namyts)`

## 9. Review the result as a change set

Before considering the patch ready:
- compare the final diff with the stated goal;
- confirm no behaviour authority was contradicted;
- confirm newer master/rebase changes were preserved;
- confirm defaults keep old behaviour unless an intentional change was agreed;
- confirm no new dependency or unsupported Python feature slipped in;
- confirm user-visible text and UI method signatures are valid where touched.

## 10. Report verification and documentation impact

When handing off a patch/review:
- name the project documents materially relied upon;
- state which behavioural scenarios changed or were verified;
- state what was actually tested and what remains unverified;
- note any separate issue discovered but intentionally left out of the patch;
- include the suggested Syncplay-style commit title for the patch;
- update `decisions.md` when the work establishes a durable design choice that future contributors would otherwise need to rediscover.

The goal is a small patch whose behaviour and verification are easy to reason about.
