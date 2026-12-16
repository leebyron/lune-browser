# Unified toolbar order

## Adoption on Chromium 159.0.8154.108

The owner accepted the arm64 preview. For future main builds, input
`inputs/unified-toolbar-1/macos` selects platform
`1935a12510e5d10a7d79706e3795ea6cab4bd3a7`. It retains the .108 Core,
archive reconstruction and all intervening platform work. The only
platform changes are the 18 patches appended to the series and their order.
This supersedes the preview limits below for .108. Frozen releases are unchanged.

Full zero-fuzz preparation produced 573,114 files. Exactly 35 differed
from the .108 baseline. All 35 matched the isolated replay. Of those, 31
matched the .59 preview directly. Replaying the independent baseline
changes to the two extension files, Mac frame and native materials on top
of the preview gave identical results for the remaining four. Both builds
matched the preview’s 15 generated toolbar JavaScript and Mojo files.

The browser and driver built for each target. UI and settings smoke
passed natively on arm64 and under Rosetta for x86_64. The grid and order,
native symbol and media fixtures passed on both architectures after adding
stand-ins for the browser window and symbol cache. The stand-ins exercise
cache keys and lookups without validating eviction.

| Target | Lune Framework SHA-256 |
| --- | --- |
| arm64 | `1bf68cc457fcad0f488fc2461bf563e8ba187565d1cbca5be0e6a8f9c3220145` |
| x86_64 | `e104830a71c434f0a320c49d82d681516137b69e2a5b9ffe251154bcdd9e2a1f` |

On the .108 arm64 app, verified managed extension pins, keyboard moves
in each placement, media activation on release and media reordering.
The first media run did not verify dismissal after Escape. A repeat
explicitly dismissed the popup with a page click before starting the drag.
Temporary extension and Downloads anchors appeared and cleared without
pin changes in both placements. Repeated the separated-extension toggles
below with the footer and a 2,100 pt glass window. The icons faded locally
and the dots stayed fixed over 417 footer and 128 glass frames.

## Original preview

Local arm64 preview on Chromium 159.0.8154.59, following the
[sidebar checkpoint](2026-12-15-sidebar-toolbar-alignment.md) at
`5f07ac595a91be9f49457c0f01a55dc66b39092a`. The exported platform patch
`helium/ui/unified-toolbar-order.patch` has SHA-256
`f73e5ae40806616dd606d04b1c6147c14341b66b6ea688f53fd4c4edc4d80770`.

| Arm64 build | SHA-256 |
| --- | --- |
| Lune Framework | `8769409dced598c52ae255fe4f8ddc982cab42454930376c1207474c4bdde513` |
| resources.pak | `a5724165ef57db93db2f490c25f90a9d6b06f0a46be0285eedf6ae3577743e0b` |

All 28 touched paths matched when applying the platform changes through
`922fe2378` before and after the preview patches with zero fuzz. Run
`scripts/check-sidebar-toolbar-grid.py <source> --unified --arch <arch>`.
The grid, row transitions, moves between all pairs of six sample items
and stale-key rejection passed on arm64 and x86_64 under Rosetta.
Browser input adoption and the paired browser builds remain separate.

## Native checks

Use a disposable 320 pt sidebar and three unpacked local extensions named
Amber, Blue and Coral. Pin Downloads, Bookmarks and New Incognito Window.

- In the initial integrated preview, drag Amber between Bookmarks and New
  Incognito Window, then the launcher between Downloads and Bookmarks.
  Hide and restore the launcher. The pins stayed visible. Add seven more
  actions and drag Blue from row one to row two. Switching to glass preserved
  the mixed sequence. Holding Extensions for 1.5 seconds opened the popup
  only on release. Customize Toolbar listed all three names alphabetically
  with 32 px images. Toggling Blue off and clicking its row to restore it
  changed the toolbar. Reset retained the three pins.
- In the revised preview, drag Downloads before Amber in glass and drag
  Extensions between Bookmarks and New Incognito Window. Narrow the window
  from 1400 to 980 pt. Downloads, Amber and Main Menu remained. Widening,
  switching to the sidebar and restarting restored the complete sequence.
  The saved list matched across the restart.
- With Extensions hidden, use Customize Toolbar to unpin all three, then
  pin Blue and Amber. The empty group disappeared and returned with Blue
  alone, then Amber and Blue in their saved positions.
- With Downloads unpinned, download a five-byte local file. Drag the
  temporary Downloads control from the trailing slot to the leading slot.
  Its position was saved and the two browser pins stayed unchanged.
- Move Profile between Amber and Blue, drag Home to the leading position,
  then hide and restore Home. Confirm the saved list and visible slots.
  An initial gesture lost foreground activation and a fixed delay read
  old preferences. The repeat activated the test browser before each drag
  and waited for the preference write. Both positions persisted.
- Arm64 UI and settings smoke passed.

## Complete rows and toolbar input

The next arm64 build added two local patches to the unified order preview.
All changes replayed with zero fuzz and matching source bytes. The standalone
grid and ordering checks passed on arm64 and x86_64 under Rosetta.

| Input or output | SHA-256 |
| --- | --- |
| sidebar-complete-rows.patch | `3aef8bd2533a6ef25376d20c6939ebb3bf759a9051811dc7290749a782474fa0` |
| floating-toolbar-input.patch | `633787e7cafedccd06d3e2b3f2a7779042ec5d911a88022eaf72c4df5546b08b` |
| Lune Framework | `60f1d5c9a79891dc87ad63ec892747274bb034de258e5009a320c7719edfc24d` |

- Play a looping local audio file with browser output muted. Holding Media
  for 1.5 seconds kept the popover closed until release. Dragging Media
  from eighth to first saved the order without opening a popover.
- Control-F5 and Command-Right moved the launcher past Amber in the
  sidebar. In glass, three Right presses followed by Command-Right moved
  Coral past Downloads. Both saved orders matched. Escape returned letter
  input to the page. Early runs lost foreground focus, so the repeat sent
  the key sequence directly to the test browser.
- In a disposable profile, set Blue's ExtensionSettings toolbar_pin to
  force_pinned via Chromium's local test policy provider. Customize showed
  Blue checked and disabled. Clicking it had no effect. Coral could be
  pinned. Command-Right left Blue in place and Command-Left moved Amber.
- Start a window drag in blank sidebar space. Verify the window moved,
  then reposition it under the held pointer. Captures of Downloads in
  the footer, the sidebar toggle and a glass extension showed no hover
  fill during the drag. Each highlighted after release and pointer motion.
- At 240 pt, 12 actions plus Main Menu occupied 5, 5 and 3 slots.
- UI and settings smoke passed with a 180-second timeout for session
  deletion. Two runs timed out during shutdown at the usual 60 seconds.

## Extensions launcher default

Added `extensions-launcher-default.patch` (SHA-256
`3ca44aa3720e3d74e52ec1b278ed38c38876537fdd3bd36cedcd1e256a37590c`).
The arm64 framework SHA-256 was
`4146d9804b15844ad32836fa8801f581a33d9f72e50d63205e7da8928949a57a`.
Zero-fuzz replay and source comparison passed. UI and settings smoke
passed with the same extended session deletion timeout.

With no launcher preference, Amber, Blue and Coral appeared in both
placements without the launcher. Enabling it added the puzzle piece.
Reset to default hid the launcher and preserved all three extension pins.
The existing review profile retained its explicit launcher pin and the
5, 5 and 3 layout across restart.

## Motion and popup response

Record the footer and glass toolbar with three pinned local extensions,
Extensions, Downloads, Home, Split View, Profile and Main Menu. Drag the
first extension to the end, then toggle Downloads. Intermediate frames
showed the displaced buttons moving together. In glass, the controls on
the right stayed still as the strip changed width. In a wrapped footer,
Profile crossed the clipped side edges to enter the previous row.

Time from posting mouse-up to observing a new on-screen window, three
trials per placement on arm64 before the temporary anchor adjustment.
The sample extension displays a small local HTML document. These timings
include window creation and polling, and depend on machine load.

| Action | Footer (ms) | Glass (ms) |
| --- | --- | --- |
| Profile | 40, 34, 41 | 50, 53, 29 |
| Extensions | 74, 39, 45 | 66, 46, 35 |
| Pinned extension | 113, 123, 118 | 119, 115, 113 |

The previous footer launcher took 150, 108 and 128 ms. Profile and the
sample extension showed no clear improvement in window creation time.
No popup opened on press. The glass repeat counted newly opened windows
separately from previous popups closing during the press.

## Temporary toolbar anchors

In a disposable profile pin Amber, Blue, Bookmarks and New Incognito
Window. Keep the launcher, Coral and Downloads unpinned. Open Coral and
Downloads separately through Command-/ with an empty download history.
Compare the toolbar before, during and after each popup. Check both pin
lists after closing each one.

The first run exposed an incorrect Downloads arrow and missing anchors
in narrow glass. On the corrected build the footer showed each temporary
button in slot five and Downloads pointed to its center. At 1,000 pt
window width, glass temporarily displaced Bookmarks in slot three. At
1,400 pt it added a fifth action. Both popups opened by their icons and
dismissal restored the original controls and pin lists in all six cases.
The wide run was repeated separately after foreground focus changed.

The final arm64 framework SHA-256 was
`246c47a59af76d33e24a1e186bf3108ef779eb93570eb1bf4b7583973e1000c9`.
UI and settings smoke passed with the standard timeout. Zero-fuzz replay
and source comparison passed for the full local preview stack.

## Pin transitions and glass edges

Tested the arm64 preview on macOS 27.2.1 in a 2,100 pt window with
Customize Toolbar open and all nine buttons visible. Toggled Downloads,
Amber, Home, Split View and Profile off and on in both placements.
Repeated the first four pairs with Main Menu hidden and either Profile
or Coral last. Inspected frame sequences for moving neighbors and the
glass width. Measured the centers of the three dots or the last glyph
in a fixed screen crop. Before the viewport change, the dots shifted or
clipped in 37 of 254 glass frames. No whole-pixel horizontal movement
was detected in the final recordings.

| Last button | Glass frames | Footer frames |
| --- | ---: | ---: |
| Main Menu | 222 | 428 |
| Profile | 175 | |
| Coral | 170 | |

The left edge still varies during motion. In the nine-button glass run,
the median gap from the glass outline to Amber artwork was 10.5 pt.
Among 86 frames with changed edge or icon positions during neighboring
toggles, 57 were within 1 pt of 11 pt. The observed range was 2–24.5 pt.
When Amber itself changed, the leading artwork gap ranged from 5.5 to
12.5 pt. These are screen measurements at 2× with separate AppKit and
Views drawing, not a guarantee of frame synchronization.

After a focus interruption, repeated the glass drag from first to last
reorderable slot and verified temporary Coral and Downloads popups,
dismissal and unchanged pins. Arm64 UI and settings smoke and local
zero-fuzz replay with byte comparison passed.

| Preview input or output | SHA-256 |
| --- | --- |
| `toolbar-pin-transitions.patch` | `98aec266b4415fd6b0bb43e3367ca891baec3c020c3d85ee7745e1bd13b64099` |
| Lune Framework | `a5cbd61df259f2a8e0032e2c136fec56b8f716242dd11295eba08fc711916cd1` |

## Separated extensions

On the previous build, place Amber and Blue first, then Extensions,
Downloads, Home, Split View, Profile, Coral and Main Menu. Unpinning
Coral sent it across five unrelated buttons toward Blue in both placements.

With `toolbar-slot-fades.patch`, recorded Customize Toolbar toggles for
Coral, Blue and Downloads off and on in the footer and a 2,100 pt glass
window. Both extensions stayed beside their own slots and faded locally.
Main Menu stayed stationary across 210 glass frames and 412 footer frames.
Verified drag in both placements, footer wrapping and temporary Coral and
Downloads popups in both placements with unchanged pin lists.

Local zero-fuzz replay and byte comparison passed. Grid and order checks
passed on arm64 and under Rosetta. The default smoke invocation detected
the intervening main update to 159.0.8154.108. Arm64 UI and settings smoke
passed with `--chromium-version 159.0.8154.59` matching this preview.
No adoption on the newer Chromium input has been validated here.

| Preview input or output | SHA-256 |
| --- | --- |
| `toolbar-slot-fades.patch` | `738d40e01ac4453d8a28c52310833935ad75abf42a9dceee3ce94f043dbbae52` |
| Lune Framework | `0a98cb439bcdad9de075e3ba2e4366959350fa4a469ef43f647ad41d36057f05` |
