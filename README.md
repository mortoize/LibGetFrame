# LibGetFrame for original WotLK 3.3.5a

Independently maintained embedded library for original WoW 3.3.5a, build 12340.
The frozen baseline is NoM0Re/WeakAuras-WotLK's WotLK adaptation of LibGetFrame minor 76.
No automatic merge or sync from the modern mrbuds upstream is performed.

The baseline revision imports the original WotLK library unchanged. Revision 2 fixes
the demonstrated sibling-vararg stack growth and aborts failed coroutine scans without
publishing partial caches or false removal callbacks. It retains the original scanner,
depth limit, API and callback order; it contains no withdrawn scanner rewrite.

## Versions and source

Repository version: **76-wotlk.2-RC1** (RC prerelease). The genuine LibStub revision remains **76**.
Source: Source/WeakAuras/Libs/LibGetFrame-1.0. Exact source commit, provenance and payload
hashes: WOTLK_BASELINE.json. Current patch hashes: WOTLK_PATCH.json. API documentation: UPSTREAM_API.md.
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

Run `python -X utf8 -B Development/test_scan_frames.py` for full-library Lua 5.1
wide/deep/visibility/error/recovery/callback regressions. LIBGETFRAME_TEST_ARCHIVE
selects the actual installer ZIP. The Dec 11 stack-overflow evidence justifies this
fix; a different freeze without a dump is not thereby proved to have the same cause.

## RC download

[LibGetFrame-WotLK-76-wotlk.2-RC1.zip](https://github.com/mortoize/LibGetFrame/releases/download/v76-wotlk.2-RC1/LibGetFrame-WotLK-76-wotlk.2-RC1.zip) contains the six embedded library files only. Preserve the rest of WeakAuras and all WTF/SavedVariables. Genuine LibStub minor remains 76. Native raid/FPS acceptance remains pending.
