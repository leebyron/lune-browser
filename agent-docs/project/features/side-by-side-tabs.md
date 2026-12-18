# Side by Side Tabs

[English label inventory](side-by-side-labels.md)

Two to four tabs share one sidebar row. Their pages
start at equal widths, or equal heights when arranged vertically. Each
boundary has a four-point resize target, two points inside each adjoining
page, with no reserved gap. Hover uses only the resize cursor. Keyboard
navigation retains the slider and focus ring. A one-device-pixel edge
overlays the right or
lower pane. It uses 20% black over light page backgrounds and 20% white
over dark ones. The page's reported background color drives the choice.
Only the hovered tab shows a close button, with keyboard focus preserved.

**Add Side by Side Tab** opens the command bar over an empty pane.
The pane uses the theme's new-tab background until a selection is made.
The native pane hides the blank document until selection so dark mode
cannot override the theme. Choose a URL, search or bookmark, or use
**Split with Tab** to move an eligible
open tab from this window. Dismissal removes the temporary pane. When
adding to an existing set, the other tabs stay together.

The tab context menu starts with **Separate All Tabs**, **Arrange Tabs
Vertically** or **Arrange Tabs Horizontally**, and **Add Side by Side Tab**.
At four, Add is disabled. An ordinary active tab offers **Add Side by Side
Tab**. Another ordinary tab offers **Move Tab to Side by Side**, which
moves it into the active row. The command bar offers these actions in
context. Move opens the tab picker. Both “split” and “split view” match
**Add Side by Side Tab** through hidden aliases.

Command-Option-click opens a link beside the current page. In an existing
set it reuses another pane. On a standalone page, holding Command and
Option over an eligible link previews the new right pane. Click the link
or preview to expand the page into place as the source shrinks. Shift
previews a standalone tab even from a narrow pane. See [Link Peek](hover-link-peek.md).

Ordinary and side-by-side tabs start dragging at five points of mouse
movement from the press, measured in a straight line. In a shared row,
the dominant direction at that distance selects the axis for the drag.
Horizontal motion slides the grabbed tab within the row. Its neighbors
animate around a gray slot marking where it will land. The live pages
follow each change of slot in the active row without remounting. The
tab model moves the tab within its existing collection on every slot
change. Extensions and session observers can see these moves. Cancellation restores
the original page order and slides the cells back. Vertical motion
on the first tab moves the whole row. On a later tab it lifts that tab
over its original cell. Moving beyond half a row vertically, or
moving at least 10 points left of the press and past the midpoint,
extracts the tab and immediately shows its page at full width.
The native single-tab drag controller then handles the insertion slot,
scrolling, group membership, header movement, pinning and window detachment.

After extraction, hovering over the original cell or another eligible
row previews the destination only in the sidebar. The page stays full
width until release, even when crossing several side-by-side targets.

Escape or dropping back in the original slot restores the split,
including the order and orientation. A middle cell can return without
moving to the right. A native cancellation first restores the ungrouped
or grouped row position, then the sidebar restores the split by tab
identity.

Native insertion uses the ordinary release animation. For a horizontal
reorder, return home or drop into a side-by-side row, capture each
displaced cell's screen bounds before ending the native drag. Use the
tab collection layout manager to animate only the remaining distance
over 200 ms. Returning home is still a cancellation. The restored row
receives the captured bounds in the same mouse-up event.

On extraction, the floating cell expands to full width using the same
140 ms ease-out as the return. The full-width drop slot is available
immediately. Vertical motion follows the pointer throughout, even
when the pointer changes direction before the animation finishes.
Moving unpinned tabs have a solid backing so that other titles remain
hidden underneath the dragged tab.

To join a different row, move at least 10 points right of the
press position and enter the right half of another row. A straight
vertical drag still reorders tabs when it starts on the right. Release
the preview to append the tab.

With [Drag haptics](sidebar-tab-drag-haptics.md) enabled, entering a
side-by-side destination or changing horizontal slots gives one tick.
Reversing across a boundary ticks again, including a return to the original
slot. Holding the same target through an animation stays silent. Extracting
a tab restores insertion feedback at the first standalone position.

### Stable drag targets

Hit testing uses the sidebar's destination layout. During a side-by-side
preview the source row closes up, and only the incoming cell on the right
paints a gray drop target. The pointer mapping accounts for the removed
row so the next tab sliding up cannot claim the same drop. The preview
retains its original hit region with a three-point margin at the midpoint,
row edges and rightward movement threshold. Scrolling remaps the pointer
into the sidebar. Horizontal reordering retains the current slot through
three points of drift across a cell boundary. Moving above or below the
row during a horizontal drag inside the ordinary tab list keeps the tab
in its row.

Dragging a side-by-side row by its first tab uses the pointer to pick a
pinned group. Above the scroll viewport the pointer stays at the top of
the visible list for that decision. A whole row cannot enter the pinned
grid. A single tab dragged out of the row can still enter it. A group
header continues to move the entire group.

The return target uses the original press and row bounds. With a 32 pt
stride, vertical extraction starts after 16 pt of travel. Insertion
positions come from the native container's target layout, including
group headers, group gaps and separators. A preview cannot simultaneously
paint a native row marker and a side-by-side marker.

The floating tab follows the cursor vertically at the original grab point.
Its horizontal position and width animate to fit the incoming cell.
The gray marker stays at the release position even after the horizontal
animation ends. When switching targets or reversing a reorder, continue
from the current position and width of each shared view.

## Native regression

Use a fresh profile, a pinned 320 pt sidebar, and five distinct tabs.
Exercise both ordinary and narrow window sizes.

1. On the active tab, use Add. Check that the right page is empty and
   the command bar lists **Split with Tab**. Escape must restore the
   original tab count. Repeat and accept an existing tab, then repeat
   with a search. Only the search should increase the count.
2. Drag one point inside either page at the seam. Confirm that both
   pages resize together. Repeat for a middle divider and a stacked row.
3. Drag a single tab onto another row, then repeat twice on the same
   target. Confirm four live pages and four sidebar cells. This covers
   the former accessibility crash on the third tab. Check that the
   menu disables Add and that a fifth tab stays outside.
4. Move the first tab to last and back. Move the whole set vertically
   from the first tab. Extract a middle tab vertically and confirm it
   gets its own row while three pages stay together.
5. Alternate orientation from both the context menu and command bar.
   Dismiss Add on a three-tab set. Check that Move offers open tabs.
   Separate all and verify the original pages are still open.
6. Hold the pointer over each member. Check for a single close button.
   Hold a middle tab over another row before releasing, then check the
   floating width against the eventual width. Inspect the line on solid
   white and black pages at native display scale.
7. Start in the right half of a lower tab. Move 0, 9 and 10 points right
   before crossing into the row above. Only the third drag should show a
   side-by-side preview. Record entry, exit and re-entry.
   The tab should stay between those rows. Hold just inside the right
   half and reverse by one or two points across the midpoint and lower
   edge. Only the rightmost cell should stay highlighted. Move fully
   left to restore the standalone slot. Repeat over a pair and a triple.
8. With hover previews on, test a local HTTP hyperlink. Compare the
   page width under Command-Option with the final right pane. Check both
   click paths, suppression in a pair and a Shift preview from the left
   pane. The last should match the full new tab and leave the pair intact.
9. Sweep diagonally across several targets in both directions. Check that
   the previous gap closes and the tab never flashes back to the source
   slot. Drag horizontally across a shared row and back without releasing.
   Check intermediate frames on the return and verify the order on release.
10. Grab a tab near its top edge. Enter a side-by-side target and wait
    for the width to settle. Move vertically within the target, pause,
    and reverse direction. The grab point should follow the pointer
    throughout, with a stationary gray marker and no extra ticks.
    Release away from the center and verify the tab lands on the marker.
11. Move four points, then five, on an ordinary tab and on both members
    of a pair. Check the marker and grab offset. After starting horizontally,
    move below the row and verify only horizontal motion. Start vertically
    near the top of the second tab. On a 32 pt row stride, release after
    moving up 16 pt and confirm the pair stays together. Repeat past 16 pt
    in either direction, checking full-width extraction and Escape.
12. Drag the second tab straight up out of a pair, return, pull down out
    of the pair and return again. Release 13 pt off center inside the home
    slot. Check for intermediate frames back to center after mouse-up.
    Confirm the right cell regains the gray
    marker and shrinks to fit before release. Repeat from the second cell
    in a triple and a four-tab row with the pointer in the left half.
    Check the order on release. Try a different row with 9 pt and 10 pt
    of rightward travel. Only 10 pt should join the other row.
13. Record an extraction from a pair and the middle of a triple. Check
    for intermediate widths on both left and right edges where applicable,
    and verify that the tab tracks vertical movement without snapping.
    Reverse before expansion finishes and release during expansion in a
    separate drag. Check that the final order matches the last marker.
14. Start vertically in a trailing cell and move left. Test both sides
    of the midpoint after 10 pt of travel, then use a middle cell already
    left of center and compare 9 and 10 pt. Move back to rejoin. Extract
    straight up, checking the marker at 17, 32, 46 and 49 pt on a 32 pt
    stride. Only the last should pass the preceding tab.
15. Release a horizontal drag away from the center of the destination.
    Record both a reorder and a release back into the starting slot.
    Watch the displaced cells in light and dark themes. Their translucent
    backgrounds should keep the same color while moving. Only the dragged
    tab should rise above the others.
    Check for intermediate positions after mouse-up. In a pair, hover
    at the middle of the separator. Check that the line stays thin,
    the cursor changes and dragging still resizes the panes.
16. Lift a later tab and hold within its home slot. The panes must keep
    their original sizes. Move one point past the extraction threshold.
    The dragged page must expand immediately and stay full width while
    previewing either its original cell or another side-by-side row.
    Test Escape, release back home, standalone drop and transfer. Only
    release or cancellation should restore a multi-pane layout.
17. Release between slot centers above and below the home row. Inspect
    the frames around mouse-up. Neither the dragged tab nor the displaced
    rows should flash back to the pre-drag layout before settling.
18. Drag a middle tab toward the grid. Check the page expands on leaving
    the home slot, then watch the icon and label transition as for a
    standalone tab. Test Escape, return to the original cell and release
    in both empty and populated grids.
19. After extraction drag across the page, including at the height of
    the pinned grid. Continue outside and check that a real window follows
    the pointer. Test cancellation, returning to the original row and
    releasing outside. Check both windows and surviving peer order.
20. Create a three-tab row outside an expanded regular group. Drag the
    middle tab above the first member, hold and release. Repeat with a
    pinned group above New Tab. Reverse both tests with the original
    three tabs inside the group, dropping among ordinary rows. Check
    the marker, group bounds, separator and final order. Use pages with
    visible timers, viewport dimensions and visibility-change counters.
    Verify that the dragged page expands before mouse-up. The original
    panes should reappear together on Escape or release back home.

## Scope

Drags starting in the pinned grid retain their existing interaction.
Three- and four-pane divider positions are transient.
Reopen Window and full session restore both reconstruct rows of two to
four members. If a restored row is missing a member, its tabs stay
separate. This does not change standalone Recently Closed split entries. With **Keep pinned tabs
across windows and sessions** enabled, the pinned grid and pinned groups
share side-by-side membership, order and orientation across normal windows
of the same profile. Each window keeps its own live tabs and selection.

## Main build validation

The December 17 adoption replayed 431 core and 494 macOS patches with
zero fuzz. All 58 affected files matched the combined source inventory.
Both Apple silicon and Intel builds passed browser UI and settings smoke
tests, pinned drag and pane order fixtures, and two-, three- and four-pane
sharing and Reopen Window tests. Intel ran under Rosetta. The drag
fixtures exercise production logic without simulating native pointer input.

## Preview evidence

Tested December 16–17, 2026 on Apple silicon with Chromium 159.0.8154.108
and the sidebar focus component at `3320b079df92cccc2361205516ac0c4885d57614`.
The local macOS branch is `side-by-side-tabs`. The exported patch
`helium/ui/side-by-side-tabs.patch` passed series lint. Zero-fuzz replay
against the 58 original prepared files produced identical results.

- Patch SHA-256 `84b4d1e94c03a9c718159253a31b2b252e0c58d1cd9ef14a968d43c36a109bbc`
- Framework SHA-256 `2d401ed7a3c20862244359fd62191bd68ad8b0a6135d348da84f229477a23249`

Native mouse and key events used a fresh profile and a 320 pt sidebar.
The December 16 build passed creation through four panes, individual hover
at each position, full-width extraction before release, whole-row movement,
cancelling Add on a three-pane row, vertical arrangement and stacked
resizing. A 2× capture at the center seam showed exactly one changed pixel
column, RGB 204 on white and 51 on black.

Before the rightward threshold was added, the December 17 recording used a 320 pt sidebar and moved
the fourth row from (219, 195) to (222, 163) and back. Before the fix,
the top edge jumped to y=73 during entry. After the fix it stayed at or
below the target's top edge at y=148 throughout the drag. Only the incoming
slot was gray during the side-by-side preview. A second recording moved
from (161, 131) to (161, 99), then alternated x=159/161, y=113/115 and
x=159/161 again, twelve cycles each. The preview stayed on the same
row until release. The resulting pair grew to three, then four.
Extracting a middle member used the normal floating row and insertion
gap. Escape restored the set. Moving a member directly from a pair to
a triple created a four-tab row while preserving the tab count.

The link preview build repeated the boundary test, formed a triple, then opened
a standalone HTTP fixture. At 50% preview size and scale, Command-Option
produced a 340 pt viewport throughout promotion, even with a recycled
three-pane host. The source shrank from 680 to 340 pt. Both source and
popover clicks worked. Command-Option dwell was suppressed inside the
pair. Shift showed a 680 pt viewport and preserved the original pair.

For the rightward threshold check, native mouse drags began at (190, 131)
on a 320 pt sidebar. Each moved right during the first third of the drag
and finished at y=99. At x=190 and x=199 the release reordered whole rows.
At x=200 the tab previewed and joined the target. The following tab moved
up to y=131 before release. A horizontal sweep within the pair and back
showed intermediate positions on both passes. The row retained its order.

In the December 17 preview, native mouse gestures and Chromium input traces
recorded one DragPositionHaptic event each for ordinary reorder, joining a
row, extraction and moving a whole row. Horizontal round trips produced
two events across a pair and four across a triple. Entering and leaving a
side-by-side preview produced two events. Turning off Drag haptics suppressed
both joining and reordering. These counts measure AppKit requests. Physical
feedback still needs a trackpad check.

In a native drag starting eight points below the top of the tab, the pointer
moved from y=111 to y=87 and back after the preview had settled. The
floating tab's top edge went from y=103 to y=79 and back, then landed at
y=84 on release. The previous build had stayed at y=84 throughout the sweep.
Dragging down from the same grab point also preserved the offset.
Repeated movement within the same cell produced one entry tick.

The December 17 command bar build showed Add Side by Side Tab immediately below
web search for both “split” and “split view” in the regular command bar.
The placeholder used the light and dark Lune backgrounds. Escape restored
the original count. Opening a local HTML page in dark mode restored its
white document background. Choosing an existing tab for a third pane
showed the selected page and preserved the count.

On December 17 native captures showed an ordinary tab, a whole pair
and a single member stationary at 4 pt and moving at 5 pt. A horizontal
drag continued on the same row with the pointer 38 pt below its start.
The marker moved to the second cell and back. On a vertical drag of the
second member from y=128, release at y=112 kept the pair. Moving 17 pt
up or down from y=131 produced a full-width row. Escape restored the pair
on the downward pass. Release at y=99 placed the extracted tab above
the previous row. Two subsequent joins formed a three-tab row.

In the return test, the second tab moved 21 pt up, returned within
12 pt, moved 22 pt down and returned again, all without sideways motion.
It shrank back into its original cell on both passes. The second tab of
three and four also returned to the original order from the left half
of the sidebar. A subsequent transfer from a triple into a pair remained
full-width at 9 pt of rightward travel. At 10 pt over the destination it
previewed the third cell. Release left Sand and Mint together above Ink,
Sky and Snow.

In the expansion recording, a pair and a middle member of a triple
passed through intermediate widths during extraction, followed the
pointer vertically and reversed during an unfinished expansion. With
the 320 pt sidebar, x=214 to x=160 retained the second cell, x=159
detached it. Starting at x=141 in a triple, x=132 retained the cell
and x=131 detached it. Straight upward movement of 17, 32 and 46 pt
selected the first slot above the remaining tabs. At 49 pt the marker
passed the preceding row. A release during expansion at 32 pt placed
Sky between Sand and the remaining Mint and Snow pair.

Horizontal release recordings at y=131 showed intermediate positions
after mouse-up both from x=55 to x=120 (same cell) and from x=55 to
x=179 (swap). The final order was Mint, Sand. Captures of the seam at
x=760 were pixel-identical before and during hover with the cursor
excluded. Including it showed the horizontal resize cursor. Dragging
to x=810 moved the one-pixel line by 100 device pixels on a 2× display.

With deferred extraction, the page area of the fixture was identical
during a pair drag, Escape and return. The triple stayed visible while its
middle member hovered over an insertion slot. Only release switched to
the standalone page. A transfer from a pair to another pair preserved
the first pair until release, then displayed the destination triple.

Final release recordings on December 17 showed Mint settling from
y=181 to y=195 on a downward extraction, y=122 to y=163 on an upward
extraction, and y=144 to y=131 on a return. A horizontal swap settled
from x=181 into the second cell. The dragged title and displaced rows
did not restart at their pre-drag positions.

Earlier iterations also exercised both reorder directions, the four-tab
limit in the context menu, command-bar separation and moving an open tab,
and search submission in the new pane with external DNS blocked. The
first three-pane test hit the pair-only accessibility formatter. Repeating
the same drag through four panes passed after adding numbered labels.

On December 17 the native handoff build passed Escape and return from
the pinned grid with Mint in the second cell of four. The return test
moved from the grid to the original cell in a single event. Dropping Mint
in the empty grid kept Sand, Sky and Snow together. Moving Sky from the
right tile to the left and releasing pinned it before Mint and left Sand
and Snow paired. Escape from a normal tab pin also restored its row.
An earlier build crashed on Escape while looking up the former tab node
after pin reversal. Cleanup now tracks the views whose layers it acquired.

Dragging Mint out of a triple and canceling or returning to its cell
restored Sand, Mint and Sky in order. Releasing outside left a second
1200 × 820 window at (422, 494) and the original at (782, 412).
A separate run transferred Mint from Sand to Sky and Snow, swapped it
with Snow, then extracted Snow into a standalone row.

The arm64 pinned-tab drag check with `--morph` covered 7,740 grid
destinations, placeholder ownership, cancellation and both densities.
The fixture checks that the ordinary drop marker is suppressed during
a split preview and can appear again after handoff.

The earlier window-edge check used a 1200 pt window and a 320 pt sidebar.
A strip across all three pages remained pixel-identical to the starting
layout at (332, 131), (687, 37) and (1194, 131). Native dragging began
at (1195, 131). Escape after tear-off restored the original three panes.
At (137, 35) the same drag entered the pinned grid and returning home
restored the original order.

On December 17 the earlier arm64 live-pane build passed all four group paths in
step 20. Mint landed before Blue inside either group and between Ink and
Lime outside either group. Sand and Sky stayed paired. During each hold,
the three page counters advanced at viewport widths of 293, 294 and 293
without additional visibility changes. Mint expanded to 880 on release.
Dragging back from the pinned group test to the original cell restored
the three panes in order.

In a separate pair-to-pair transfer, extraction opened a native insertion
slot below the source. Releasing at the lower pair's former center left
Mint standalone. Following the displaced pair down one more row joined
Mint to Sky and Snow.

On December 17 the arm64 build with immediate exit kept Sand, Mint and
Sky at 293, 294 and 293 pt after 5 and 16 pt of vertical travel. At 17 pt
Mint expanded to 880 pt. It stayed at 880 pt over the original cell until
release. Release there and Escape in a separate drag each restored the
three original panes. In a transfer from Sand to Snow, Sky stayed at
880 pt over the gray destination cell. Release showed Snow and Sky at
440 pt each.

All four group paths in step 20 passed again. Mint filled 880 pt before
release and landed at the indicated position, before Blue on entry and
between Ink and Lime on exit. Sand and Sky remained paired. The arm64
pinned-tab drag check passed all 7,740 destinations, marker checks and
both densities.

The December 17 cleanup started from the immediate-exit checkpoint
`07a8a6df8203e34fb05346baff942a1a5ad15632`. Recordings on the first
layout-manager prototype showed intermediate release frames for joins
and horizontal moves. Returning after extraction snapped from y=144
to y=131 in a single frame. The revised handler keeps cancellation and
passes the last painted bounds to the restored row in the same event.

The revised arm64 preview restored Sand, Sky and Mint from a local test
session. The native drag fixture passed 29 combinations of source and
destination with reversal and cancellation, 7,740 grid destinations,
marker ownership and both densities. The permutation test exercises
the production pane order function with layout invalidation stubbed out.
Final pointer motion, live page movement and cancellation animation
remain for manual review. The four group recordings above cover the
checkpoint build.

The horizontal drag tint follow-up restores the translucent layer setting
when a transform creates a layer for a displaced tab. A focused C++ check
using the production layer branch and a stub compositor reproduced the
opaque flag on the prior build and verified transparency on fresh layers
through three reversals. Only the drag source was raised. This does not
verify the appearance of the composited pixels.


The native reorder experiment started from component checkpoint
`9083a0f3b40e85c27e7299a548c3023677b09be2`. It replaces the separate
preview permutation with the live tab order. A temporary extension moved
tabs in restored two-, three- and four-pane windows, verifying each
destination and its inverse against tab IDs and split membership. The
native fixture separately checked the production container sort for 29
destinations and reversals, using a stub tab model. The grid, marker
and both density checks passed. Pointer animation still needs visual review.

For each pane count, two successive session files written across quit and
relaunch with last-session restore contained the expected number of tabs
with a common split ID. Before the Helium fix, a second window with persistent pins kept
a pair together. In the three- and four-pin cases it gave only the first
two pins a common split ID. The former Helium routine restored
two adjacent pins and assumed that reordering meant reversing them.

On December 17 the arm64 headless browser passed
`scripts/check-shared-pinned-groups.py` with `--panes 2`, `--panes 3`,
`--panes 4` and the default migration scenario. Each pane count starts
from a saved session with a row in the grid and another in a pinned group.
The test enables sharing, opens a second window, moves the first pane to
the end and checks that both windows retain their local tab and split IDs.
It restarts both windows, verifies order and membership, then separates
each row and verifies both copies. The pre-fix build failed the three-pane
grid check when opening the second window. The browser logged the same
nonfatal label opacity diagnostic before and after the change. These
checks exercise tab state, not paint or animation.


On December 17 the arm64 preview passed the same four shared-pin runs and
`scripts/check-shared-pinned-groups.py` with `--reopen --panes N` for
N = 2, 3 and 4. The latter closes a window with ordinary and grouped
rows, restores it through Recently Closed, then repeats with just one
row. It checks membership, order and selection. The prior build returned
no split IDs for either three-pane row. An intermediate build reversed
the saved group because every tab opened at the top of the sidebar.
The final build inserts subsequent group members after their predecessor.
An earlier test process crashed while closing a window with its own test
controls. A separate rerun including those controls passed on the final
build. The crash cause was not established.

Escape now asks the owning sidebar to clear its preview before native
drag teardown can reset the underlying view transform. A focused C++
fixture compiled the event callback and handler methods with simulated
views and verified cleanup for ordinary, expanding, pending and attached
drags. Manual check pending. Drag the second pane out of a pair, press
Escape during expansion or over another row, then release. Check that
both cells finish in the same row without a residual vertical offset.


The December 17 top-edge regression appeared when dragging Ink and Snow
together by Ink over the first pinned group's header. With a 30 pt row,
12 pt of overlap could admit the row while less than 27 pt could eject
it on the next event. The same pointer position could alternate between
the group and the first regular slot below New Tab.

A focused C++ check compiled the pinned-group target branch with stub
views, a simulated viewport and simplified overlap math for the prior
fallback. It sampled each position ten times from 48 pt above the viewport
through 40 pt below the group top, with 0 and 6 pt top margins and two to
four tabs per row. The fixed branch stayed in the group for all 5,520
samples. Separate checks covered an inter-group gap, a scrolled viewport,
exit below the last group and single tabs. This is a targeting check only.

For manual verification, put Ink and Snow together above two ordinary
tabs in the first pinned group. Drag Ink down one slot, then up over the
header and into the title bar. Hold and move slowly along the top edge.
The gray slot should remain at the top of that group until the pointer
moves down or leaves the sidebar. Release there and verify that both
tabs remain in the group. Repeat while pulling Snow out independently
to confirm that the grid still accepts single tabs.
