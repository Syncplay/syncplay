# Contributing to Syncplay

Thank you for helping to improve Syncplay. The main development team is just a few people working on it for free in their spare time. We review and test every pull request ourselves, so we can only take on a limited number and may be slow to respond. Following this guide makes it much easier for us to accept your work.

## Project priorities

**We prioritise maintainability over feature completeness.** Every addition has to be reviewed, tested, translated and supported on several platforms and media players for years to come. A useful feature may still be declined if it would make Syncplay harder to maintain. This is in line with our long-standing approach, as set out in [#315](https://github.com/Syncplay/syncplay/issues/315).

We are most likely to accept:
- bug fixes, especially for crashes, syncing problems and compatibility with current media players, operating systems and libraries;
- small, focused improvements to existing features;
- translations written or checked by someone fluent in the language.

We want to minimise:
- large changes, including rewrites, broad refactoring and restructuring of the project;
- features which add a lot of code or complexity for a small number of users, or which have a reasonable workaround;
- new dependencies;
- support for new media players, unless they are based on mpv and are likely to need little maintenance or testing;
- new distribution measures, such as additional package formats, installers, containers or build systems, including files to help others package Syncplay. These can become out of date, and people may expect us to test and maintain them, so we might not accept them. For example, we had to [drop support for AppImage and Snap](https://github.com/Syncplay/syncplay/issues/643).

Please open an issue and get agreement from a [Syncplay org member](https://github.com/orgs/Syncplay/people) before working on anything in the second list, including any new media player. Large pull requests submitted without prior agreement may be closed without a detailed review.

### Connections to other servers

Syncplay should only connect to syncplay.pl (to check for updates and list public servers) and to the Syncplay server chosen by the user. Anything which would contact another server needs agreement from a Syncplay org member first, with a strong justification and an explanation of how users would give their consent.

## Making a change

- Check whether an existing pull request already does it. If so, try commenting there first rather than starting again. If a pull request seems to have been abandoned, you can submit a different version or build on it, giving credit to the original author.
- Mention any relevant issues and pull requests in yours.
- Keep each pull request to one fix or improvement, and leave out unrelated cleanup or reformatting.
- Follow the style of the surrounding code.
- Keep Syncplay working on Windows, macOS and Linux, with and without the GUI, and with older clients and servers.
- Follow the [intended sync behaviour](docs/agent/sync-behaviour.md) for anything affecting playback, seeking, playlists, readiness or joining a room. The background is in [#315](https://github.com/Syncplay/syncplay/issues/315).
- Say in the pull request what you tested and on which platform and media player, and what you could not test.

## After you submit

We are sometimes too busy to respond quickly, so please be patient if you do not hear from us for a while. Small, well tested pull requests are the easiest for us to review. Larger changes may wait for a later feature release. We sometimes use labels to show why something is being held back. We may also merge a pull request and then make small changes to it ourselves.

## Using AI tools

You may use tools such as Claude, ChatGPT/Codex, Copilot and Gemini, but you are responsible for what you submit:
- say in the pull request whether you used AI. If you did, say which tool, how far you have reviewed the code yourself, and confirm that the guidance in this repository was followed;
- make sure the tool follows [AGENTS.md](AGENTS.md), which directs it to the more detailed guidance in `docs/agent/`. If your tool does not load it automatically, provide it yourself;
- read and understand every line, and remove any changes which are not needed;
- run Syncplay and test the change yourself. Do not rely on the tool saying that it works.

Translations should follow the [translation guide](https://github.com/Syncplay/syncplay/wiki/Guide-to-translating-Syncplay-into-another-language). AI translations must be checked by someone fluent in the language. Say in the pull request that AI was used, that the translations were checked manually, and who checked them. Leave out any text which has not been checked, as Syncplay will show it in English.

## Reporting security problems

Please do not report security problems in a public issue or pull request. Email dev@syncplay.pl or [report them privately on GitHub](https://github.com/Syncplay/syncplay/security/advisories/new).

## Further guidance

- [Development information](https://syncplay.pl/about/development/)
- [Installing Syncplay](https://syncplay.pl/guide/install/), including from source
- [Adding support for a new media player](https://github.com/Syncplay/syncplay/wiki/Guide-to-adding-support-for-a-new-media-player-to-Syncplay) (mpv-based players only)
- [Translating Syncplay into another language](https://github.com/Syncplay/syncplay/wiki/Guide-to-translating-Syncplay-into-another-language)
- [Issues where help is wanted](https://github.com/Syncplay/syncplay/issues?q=state%3Aopen%20label%3A%22help%20wanted%22)
