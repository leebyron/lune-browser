# Native chrome hover and fullscreen

The November 18, 2026 baseline was adopted in signed input `inputs/native-chrome-hover-1/macos` at `ae139acca1c433e899f08028cdb9485a1f741d2f`. It addresses [fullscreen header hover](https://github.com/leebyron/lune-browser/issues/39), window proximity, and [webpage fullscreen sidebar suppression](https://github.com/leebyron/lune-browser/issues/19). Published browser releases retain their frozen inputs.

## Behavior

- The side reveal distance is 16 logical pixels and retention is 128 pixels, extending inward past the revealed sidebar and outward from the window edge. Top reveal extends 4 logical pixels inside and 16 above the window edge. Retention extends 64 pixels below the glass and 64 pixels above a windowed content edge. Chromium DIPs correspond to AppKit points. Fullscreen's one-pixel rule below uses the physical backing scale. In **On hover sidebar**, the top rail reveals the toolbar above a visible
  sidebar within its horizontal bounds. The upper 52 points of the visible sidebar also reveal it.
- In both app and webpage fullscreen, any menu-bar or camera-safe strip above the available content is eligible for top reveal, together with one physical pixel inside that content. With no such strip, top entry uses the ordinary 4-point interior distance. The same 64-pixel retention below the header applies. Other screens remain excluded, and webpage fullscreen never gains side reveal.
- The active native window observes exterior movement through AppKit mouse monitors. Window-local events handle interior movement. Crossing a reveal boundary or changing window geometry schedules a cursor check. Moving the window beneath a stationary pointer must also reveal chrome. Deactivation removes the monitors. Fall back to 100 ms polling only if installation fails.
- A pinned sidebar alone never requests retention polling. Transient controls keep their editing, drag and menu holds. Skip delayed collapse when the native toolbar and eligible sidebar already target their resting states. Fullscreen menu geometry sampling remains independent. [Validation and measurements](../builds/2026-12-15-native-proximity.md)
- Webpage and extension fullscreen suppress the sidebar at its shared eligibility and native presentation boundaries. Side rails, traffic-light hover, direct reveal, saved pinning, menu/focus holds and stale animation state cannot expose a sidebar or its input hosts. Preferences remain unchanged, and ordinary windowed or app-fullscreen behavior returns on exit.
- In app and webpage fullscreen, Lune's floating toolbar and window controls follow the live bottom edge of the system menu bar. Only the part of the bar that covers the content window contributes an offset. The same calculation handles a bar that is always visible and a window that AppKit has already moved below the menu or camera area. Native fullscreen exit controls remain available.
- Pinned and floating sidebar surfaces extend to the top of the browser window. Their contents, controls, and input areas move down by the fullscreen clearance, and the sidebar surface fills the area above them.

## Source and validation

The original platform patches are `helium/ui/fullscreen-header-hover.patch`, `helium/ui/window-chrome-proximity.patch`, `helium/ui/content-fullscreen-chrome.patch`, `helium/ui/chrome-hover-distances.patch`, and `helium/ui/fullscreen-menubar-geometry.patch`. They are developed with quilt against the adopted sidebar-drag input, with temporary logging excluded from the patches.

`scripts/check-fullscreen-header-hover.py` compiles the production native geometry and sidebar eligibility methods with display/window fixtures. Cases cover 1x/2x scale, offset displays, menu-bar/camera gaps, initial and animated menu-bar offsets, changing visibility settings, the side and top reveal and retention boundaries, the one-physical-pixel fullscreen content rail, and content-fullscreen exclusion on either sidebar side. Existing DevTools, toolbar-mode and header-drag fixtures also cover the candidate. Intel fixtures execute under Rosetta.

The owner accepted the native arm64 behavior, then explicitly approved the final top 16/64 distances and 64-pixel space below the open toolbar. Complete zero-fuzz preparation reproduces the approved source and generated resources byte for byte. Both final browser builds, UI/Settings/artwork/browsing/persistence smoke checks, focused native fixtures and affected GN target checks pass; x86_64 executes under Rosetta. The complete source inventory is unchanged through both builds. See the [compact adoption evidence](../builds/2026-11-18-native-chrome-hover.json); detailed logs and timings remain under `.work/fullscreen-header/`.

The November 19 update narrows interior entry in `helium/ui/narrow-top-toolbar-reveal.patch` and matches it in the [website browser illustration](../../../website/spec/experience.md#browser-illustration). Paired builds, smoke tests, native hover fixtures, and windowed pointer checks pass. The [validation record](../builds/2026-11-19-top-toolbar-reveal.json) includes the observed boundaries and website checks.

The [November 21 sidebar update](sidebar-ui-polish.md#unpinned-sidebar-reveal) reuses the toolbar's top-edge geometry to reveal the unpinned sidebar within 112 px of either configured side.

The November 24 update synchronizes the sidebar toggle with the toolbar, gives
the visible sidebar header the native top reveal rail, and narrows the shared
interior rail to 4 points. The right toggle moves into its own trailing glass
unit on the toolbar. [Combined adoption evidence](../builds/2026-11-24-sidebar-toolbar-hover.json).

The fullscreen available-space follow-up measures the menu bar using its
Window Server level and bounds on the browser's current display. On macOS
27.2.1, AppKit's fullscreen window frame, content layout rectangle, and screen
visible frame stayed fixed during the slide. The old hide notification arrived
while the bar still covered the full top strip. Window Server geometry provides
the current overlap throughout the motion. Sampling runs faster near the menu
and while the overlap is changing.
[Core Graphics window metadata](https://developer.apple.com/documentation/coregraphics/cgwindowlistcopywindowinfo(_:_:)).

In the Apple silicon preview, 10-point pointer steps reproduced the jump
in 26.1128.1. The control moved up at the 40-point step, about 3.4 seconds
before the menu bar started to retreat. The preview held the controls through
the delay and followed the retreat. With macOS set to keep the menu bar
visible, AppKit placed the fullscreen window below the 30-point menu bar and
the controls stayed at their usual 8-point inset. Native checks also exercised
hidden toolbar and sidebar entry from the screen edge and the reserved strip,
the toolbar's 64-point retention, and the 128-point sidebar retention.
The arm64 browsing, UI, Settings, artwork, and persistence smoke checks pass.
The focused geometry fixture passes natively on arm64 and under Rosetta for
x86_64.

The paired adoption builds, smoke checks, and source identities are in the
[validation record](../builds/2026-11-28-fullscreen-available-space.json).

## Sidebar pinning animation

On macOS, ⌘S and the sidebar pin control use the same 200 ms slide as edge
hover. An opening sidebar uses the floating surface until the slide completes,
then attaches to the page. Unpinning slides it out when the pointer is away.
A second ⌘S during the slide reverses the motion. The animation uses Chromium’s
reduced-motion handling, and webpage fullscreen continues to hide the sidebar.

[Paired build and native checks](../builds/2026-12-02-native-sidebar-pin-animation.json)

## Sidebar backing

[Issue #65](https://github.com/leebyron/lune-browser/issues/65) showed two flat
grays in the pinned sidebar while the adjacent page pixel stayed white.
Using an opaque fill first stabilized app fullscreen, then exposed a difference
between windowed and fullscreen shades.

Settings → Appearance and Customize Lune share the **Sidebar opacity**
slider. The profile preference
`helium.browser.pinned_sidebar_opacity` runs from 0 to 100 and defaults to 70.
Both sliders omit endpoint labels and row backgrounds. Pointer input within
five CSS pixels of the 70% default snaps to that value, regardless of
track width. Dragging supports tenths of a percentage point. Keep that
precision when syncing and saving. Arrow keys move to the next whole
percent in the requested direction. From 65.4%, Left selects 65% and
Right selects 66%.
Customize Lune uses the current theme primary color for the thumb and
active track, with translucent versions for the rest of the track and ripple.
The shared slider and theme hue handles omit drop shadows. Keep keyboard
focus indicators visible.
Apply the same theme fill and opacity above the detached sidebar’s
page-sampling glass. Keep controls and reveal animation independent
of the fill.
Use a dedicated behind-window HUD material under the pinned strip. Keep
the neutral and toolbar overlays on the adjacent frame material. Recalculate
the split from the sidebar edge when resizing or switching sides, and let the
frame cover the window again when the sidebar detaches.

Tint Lune’s pinned glass with the current toolbar hue and saturation so
Light keeps its green and Dark keeps its blue as the fill changes. Custom
themes retain the shared glass accent. Leave the Native palette neutral.
At 0%, the tinted glass shows through without any solid fill. At 100%,
the solid backing completely covers the material. Repaint while dragging
without fading controls or changing layout.

In macOS app fullscreen, always paint the pinned sidebar with the solid
theme backing so the darker fullscreen backdrop cannot change its shade.
Keep the profile preference intact. Leaving fullscreen restores the current
slider value. The detached sidebar continues to use the slider over the page.

Resolve pinned and detached hover and selection from the owning theme’s hover and active
tab colors for the current window activation. Amplify the color difference
from the sidebar base before blending so the glass retains the palette hue.
Set the mean overlay channel to 136 in Light and 164 in Dark. Use a stronger
overlay for selection than hover. Keep the hover animation and
half-strength resting fill for grid tabs. In sidebar toolbar mode the
flat header, footer and New Tab use the tab hover color. On mouse-down,
increase its alpha from 38 to 52 out of 255. Keep the background, icon,
label, hit area and menu anchor at their resting sizes and positions. Show feedback
while a navigation button waits for long-press recognition.
Keep enabled toolbar symbols translucent black in Light and
translucent white in Dark. Start at the system secondary label opacity,
increasing to 72% on hover and 85% on press without reducing higher
system contrast. Preserve forced-color and high-contrast overrides. Run
`scripts/check-native-sidebar-theme.py SOURCE --arch arm64` for the color policy.

At full opacity, the Native palette uses `#EDEDED` in Light and `#252525` in
Dark, based on blank sidebar samples from Finder and Preview on macOS 27.2.1.
Browser-defined palettes use the native frame's tint strength over a fixed
neutral base. Resolve the color from the owning browser's appearance at paint
time. Refresh the paint policy before the unchanged-layout fast path. Detached
sidebars continue to use adaptive glass, and webpage fullscreen hides the
sidebar.

Run `python3 scripts/check-pinned-fullscreen-sidebar-backing.py SOURCE --arch arm64`
or `--arch x86_64` for the focused paint-policy fixture.

[Slider checks and backdrop measurements](../builds/2026-12-15-pinned-sidebar-opacity.md) ·
[Paired build and native color checks](../builds/2026-12-08-pinned-sidebar-color-parity.json) ·
[Initial fullscreen investigation](../builds/2026-12-07-pinned-fullscreen-sidebar-backing.json)

## Pointer ownership over the floating header

A visible toolbar owns the cursor and hover at its hit points. The page gets a
leave when the pointer moves onto the toolbar and resumes tracking on re-entry.
A left drag that began on the page still reaches it through release.
[Wheel forwarding](header-scroll-through.md) remains independent.

A page press can outlive its matching native mouse-up. The Cocoa renderer used
to treat ordinary movement as a drag in that state. `helium/ui/header-pointer.patch`
limits the exception to left drag and release events, checks the native hit
before restoring the page cursor, and ignores late cursor replies after leave.

[The AppKit regression](../../../scripts/check-header-pointer.py) simulates a
missing release and checks both hover isolation and drag delivery. In a wide
Settings window, reveal the toolbar over the search field and move along the
address bar. The page should lose hover and the inactive address bar should
keep the arrow. Hide the toolbar and the search field should regain the I-beam.

[December 10 validation](../builds/2026-12-10-header-pointer.json) records the
reproduction limits, source comparison and paired checks.
