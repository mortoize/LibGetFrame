# LibGetFrame for original WotLK 3.3.5a

Independently maintained embedded library for original WoW 3.3.5a, build 12340.
The frozen baseline is NoM0Re/WeakAuras-WotLK's WotLK adaptation of LibGetFrame minor 76.
No automatic merge or sync from the modern mrbuds upstream is performed.

This first WotLK revision imports the original WotLK library unchanged. It contains no
Mortoize scanner rewrite and does not claim to fix a raid crash. Future fixes require
a demonstrated WotLK issue, supported caller reproduction and appropriate verification.

## Versions and source

Repository version: **76-wotlk.1**. The genuine LibStub revision remains **76**.
Source: Source/WeakAuras/Libs/LibGetFrame-1.0. Exact source commit, provenance and payload
hashes: WOTLK_BASELINE.json. API documentation: UPSTREAM_API.md.
Inherited GPL-2.0 licensing and original author notices are preserved.

Default branch: wotlk-3.3.5a. The old master and historical PR branches remain for history;
they are not installation sources for this WotLK line. The GitHub fork relation to
mrbuds/LibGetFrame is historical and does not define the WotLK runtime source.

## Installation

This is an embedded library, not a separate addon. Its files belong in
WeakAuras/Libs/LibGetFrame-1.0. Copy runtime contents only while the game is fully closed,
after backing up the existing library. Do not copy a modern standalone TOC or change
account/character SavedVariables. Restart the client afterward.

The baseline ZIP uses paths relative to Interface/AddOns. Native game acceptance is
separate from offline syntax, provenance and file-integrity checks.
