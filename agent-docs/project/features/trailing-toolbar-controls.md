# Trailing toolbar controls

## Unified order

Use the [same order](../builds/2026-12-16-unified-toolbar.md) for trailing
glass buttons and the sidebar footer. Navigation and window controls stay separate.

Keep one profile order across placements. Start with the existing order.
Use action names, element identifiers and namespaced extension IDs in
`toolbar.button_order`. Main Menu stays last when shown and never participates
in reordering. Filter the list for visibility and available space after
ordering. Remember positions for hidden, disabled and unpinned items. Append
new items before Main Menu. Remove an extension's entry on uninstall.
Moving a temporarily visible action must leave its pin unchanged.

When a command opens Downloads or an extension, reserve a slot for its
temporary button. If the glass toolbar is full, displace the last optional
button while the popup is open. Anchor Downloads to its final slot and
restore displaced buttons on dismissal.

Keep Chromium's existing controls and pinning models. Use one drag destination
and preview across the two groups, commit only on drop and restore the saved
order on exit. Preserve the sidebar's [wrapped row behavior](sidebar-toolbar.md)
and the glass toolbar's width budget. Use release activation for Extensions,
Profile and Media. A drag must never execute a click. Respect managed pins and
off-the-record restrictions.

Use the same 300 ms movement curve for displaced buttons in both placements,
including Home, Split View, Media, Profile and extensions. Keep the drag
target in its destination slot. When the user reverses direction, continue
from the current position. Show Profile and Extensions on release without
a window opening animation. A visible pinned extension can start loading
its popup immediately even while other icons are moving.

When a neighbor is pinned or unpinned, grow or shrink the glass from
the left on the same curve as the buttons. Keep the first slot’s center
half a slot from the leading edge throughout the transition. Hold the right edge and
Main Menu still. If Main Menu is hidden, keep the last remaining
button stationary when an earlier slot changes. Fade departing icons
without leaving an active click target behind.

For pin and unpin, slide an extension or pinned action at most 12 pt
from its own slot on the same row as it fades. Buttons in the same
Chromium container can be separated by unrelated actions in the visible
order. Their positions must never determine the fade distance.

Control-F5 selects the first visible enabled action. Left and Right
select adjacent buttons in visual order. Command-Left and Command-Right
move the selected action. Escape ends toolbar selection. Suppress hover
on both bars while dragging the window. Keep the drop highlight visible
when dragging an action.

The Extensions launcher defaults to unpinned in both placements. Honor
explicit choices until the user resets the toolbar. The Extensions switch
and toolbar reset leave individual extension pins intact. At the end of Customize
Toolbar, separate the available extensions from the browser actions and sort
them by name. Use each extension's icon, name and live pin state. Either row
or toggle changes the underlying extension pin. Hide the section when empty.
Reset restores browser defaults and rebuilds the order while retaining
extension pins.

## Layout and control ownership

- Keep the real Chromium Views actions, including extension artwork, badges, accessibility, commands and popup anchors. On macOS 27, host their native content inside the AppKit glass in the browser window. Its press response and shadow use the same AppKit surface as Back and Forward. The action widget retains the layout and screen geometry. Older macOS versions show the action widget above the material. Restore layout margins and animation modes when transferring back to the ordinary toolbar. [Paired validation](../builds/2026-12-03-trailing-toolbar-glass.json)
- Size the layout and action widget from the same intended control visibility, including disabled actions and controls temporarily hidden by animation or overflow. Empty groups hide the material and input region. Icon-only trailing controls occupy 36 pt square slots and wider actions reserve their preferred widths.
- On macOS 27, keep the embedded drawing surface at the available width while the glass clips it to the visible controls. Measure each slot from the right edge. A native context-menu change takes effect when the menu closes.
- The glass background highlights immediately across a single-button surface. Groups highlight a 30 pt inset circle in the hovered slot. Use the same pointer and receiving-window state to show and clear the trailing icon tint and its hover highlight together. Back and Forward hide their shared separator when an arrow is hovered or has keyboard focus.
- Browser-owned symbols share an opaque mask and semantic AppKit colors. Header controls use 16 pt medium except Site Information and Reload/Stop at 14 pt. Tab/footer close uses 11 pt medium. AppKit header button tint fades over 100 ms in both directions and reverses from the current color. Pressed and disabled states take precedence. Preserve the Profile identity animation path and handle null icon names from drag placeholders.
- Customize uses the same symbol mapping. An explicitly enabled Extensions button can open its empty menu. Keep the toolbar revealed while the Extensions menu is open. Preserve the New Tab row's slot on layout switches and the native Collapse Tabs button's pointer area. With a right sidebar and Collapse Tabs off, the empty header uses a 10 pt inset and the toolbar drag shield yields to sidebar row controls.
- Home and the Extensions launcher are reorderable. Exclude the final app menu from the order.

## Pinned extension artwork and counts

Tint grayscale extension artwork to the toolbar foreground while retaining the icon’s contrast and transparency. Restore original color across the glass pill on hover and for every extension throughout a toolbar drag. In the sidebar, hovering anywhere in the bottom button rectangle restores original colors, including the gap before More. Gaps still pass clicks through. The outer drop padding is outside the hover area. An open extension popup or context menu keeps its own icon in color. Ease into original color over 180 ms and back to the tint over 300 ms, starting from the current blend on reversal. Apply Reduce Motion immediately.

Draw numeric badges, including abbreviated counts, in 11 pt high capsules. Center the visible 8 pt semibold glyphs and size the capsule to fit. Color the capsule with the extension artwork and apply the same toolbar tint and motion, with contrasting text and a clear gap from the glyph artwork.

## Reordering toolbar actions

Reorder browser actions and extensions together. Keep the glass toolbar visible and compute the target from logical slots while its contents move. Use each toolbar’s native hover highlight for its drop target and keep it through the handoff to hover. On exit, animate the drop marker back to the original slot while the icon stays with the pointer. On release, ease the same image into the committed slot or its original slot over 180 ms, then hand off to the toolbar icon. Center the full drag image on the slot, even when a 36 pt extension image overhangs a 32 pt sidebar button. Skip the landing motion with Reduce Motion.

In the sidebar, keep the entire footer available to the dragged button, including the outer padding, empty cells and the gap through the main menu. Use the same rows and columns as layout. Clamp to the first or last reorderable slot when the pointer passes its ends. Only leaving the footer cancels the target.

To check, drag the first of three pinned actions across the other two and release in the gap before the menu. The marker should stay in the third slot throughout the gap and the saved order should put the action last. Repeat with pinned extensions, with the sidebar on the right, and across rows in a narrow sidebar. Release above the footer to verify cancellation.

Use the [shared Drag haptics preference](sidebar-tab-drag-haptics.md) to tick once when the marker changes slots, including when it returns on exit. Holding the same slot stays silent. Advertise the move operation for floating toolbar reorders and filter the page’s provisional drag response against the source’s allowed operations.

[Paired build and native validation](../builds/2026-12-09-floating-toolbar-actions.json)

## Address and native menus

- Center the address capsule between the navigation and trailing groups. Its collapsed width uses half the header region outside the sidebar when there is room, with a 400 pt preferred minimum and a 700 pt cap. Results extend the glass by 12 pt per side up to 724 pt. Site Information sits 2 pt closer to the leading edge and shares its horizontal position with the focused icon and result icon column. Idle Reload uses a 32 pt target and 2 pt trailing inset. When Reload is hidden by preference, short display text stays centered. See [address focus behavior](floating-address-bar.md).
- Keep the ellipsis and the Back/Forward pill while there is room for both alongside a 400 pt address capsule. On narrowing, hide the other trailing buttons one complete slot at a time, starting at the right edge. Hide the two pills together when their combined width would leave the capsule below 400 pt. The capsule then uses the available width and keeps its editor. Widening restores the pills and buttons in reverse order. Sidebar controls retain their own space. Reserve 12 pt per side for the wider focused capsule so opening suggestions preserves clearance beside the pills and window edges. [Issue #52](https://github.com/leebyron/lune-browser/issues/52) [Build validation](../builds/2026-12-02-narrow-floating-toolbar.json)
- Right-click, Control-click and a 500 ms hold on Back, Forward and Reload open AppKit context menus at the cursor using Chromium's existing items and commands. Keep the toolbar visible while the menu tracks. Consume a recognized hold before mouse-up can also click. When the menu is unavailable, allow the ordinary click. Reload offers its menu in Reload mode with DevTools open or closed. Its existing shortcuts appear in AppKit's trailing shortcut column. [Native menu validation](../builds/2026-11-27-native-toolbar-menu-adoption.json)
- Right-click or Control-click a pinnable browser action, Home, Split View, or the Extensions launcher to open its AppKit context menu below the button. Use text-only rows and a separator between **Pin** or **Unpin** and **Customize Toolbar**. The Extensions launcher uses the visibility setting in Toolbar customization. A primary click still opens the Extensions popover. [Paired build and menu checks](../builds/2026-11-30-native-toolbar-action-menus.json)
- Profiles and Main Menu use the same context menu and the visibility preferences from Customize Toolbar.
- Shared toolbar appearance follows the owning browser window. AppKit menu tracking and owned command palettes preserve the browser’s active tint. Toolbar pills use the full hover circle for a single button and an inset 30 pt circle for grouped buttons. [Paired validation](../builds/2026-12-02-tab-search-toolbar-polish.json)
- The toolbar ellipsis opens an AppKit menu below the floating bar. Commands share SF Symbols with the toolbar and Command-T, including `eye.slash` for New Incognito Window. Use the native trailing shortcut column and omit the section headings in Cast, save, and share.
- Use the same AppKit section-header factory for the ellipsis menu, the macOS History menu and the Dock profile menu. It falls back to a disabled title on macOS 13. Use a shared SF Symbol globe that follows light and dark appearances for missing website favicons in native menu rows. Preserve site-supplied favicons and app artwork. [Paired build and appearance checks](../builds/2026-11-30-native-ellipsis-menu-appearance.json)
- Saved group actions use AppKit template symbols. Saved-group rows show the group name and a submenu indicator. Omit the saved group’s bookmarks-bar pin action from the ellipsis submenu. Use the native **Tabs in group** section header. Generic **Install page as app** uses `desktopcomputer.and.arrow.down`, with `arrow.down.app` as an availability fallback. Omit the bookmark bar control from the ellipsis Bookmarks menu, the macOS View menu, and macOS Appearance settings. [Paired menu and settings checks](../builds/2026-11-30-native-tab-group-menu-polish.json) [Saved group row checks](../builds/2026-11-30-saved-group-menu-controls.json)
- Extension action popups open below the trailing glass bar and extend left from the button in left-to-right layouts. Use the display work area for edge fitting. The popup can flip above the bar or to the right of the button when the preferred side lacks room. When placed below, the popup and ellipsis menu line up at their painted top edges. The existing reveal hold keeps the toolbar visible through the extension popup. [Placement validation](../builds/2026-12-02-extension-popup-direction.json) [Paired build and placement checks](../builds/2026-11-29-extension-popup-anchor.json)
- Zoom shows the current page percentage at the trailing edge. Highlight the whole row on hover or keyboard focus and clear its highlight while the picker is open. Click the row or press Return, keypad Enter, Space, or Right Arrow to open it. Up and Down move through choices, Return or keypad Enter selects, and Left Arrow or Escape returns to the parent menu. Keep the parent open after selection and put Full Screen on the next row. Zoom shares the picker with [Playback Speed](inline-media-controls.md#native-menus).
- A second click on Site Information must leave the bubble closed after release. Observe the bubble widget hiding or destruction during a press over its icon, then suppress that release's reopen action. Clear any unused latch after dispatch. A mouse-down monitor alone lost the race with Chromium focus-loss dismissal.

## uBlock Origin toolbar icon

The bundled uBlock Origin toolbar action shows `shield` while filtering and
`shield.slash` when filtering is paused for the current site. Align their
shield outlines when toggling. Use the neighboring toolbar buttons’ foreground
for both the SF Symbol and the count. Draw counts 1–99 inside the shield in
7 pt bold system type, fitted within 9 pt and offset 0.25 pt left and 0.5 pt
up. At 100 and above, including abbreviated counts, use
`exclamationmark.shield` alone. Zero and hidden counts show the plain shield
while filtering. Preserve uBlock’s startup warning and popup behavior.
Dragging a pinned extension uses its displayed toolbar icon. Dropping or
cancelling the drag restores the current tab’s shield and blocked count.

[Reorder validation](../builds/2026-11-28-ublock-toolbar-reorder.json)

[Paired build and toolbar verification](../builds/2026-11-28-ublock-toolbar-symbol.json)

## Native toolbar popovers

Extensions, Downloads and Site Information share a centered regular AppKit system
title, with 12 pt above the text and 8 pt below. The subpage Back control
shares the title baseline area while the title stays centered in the panel.
Use the native popover components for titles, footer dividers, footer actions
and adjacent action hit targets. Popover rules use the AppKit separator color.

Moving the pointer onto a row or control gives it focus. Moving into blank
space or leaving the popover clears focus and the highlight without closing
the popover. A stationary pointer leaves keyboard focus in place. Arrow
navigation can resume from the unfocused state. Focus drives both highlight
and action visibility. Up and Down wrap through rows and footer actions. Left and Right
wrap among enabled controls in the focused row. Return and Space activate
the focused button once per press. Downloads and Extensions use a centered,
regular-size label in the native tertiary text color when
the list is empty. Both popovers use their one-row width when empty.
The popover handles its own shortcuts first, then the
owning browser window receives any unclaimed shortcut. Opening another
toolbar popover, Cmd-T, command search, or Tab Search dismisses the prior
popover. Opening a toolbar popover also closes the search palette.
[Paired validation](../builds/2026-12-03-toolbar-popover-commands.json).

Show all extensions in one alphabetical list. Permission changes update the
site-access button in place. Keep each row 40 pt tall and reveal Pin while
focus is inside its row. The site-access button uses the shared circular focus
highlight.

Use `eye` for granted access and `eye.slash` otherwise. Use the localized
context-menu labels for granted and unavailable access. Use **Access requested**
when the crossed-eye button can change site access. Use the same text for the
tooltip and accessible name. A disabled crossed eye appears while the row has focus and
keeps its layout space and accessible label at rest.

Open the existing site access submenu as a native menu below the access button.
Right-clicking a row and right-clicking a pinned extension use the same menu
model. Both end with the existing Pin or Unpin command when the toolbar allows
pinning. Preserve incognito and administrator pinning restrictions.

The bundled uBlock action uses its toolbar artwork in the popover. Manage
Extensions uses `gearshape` and shares its icon slot, label spacing and hover
geometry with Show All Downloads.

[Site access validation](../builds/2026-12-02-extensions-site-access.json)
[Paired build and popover checks](../builds/2026-11-28-native-toolbar-popovers.json)

## Site Information popover

The address capsule opens Site Information in a transient AppKit popover.
AppKit provides the glass, pointer, and edge placement. Center the pointer
under the Site Information button and offset the positioning rectangle
down 2 pt. The popover hosts the existing pages and actions.

Measure title-only Site Information after applying native typography so the
bubble has equal vertical padding and grows to fit wrapped messages.
[Title sizing validation](../builds/2026-11-30-site-info-title-sizing.json)

Keep the floating toolbar visible while the Site Information popover is open,
including when the pointer moves into the popover below the hover area. The
popover holds the owning window's toolbar reveal until dismissal, then the
selected hover mode resumes. [Toolbar retention validation](../builds/2026-11-24-site-info-toolbar-retention.json)

Use SF Symbols in the primary label color for popover icons, with yellow
for the security warning triangle. Omit trailing external-link glyphs.
Center the title on the main page and subpages at the standard 13 pt
label size and regular weight. Subpages show only their own titles.
Omit Close. In subpages, center Back and the title vertically in the
compact header. Leave 16 pt between the visible back chevron and the title text. Match the
forward chevron size and show the circular hover highlight immediately. Omit the divider below the subpage
header.
Use a 344 pt minimum content width for website information so the English
connection warning fits on one line. Use the same typography and icon
column as the secure connection row. Use the same inset rounded hover
highlight as Downloads. Let the AppKit material show through the
permission list, including the Automatic downloads row. Use regular-weight
labels and headings. Distinguish headings, row titles, and details with size
and color.
Switch rows on the main page and subpages highlight and respond to a full-row
click. Omit the dividers around Automatic downloads. Fingerprinting protection
and Cookies measure their descriptions at the available width so wrapped text
gets the same gap before “Site not working?”.
Keep its `arrow.down.circle` icon in both states. When the site has an
override, show a small AppKit **Reset** button immediately before the switch
that restores the default for Automatic downloads.

[Downloads and browser chrome validation](../builds/2026-11-24-downloads-popover.json)

[Original popover validation](../builds/2026-11-23-site-info-popover.json)

## Customize temporary icon removal

Disable the side panel's ephemeral toolbar button. Explicitly pinned Customize keeps its visibility and active state. Keep the window-local header/sidebar reveal while the Customize entry is visibly open, including on focus loss. See `customize-chrome-reveal.patch` and `customize-no-transient-toolbar-icon.patch`.

## Header context menu opens Toolbar

The header uses **Customize Toolbar** and `IDC_SHOW_CUSTOMIZE_CHROME_TOOLBAR` to open the Toolbar section. Main-menu appearance remains separate.

### Header and sidebar menu scope correction

Within the visible sidebar's horizontal bounds, including above its first row, route the header click to the sidebar menu. Pinned and popover sidebar menus retain **Customize Lune** and the general appearance destination. Pass the current source at each initialization of the cached menu builder. See `header-customize-toolbar-scope.patch` and the [routing validation](../builds/2026-11-11-header-menu-scope-validation.json).

## Source and validation

Start in the platform's `native-toolbar-symbols.patch`, `floating-toolbar-layout.patch`, `floating-toolbar-preferences.patch` and `responsive-address-capsule.patch`. Use [the native toolbar fixture](../../../scripts/check-native-toolbar.py) for semantic colors, animation and gesture/layout logic. Its stand-ins leave live Views layout, Skia and actual popup interaction to headed browser checks.

The hover, fixed-slot sizing, and drag changes are implemented in `glass-toolbar-hover.patch` and `glass-toolbar-drag-reordering.patch`. See the [paired adoption checks](../builds/2026-11-25-glass-toolbar.json).

The reviewed [issue #9](https://github.com/leebyron/lune-browser/issues/9) stack passed zero-fuzz byte parity, both architecture builds and focused native/headless checks (Intel under Rosetta). Apple silicon inspection confirmed menu dispatch and Reload hold with DevTools. The owner confirmed drag reordering and second-click Site Information dismissal. Later Customize checks covered the focused icon and menu changes. The full interaction matrix remains broader than this evidence.

[Full reviewed stack, exact symbol mappings, preview history and validation limits](https://github.com/leebyron/lune-browser/blob/55e6622e6d5891e36149ba2e646cad543dabc51f/agent-docs/project/features/trailing-toolbar-controls.md)
