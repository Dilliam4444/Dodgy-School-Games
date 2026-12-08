# Dodgy School Games — Arcade v2.2

## What's included

- **349 bundled, self-hostable HTML5 game entries** from all 10 independently redistributable project packs provided previously: 114 Retro Collection games; 100 Arcade 100 games; 100 HTML Games Hub games; 28 Arcadia games; and 7 standalone games (HexGL, Pac-Man Canvas, Hextris, Clumsy Bird, A Dark Room, Tetris, Asteroids).
- **7 online games** as links to their original websites, not mirrored files.
- **2 additional installation cards:** UNDERTALE and DELTARUNE. These do not contain the commercial games; users can install their own legally obtained browser-compatible copies using the supplied \`SETUP_UNDERTALE.bat\` and \`SETUP_DELTARUNE.bat\` files.

Total: **358 catalogue entries** (349 bundled games + 7 online links + 2 optional setup cards).

## Password-protected game launchers

Both UNDERTALE and DELTARUNE cards now ask for an access password before opening. The password check is client-side and is not secure authentication or DRM. The public ZIP does not include either game: a correct password opens the game only if the user has installed an authorised browser-compatible build, otherwise it opens the installation instructions.

## Launcher

Kiwi-inspired dark directory, search, collection filters, favourites, recently played, responsive layout, in-game hover menu, return home, pause overlay, restart and fullscreen.

## Installation

Unzip \`Arcade_v2_1_Public.zip\`. On Windows, open the extracted \`Arcade\` folder and run \`START_ARCADE.bat\`. You need Python 3 for the local web server. Opening \`index.html\` directly may not work for HTML5 games using browser modules.

For UNDERTALE or DELTARUNE, you must separately obtain a browser-compatible HTML5 build which you have permission to use. Run the matching setup batch file and choose that build's ZIP or extracted folder. Native executables or \`.win\` game data are not browser-ready; no conversion is offered.

## Verification

The v2.2 build checks that all 358 catalogue entries and all directly referenced local HTML assets exist. JavaScript syntax and catalogue structure are validated as part of the GitHub Actions workflow. These tests are **not** equivalent to a full gameplay playthrough, and some games may need an internet connection for CDN resources. As a result, universal runtime compatibility cannot be guaranteed.

## Source licences and rights

Each original open-source project's licence files are preserved within its folder. Source repositories include https://github.com/NnopponS/100-games, https://github.com/shendds/100htmlgameshub, https://github.com/JeffreyHamilton6399/arcadia and the existing Retro Collection and standalone upstreams.

The separate personal/local build includes the user's previously supplied Undertale browser files and Fight Selector. Those commercial game files are **not** uploaded to this public GitHub release. No Deltarune game assets were supplied.
