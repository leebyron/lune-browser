# Private tabs

Implementation contract for [#63](https://github.com/leebyron/lune-browser/issues/63).
See the [privacy checks](../builds/2026-12-16-private-tabs.md) and
[combined build](../builds/2026-12-16-tabs-and-window-focus.md).

## Context and lifetime

A regular browser window can display both regular and private pages. Create
private WebContents in the owning profile's primary off-the-record context
before the first request. Share the session with Private Windows. Hold it
through drag detach, duplication and discard. Tear down the session when
its final consumer closes. Never convert a live page in place. A deliberate
crossing creates a fresh navigation with no opener or referrer. Honor managed
Incognito availability and keep Guest and other profiles separate.

Use New Tab and New Private Tab in menus, commands and accessibility labels.
Leave the default tab type unqualified throughout the product.

New Private Tab and Open Link in New Private Tab explicitly enter this context.
For eligible web links, place Open Link in New Private Tab directly above
the existing incognito window command, after any split or protocol actions.

In a mixed window, ⌘T follows the focused tab (the focused pane in a
split). ⌥⌘T chooses the opposite. File has one New Tab or New Private Tab
row that swaps title and shortcut while Option is held. The sidebar button
follows the same rule, including its accessible name. Update on Option
press and release, focus changes and app reactivation. Keep the sidebar plus
for both destinations, including when collapsed. More always lists
New Tab followed by New Private Tab with eye.slash on the latter. Each
action has a fixed destination and shows the corresponding shortcut.
Both shortcuts and both menu surfaces open the command bar. Show the Private pill
on the first visible frame of the private bar without an entrance animation.
Capture the destination before accepting input. Escape
creates no tab. Submit opens the destination in the chosen context. Avoid
sending private queries to suggestion services. Never reuse a blank page
from the other context or fall back from a private request.

Switch to Tab matches open tabs in either context across the same windows
as Tab Search. Exclude the current tab. Resolve the live tab handle again
on activation. Switching preserves its browsing context. Keep private
matches out of the window profile's favicon lookups. Preserve the profile
boundary between mixed windows, separate Private Windows and other users.

The web app metrics timer must skip tabs outside the window profile before
looking up app state or sampling the tab. Skip missing web app
helpers.

A page's children, duplicates,
popups and redirects inherit its context. Address editing, permissions,
extension access, command suggestions and usage recording follow the focused
page. Keep a Private indicator in the address surface and expose privacy in
the accessible tab name.

Use black glass only on the focused private page’s address field, including
when it expands from the sidebar. Navigation, the sidebar toggle and other
toolbar controls keep their normal theme. Restore the address theme on
focus changes. The command bar follows its destination independently.
Use the same black glass tint for a private command bar and address
bar. Both respect the content-aware chrome setting. Omit the window
theme’s frosted overlay from the private command bar, including when
opening it from a light window. Preserve AppKit fallback materials.

Keep Reload at the right edge of the unfocused address bar. Place the
private eye immediately to its left, moving it to the edge when Reload
is hidden. Expand the eye into a right-aligned Private
pill when editing. Use the native search bang pill alignment and leave
room for both pills and editable text. In the 36 pt address row, use 24 pt
pills with matching 6 pt outside insets. The search pill replaces the
leading page icon while scoped and shares the field’s corner center. In the 52 pt command row,
give both 28 pt pills equal 12 pt top, bottom and outside margins.
Draw dark search and Private pills with the same opaque charcoal fill
and 0.5 pt gray stroke. Neither should pick up the tab title or page
color through the glass. Keep the tab itself borderless.

In mixed windows, unselected private tabs have no background at rest.
Use the same themed foreground as other tabs, including the status eye,
title and fallback icons. Hover uses the same opaque #343434
in every theme and swaps the eye for Close. The active row stays solid
black without an outline. Secondary selection is near black. Use light
text and icons on hovered and selected rows and preserve website artwork
in every state. Keep the New Tab button’s
label, tooltip and accessibility name synchronized.

Extension tab objects, indices, events and group membership must agree.
Hide private members from extensions without private browsing permission,
including screenshot and active-tab access. Query positions are relative
to the visible tabs in each window, before applying query filters.

## Organization

Intermix in the regular list. Support reordering, multi-selection, duplication,
new-window tear-off and transfer within the same profile. Keep the live
context on transfer. Reject regular tabs entering private-only windows.
Allow ordinary groups with any combination of members. Groups have no
privacy flag. Their metadata becomes eligible for storage with the first
regular member. Close empty groups normally. Exclude private members from
collaborative groups. Allow mixed splits. Indicate privacy per pane.

Exclude private tabs from tiles and pinned groups. Disable pinning a group
or selection containing one. Suppress ineligible drop previews and haptics.
Reject equivalent menu, keyboard, split and model operations atomically.

In the vertical sidebar use a passive trailing eye.slash in the tab status
style. With a media or sharing indicator, place the eye to its left using
the Older Tabs Keep and Close spacing for the current density. On hover
replace both with Close. Preserve keyboard access to Close.
When a sidebar tab expands into the address field, restore the eye at
the visible status or Close position and animate it into the pill. Honor
Reduce Motion.

## Inactivity and recovery

At the first inactivity threshold close eligible private tabs directly.
Apply ordinary protections, group opt-in, grace periods and Never. Keep
activity in memory. Never enter Older Tabs or add a recovery entry. No new
settings or explanatory copy.

Filter before incremental writes, full rebuilds, Recently Closed, saved
groups and sync. Restore the regular subsequence in order. Drop empty
groups and dissolve mixed splits. Preserve ordinary splits and recoverable
regular members even when the active page was private.

## Required integration evidence

- Use two origins with distinct regular and private identities. Check the
  first request, POST, redirects, popups, opener, referrer, cookies, storage,
  service workers, permissions, extension enumeration and event visibility.
- Move the last private tab through a cancelled drag, transfer, split,
  discard and duplicate. Verify login continuity, then fresh state after
  closing the last private consumer including any Private Window.
- Give private URLs, titles and all-private group names unique markers.
  Exercise close, quit and forced termination independently. Check session
  records before shutdown, recovery, history, sync, suggestions and saved
  groups. Verify regular control tabs, selected index and group order.
- Check both sidebar densities, media, sharing, hover, keyboard focus,
  hidden sidebar, mixed panes, invalid drops, and cleanup with a fake clock.
