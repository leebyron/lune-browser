# Floating Media Controls

## Native popover

The floating Media Controls icon uses the same 17 pt outer ring and semantic
interaction colors as Downloads. The play glyph distinguishes the two controls.
The native context menu includes the existing Cast option, the shared toolbar
pin or unpin command, and **Customize Toolbar**, which opens Customize Lune at
its Toolbar section. Pin state uses the existing Media Controls visibility
preference.

The toolbar button opens the shared AppKit popover with no visible heading.
Each session presents its title, artist, source, and available artwork. SF
Symbols identify the session's available transport and accessory actions.
Session metadata and controls resolve AppKit's semantic colors in the
popover's appearance. Previous and Next use `backward.fill` and
`forward.fill` SF Symbols. Both buttons appear if the session supports either
action. The unavailable action stays visible and disabled, and sessions with
neither action hide the pair. See the [paired track-button checks](../builds/2026-12-03-media-track-availability.json). The track controls and
concentric ten-second symbols use
14 pt artwork in 28 pt circles. Play and Pause use 20 pt
artwork in a 40 pt circle, with the Play triangle shifted slightly right.
The two glyphs scale out and in over 240 ms, following
[Picture-in-Picture](automatic-picture-in-picture.md). Transport buttons
use the shared hover and press timing. A lone Play/Pause
button sits at the trailing edge, vertically centered on the session
description.

The elapsed time, scrubber, and duration sit directly on the popover in an
18 pt row for media with a finite duration. Both clocks use shadowless
12 pt tabular digits in the native label color.
The elapsed clock is right-aligned in a column that reserves room for the full
duration. The scrubber draws a
continuous opaque AppKit system gray track beneath the played portion and
playhead, which use an opaque AppKit label color. The playhead and elapsed
time follow the pointer during a seek and settle to the media session's
reported position afterward. Live
sessions and sessions without position information omit the timeline row.
AppKit hairlines separate multiple sessions. Cast and caption controls remain
available where supported.

The December 3 arm64 preview passed strict patch replay and source parity,
browser and ChromeDriver compilation, and the UI and Settings smoke checks.
The AppKit artwork fixture compared the outer ring pixel for pixel at 1× and
2× for all three Media Controls icon aliases. Both ten-second rings stayed
within half a point of the button center at those scales. Right-click exposed
the Cast setting, **Unpin**, and **Customize Toolbar** in the AppKit menu.
An open-ended HTTP audio stream omitted the timeline and responded to Pause
and Play. The same stream and a seekable video appeared together in the
popover with a horizontal separator. The played portion, playhead, and
unplayed track kept identical rendered colors over light and dark page
backgrounds while the surrounding glass changed.
With the page holding seek acknowledgements, the native thumb followed four
distinct drag positions and the final seek reached the page.
The elapsed clock's rendered right edge stayed within half a point from
59:00 to 1:00:00.
With `tnum` enabled, 1:11:18 and 1:44:48 rendered at equal widths in both
clock columns.
The owner accepted the preview. See the [paired adoption checks](../builds/2026-12-03-media-playback-controls.json).

## Original floating toolbar support

Accepted candidate for [issue #15](https://github.com/leebyron/lune-browser/issues/15),
based on the reviewed issue #9 stack at
`83fba93ff1abb4b635f044be36a24d50365200bf`.
The signed platform head is
`41312cdfc8fa0ec20a49396fb3355c9a01024a8c` (tree
`795dbfb07e1e472c2e5c79006e6103f738b75fec`), imported locally as
`topic/media-toolbar-controls`. Root validation and documentation live on
`media-toolbar-controls`. No development lock, input tag, release, or update
feed has changed. The owner confirmed the control appears and requested
`play.circle` plus no gap before the next icon. The owner accepted the refined
preview on November 7, 2026 and authorized pushing the commits and closing #15.

## Change

The sidebar attachment path prohibited Media Controls even after its original
button moved into the floating action window. The controller now permits the
button when that host is attached and its preference is enabled. Attachment and
restoration reevaluate the policy, so an existing session becomes available
immediately and classic layout retains its original behavior.

The original media control moves before Home in the floating group; the saved
restore order remains unchanged. The toolbar records the concrete owning View
during construction: either the standalone Views button or the WebUI toolbar
host. It never casts the abstract MediaToolbarButton interface to a View.
The default, enabled Views backend is the one tested in the browser. The
experimental WebUI renderer remains disabled; its whole host can be ordered
safely, but its internal renderer layout and artwork are not converted or
runtime-accepted by this patch.

All three media vector-icon aliases map to `play.circle` through the existing
native renderer. This also changes Customize Toolbar's Media Controls icon.
It retains the existing 16 pt medium configuration and semantic interaction
colors. No new media button, service, timer, playback handler, or dialog is
introduced. Chromium's media controller continues to determine active, frozen,
paused/resumable, and open-dialog availability. Existing Show/Hide preferred-size
notifications resize the glass and input window.

The media control's floating trailing margin cancels BoxLayout's 2 pt
inter-child spacing. Its full hit target is preserved and directly abuts the
next control. Other gaps remain unchanged. The existing sole-button centering
keeps a media-only group circular; restoring the original toolbar restores the
saved margins.

## Verification

- Strict replay: 110 relevant patches across 59 source files, zero fuzz, final
  source byte parity. Platform patch lint passes.
- Full arm64 and x86_64 browser/chromedriver builds pass.
- UI/settings/profile-persistence smoke checks pass on the initial functional
  commit, `2992b61939566c5325445d343322893c8dbb3d5e`, on both architectures;
  Intel runs under Rosetta, not native Intel hardware.
- `scripts/check-media-toolbar.py` compiles the production controller methods,
  visibility policy, and floating ordering block against isolated manager/view
  fixtures. Both architectures pass preference changes, host attach/restore,
  active/frozen/open-dialog transitions, repeat calls, owner ordering, and
  observer teardown. It does not substitute for browser integration tests.
- `scripts/check-native-toolbar.py --symbols-only` passes both architectures,
  including all three media aliases, 1x/2x image bounds, and light/dark semantic
  colors. The full harness was also attempted twice on arm64; its unchanged
  short-click fixture reported zero delivered clicks and aborted before the
  symbol checks. No full gesture-harness pass is claimed for this candidate.

Live arm64 inspection with a local WAV/Media Session fixture verifies:

- Eligible playback reveals Media Controls before Home; a background session keeps
  the button available. Two playing tabs produce two independently controllable
  entries in the existing media dialog.
- Pause and Play change the actual audio element state. Paused sessions remain
  resumable. Closing one tab and ending the last session removes the button.
- The actual Customize toggle hides/restores the button immediately, including
  while media is playing. Its artwork matches the toolbar.
- A media-only group is a centered 36 pt circle. Ending the last session removes
  that group; starting another session restores it.
- Left pinned and right unpinned sidebars, classic-to-vertical restoration,
  fullscreen dialog opening, and Light/Dark/Device appearance switching work.
  The media popup stays anchored to the original control and the revealed
  header remains visible while interacting with its playback actions.

Existing toolbar drag/reorder implementation is unchanged. No new drag test or
experimental WebUI-toolbar runtime test is claimed. The preview is
`.work/media-toolbar/Lune Media.app`, with isolated profile and local test audio;
the paused dialog was left open for owner review.

The subsequent symbol/spacing refinement was rebuilt for both architectures.
Focused symbol and controller checks pass. Live arm64 inspection confirms
`play.circle` before Home with adjacent hit targets, working popup/Pause, and
unchanged centering in a media-only circular group. The broader lifecycle and
smoke coverage above belongs to the preceding functional commit.

Local logs and reports are under `.work/media-toolbar/`: `replay.json`,
`build-{Default,Intel}.json`, `symbols-{arm64,intel}.log`,
`native-arm64{,-retry}.log`, and `smoke-{arm64,intel}.json`.

```sh
python3 scripts/check-media-toolbar.py .work/chromium-158/macos/build/src --arch arm64
python3 scripts/check-media-toolbar.py .work/chromium-158/macos/build/src --arch x86_64
python3 scripts/check-native-toolbar.py .work/chromium-158/macos/build/src --arch arm64 --symbols-only
python3 scripts/check-native-toolbar.py .work/chromium-158/macos/build/src --arch x86_64 --symbols-only
```
