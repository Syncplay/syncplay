<!---
# Copyright (C) 2019 Syncplay
# This file is licensed under the MIT license - http://opensource.org/licenses/MIT

# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:

# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.

# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
-->

# Syncplay
![GitHub Actions build status](https://github.com/Syncplay/syncplay/workflows/Build/badge.svg)

Solution to synchronize video playback across multiple instances of mpv, VLC, MPC-HC, MPC-BE and mplayer2 over the Internet.

## Official website
https://syncplay.pl

## Download
https://syncplay.pl/download/

## What does it do

Syncplay synchronises the position and play state of multiple media players so that the viewers can watch the same thing at the same time.
This means that when one person pauses/unpauses playback or seeks (jumps position) within their media player then this will be replicated across all media players connected to the same server and in the same 'room' (viewing session).
When a new person joins they will also be synchronised. Syncplay also includes text-based chat so you can discuss a video as you watch it (or you could use third-party Voice over IP software to talk over a video).

## What it doesn't do

Syncplay is not a file sharing service.

## Contributing

Bug fixes and small, focused improvements are welcome. We prioritise maintainability over feature completeness, and want to minimise large changes and new distribution measures (such as additional package formats), so please open an issue to discuss these before starting work.

See [CONTRIBUTING.md](CONTRIBUTING.md) for more information. If you use AI coding tools then make sure they follow [AGENTS.md](AGENTS.md).

## Development

Syncplay is a Python 3 application managed with [uv](https://docs.astral.sh/uv/); install uv and run:

```sh
uv sync --all-extras --dev                    # runtime, GUI and development dependencies
uv run syncplay                               # start the client
uv run syncplay-server                        # start a server
uv run python -m unittest discover -s tests -v # tests
uv run ruff check .                           # lint
```

`uv sync --locked` reproduces the committed versions and `uv sync --all-extras` is only needed for the GUI; the server runs on the base dependencies alone.

Release artifacts are built with PyInstaller from `build.spec`, which produces a `dist/syncplay` folder (Windows, Linux) or a `Syncplay.app` bundle (macOS). `ci/win-create-nsis.py` turns that output into the Windows installer, `ci/macos-deploy.sh` builds the dmg, and `ci/deb-script.sh` with `ci/deb-server-script.sh` build the Debian packages from the `GNUmakefile` install target.

The version lives in `syncplay/__init__.py` and is read from there by the build and the packaging scripts; bump it in that one place.

## License

This project, the Syncplay released binaries, and all the files included in this repository unless stated otherwise in the header of the file, are licensed under the [Apache License, version 2.0](https://www.apache.org/licenses/LICENSE-2.0.html). A copy of this license is included in the LICENSE file of this repository. Licenses and attribution notices for third-party media are set out in [third-party-notices.txt](syncplay/resources/third-party-notices.txt).

## Authors
* *Initial concept and core internals developer* - Uriziel.
* *GUI design and current lead developer* - Et0h.
* *Original SyncPlay code* - Tomasz Kowalczyk (Fluxid), who developed SyncPlay at https://github.com/fluxid/syncplay
* *Other contributors* - See http://syncplay.pl/about/development/
