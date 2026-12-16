# Optional sidebar toolbar

**Use sidebar toolbar** in Settings → Appearance moves navigation and tools
into the native macOS vertical sidebar. The profile preference
`helium.browser.sidebar_toolbar` defaults to false. Turning it off restores
the previous toolbar preference. The macOS patch is
`patches/helium/ui/sidebar-toolbar.patch`.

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

Both rows share flat 32 × 32 pt buttons with 6 pt corners. Match the active
tab’s 9 pt inset at the sides and below the footer. Pack footer actions from
the left and keep the main menu at the right. When wrapping, spread columns
evenly and keep the menu in the final column of the last row. Show the
separator only while tab content extends below the viewport. During unpinned
reveal, clip both rows to the window and move the window controls with them.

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

Use the press location to choose between Site Settings and editing on
release. Defer drag detection to Chromium. A long hold or a drag restores
the title and favicon and cancels the click. Preserve multi-selection.

Start the editor at the tab, retain its favicon and select the full URL.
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
