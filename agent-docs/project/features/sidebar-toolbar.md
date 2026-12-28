# Optional sidebar toolbar

**Use sidebar toolbar** in Settings → Appearance moves navigation and tools
into the native macOS vertical sidebar. The profile preference
`helium.browser.sidebar_toolbar` defaults to false. Place this toggle above
**Show toolbar**. While enabled, hide **Show toolbar** in Appearance and
in the sidebar context menu, including empty footer space. Turning the
toggle off restores both controls and the saved toolbar mode. See the
[drop and visibility checks](../builds/2026-12-16-toolbar-followups.md)
for the sidebar toolbar patches.

## Header and footer

Keep one header row on either side. From the left, place the window controls,
sidebar toggle, Tab Search, flexible space, Back, Forward and Reload or Stop.
Respect hidden controls. Raise the minimum sidebar width to fit the visible
controls and restore the saved width when it fits. Hide the Back and Forward
divider if either button is absent or an enabled arrow is hovered or focused.

In the Views header, keep the sidebar pin at child index zero with flex
priority 1, the same as Back and Forward. A zero priority triggers a
[diagnostic dump during first window creation](../builds/2026-12-15-sidebar-pin-flex.md).

On either side, keep the pinned sidebar’s drag target below the 52-point
header so clicks reach Close, Minimize and Full Screen. The 10-point top
inset applies only to a right sidebar with the toolbar outside it.

Right-click or Control-click Back, Forward or Reload to open the same native
commands as the top toolbar, followed by **Customize Toolbar**. Group it with
**Show full history** below the page list. Keep a separator after the reload
commands and after private history entries when **Show full history** is
absent. Disabled arrows offer **Customize Toolbar** alone.

Both rows share flat 32 × 32 pt buttons with 6 pt corners. The
[aligned grid](../builds/2026-12-15-sidebar-toolbar-alignment.md)
uses 10 pt outer margins so the first footer slot, Standard tab favicons
and Close share a centerline 26 pt from the leading edge. Reload and the
menu share the opposite centerline. The first visible sidebar tool starts
at the trailing edge of the native window controls’ tracking area. Offset
the Extensions puzzle piece 1 pt right within its slot in both the
sidebar footer and the glass top toolbar.

Pack a single row from the left and keep the main menu at the right. Count all visible actions including the menu, use the fewest
rows that fit and round the average row length up. Fill every row to
that length except the last. Spread the first row evenly across the
available width and reuse its column centers on every row. Keep the menu
at the far right of the last row. For example, 11 buttons at six per row
split 6 and 5. The second row uses columns 1–4 and 6, leaving column 5 empty. At the same
capacity, 13 buttons split 5, 5 and 3. Only the last row has gaps.

Share the [toolbar order](trailing-toolbar-controls.md#unified-order) with
the glass toolbar. Use the same slots for layout and drag reordering. Keep the placeholder
in its current slot until the pointer passes the midpoint by 3 pt, or
crosses the row boundary by 3 pt. Use one native highlight for the drop
target and hover, covering the full 32 × 32 pt button with 6 pt corners.
Follow the dragged button through landing, then switch to the button
under the pointer without clearing the highlight in between. Keep
the footer window at a constant size through drag and landing, including
the 10 pt drop area around the grid. Outside a drag, only visible button
slots take toolbar input. Dragging blank space moves the window and
right-clicking it opens the sidebar menu. This includes gaps and unused
cells on short rows. Leave the resize handles active at the perimeter.

When a neighboring action wraps forward during reordering, slide it
horizontally out through the right edge and in from the left on the
next row. Reverse both directions when it wraps back. Clip the glyph
at the sidebar edges and switch rows only while it is fully outside.
Keep the dragged image and its drop highlight independent of this path.

Leave 10 pt above the first button row and below the last one. Overlay
the [scroll edges](sidebar-footer.md#scroll-edges-and-internal-padding--november-11-2026)
inside the viewport. During unpinned reveal, clip both rows to the window
and move the window controls with them.

Open footer menus and popovers upward toward the page. Keep native context
menus and align the main menu’s icon column with the ellipsis. For Downloads,
Extensions and media, use a pointerless panel 4 pt above the button when
its center is less than 37 pt from either horizontal edge of the display’s
visible frame. Otherwise center the pointer on the button. Animate new
downloads into the footer from above and toward the page. Reveal and retain
the sidebar for programmatic popovers without changing its saved pin state.

## Editing the active tab

New tabs start with the editor closed. ⌘L reveals the sidebar, scrolls the
active tab into view and opens the editor. Entering an already active tab
shows Site Settings and the URL using the same Minimal URL preference as
the top toolbar. Selecting an inactive tab or dismissing the editor with
Escape keeps the favicon and title until the pointer leaves and reenters.
Escape that only clears a search scope keeps the editor open.

In a background window, keep the selected tab’s title and favicon. Clicking
that row brings the window forward without opening the editor or Site
Settings. Wait for a fresh pointer entry or keyboard traversal to the row
before previewing the URL. Restoring window focus alone does not count.
Leaving the window cancels a pending address click.

In Split View, clicking either sidebar half activates that pane, including
when returning from another tab. This also applies with the top toolbar.
With the sidebar toolbar enabled, hover over either visible half to see
that pane’s URL and Site Settings. Moving between halves leaves focus
unchanged. Click the label to activate its pane and edit its address in
one click. Keep the usual first-click selection behavior when returning
from another tab.

Use the press location to choose between Site Settings and editing on
release. Defer drag detection to Chromium. A long hold or a drag restores
the title and favicon and cancels the click. Preserve multi-selection.

Start the editor at the tab, retain its favicon and select the full URL.
When the address panel takes keyboard focus, keep the main browser window’s
traffic lights active. Let them dim normally when another window or app
takes focus, even if the address editor stays open.

On a labeled left tab keep the icon and text fixed, allowing the panel
to cross the window edge. If the display edge intervenes, animate the
whole panel inward with its padding intact. Align result icons and text
with the editor. Keep the shadow outside the sidebar clip. Respect Reduce
Motion. When space below is insufficient and there is more room above,
place results above with the first result nearest the input and arrow keys
moving in screen directions. Outside clicks dismiss editing in either layout
and reach their intended targets.

For a pinned tab on either side, expand the editor from the tile’s actual
bounds. Keep its favicon at full size and slide it into the result icon
column with the URL alongside. Hand off painting on the editor’s first
draw so the tile neither disappears early nor shows behind the rounded
corners. Restore the tile on dismissal without moving neighboring pins.

If suggestions arrive during the 180 ms expansion, keep the selected URL
visible and the input edge anchored as the list grows or shrinks. Continue
from the outline at the current animation time and finish on the original
schedule. Sampling the last displayed frame can briefly reverse the motion.

## Verification

Run `scripts/check-sidebar-toolbar-grid.py <source>
--arch <arch> --unified` and `scripts/check-native-toolbar.py <source> --arch <arch>
--centered-extensions`. Drag a pinned extension and a browser action through
each other’s positions. Hold near a boundary, cross it, then reverse. Check the order
after release and repeat across rows with a wrapped footer. Step through
both crossings to check that the displaced icon stays on a row center
and clips progressively at both edges.
Record through mouse-up and landing. The menu must stay on the same
pixel in every frame. Release over the target and sample the fill outside
the glyph to check that it never vanishes. Verify that dragging into the padding can reorder
buttons and that dragging the sidebar and window edges still resizes.
On each side, drag from the empty slot before the menu and check that
the window moves. Compare its right-click menu with the empty tab area.

Run `scripts/check-address-traffic-lights.py <source> --arch <arch>` in a
graphical session to compare the three native buttons during editing, in a
footer panel and after switching windows.

Run `scripts/check-native-address-morph.py <source> --arch <arch>` after
generating the build files. It changes two results to five and then three
with the list above and below the input. For visual review, click the
active tab’s URL and watch for the underlying tab flashing through.

Run `scripts/smoke-browser.py` with `--ui --settings` on both architectures.
The settings check verifies the default, enables the control and switches
it off again. For native review, exercise both mounting sides, pinned and
unpinned reveal, the fullscreen display edge, and a footer that wraps.
Check small pointer movements on both click targets, double-click selection,
Escape over and away from the tab, and immediate keyboard focus with ⌘L.
With two windows, hover the selected row in the background window and
click it. Check that the title remains until the pointer exits and returns,
then click the URL to edit. Repeat after switching apps while the URL is
visible, and with the pointer over the favicon.

[December 28 validation](../builds/2026-12-28-address-panel-traffic-lights.json)
covers the accepted address panel appearance, strict source comparison and
both architectures. Intel checks ran under Rosetta on Apple silicon.
