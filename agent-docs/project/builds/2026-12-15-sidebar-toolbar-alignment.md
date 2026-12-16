# Sidebar toolbar alignment preview

Local arm64 preview on Chromium 159.0.8154.59, platform
`ce199b65f08537a7778b88aba0eca3d0be350e29`, core
`5872012cc76da0cfb7b7b340859a864eaec3d145`. The exported
`helium/ui/sidebar-toolbar-alignment.patch` has SHA-256
`174433371c234ad2129f41a0c4813c32fbe3d62f9baefdc034529ba5b3a07387`.
The arm64 framework has SHA-256
`7ad59182b05025ee06a993553218e0eb269aebcd2b1684835918b8dbe5118ba8`.

- The three affected files matched the prepared inventory before editing.
  Replaying the intervening platform changes through `922fe2378` before
  and after the new patch produced identical files at zero fuzz.
- The incremental arm64 build and UI and settings smoke checks passed.
  Run `scripts/check-native-toolbar.py <source> --arch arm64 --centered-extensions --matching-media-ring --centered-media-transport`.
  The 20 pt Extensions canvas measured 9.80 pt at 1× and 9.48 pt at 2×
  by alpha weight. The latter missed the initial half-point target. With
  the requested fixed 1 pt shift, check for less than 1 pt residual error
  and an unclipped right edge.
- In a 320 pt pinned Standard sidebar at 2×, the close button, favicon
  and leading Extensions glyph measured 25.99, 25.81 and 25.66 pt from
  the left by contrast weight. Reload and menu slots center at 294 pt.
  The footer wrapped on both sides with the menu in the final column.
- At header y = 26 pt, move through the boundary in both directions.
  With 23 pt traffic-light spacing, the last group hover was at x = 89.5
  and the first toggle hover at x = 90. The toggle highlight covered
  x = 90–122 and y = 10–42. A single cursor warp sometimes captured
  the previous state. Repeated mouse moves at each x confirmed the handoff.

Full preparation, paired builds and main adoption remain separate.

## Scroll edges and wrapped actions

Two additional platform patches follow the alignment patch on the same
local input. Their SHA-256 hashes are

- `helium/ui/sidebar-scroll-shadows.patch` — `c9ed443087944d85471b16299919b7fee698821c7a33cf0e6a63f58418370c84`
- `helium/ui/sidebar-balanced-footer.patch` — `93b2b346827f17abbabd1be5014e2b460cff5909b03b21a74ffb3dd5b07b9717`

The scroll comparison used a 320 × 680 pt pinned sidebar on a 2× display
before the final change to wrapped column spacing. In a one-row footer the
bottom shadow moved from physical rows 1262–1263 to row 1255. The hover
rectangle started at row 1276, leaving 20 clear pixels. The top line
covered row 104 alone. Sampled RGB values at x = 5 pt were

| Edge | Previous | Overlay |
| --- | --- | --- |
| Light top | 189, 194, 186 | 189, 194, 186 |
| Light bottom | 196, 201, 193 | 197, 201, 193 |
| Dark top | 32, 46, 56 | 32, 46, 56 |
| Dark bottom | 40, 52, 63 | 40, 53, 63 |

The source fixture passed six combinations of scroll position and footer
visibility plus short content, zero-height viewport and detached strip.
Short lists showed no shadows in either theme. Scroll timing varied across
captures, so comparisons use frames with the relevant overflow visible.

The grid check compiled for arm64 and x86_64 (Rosetta) and passed widths
32–500 pt with 1–64 buttons, including shared column centers, minimal row
counts, outer drop padding and 3 pt boundary hysteresis. All ten touched
files matched their original prepared hashes and replayed at zero fuzz
in either order with the changes through platform `922fe2378`.

## Drop handoff, December 16

On the shared-column build, the menu moved from (294, 94) to (284, 84)
in a 320 × 120 pt footer capture for one frame after release. This occurred
in both one-row and wrapped layouts (frames 94/150 and 108/161, zero-based).
Model order and still screenshots after landing did not detect it.

The footer now keeps its padded child window and Views grid at the same
screen coordinates through drag, landing and idle. Its parent input host
covers only the buttons. Padding accepts drops during reorder and passes
ordinary input to the browser. The placeholder uses the sidebar hover
fill, full button bounds and 6 pt radius. Other floating toolbars keep
their existing circular placeholder.

To reproduce the motion check, record just the bottom 120 pt at 2× on
a 320 pt sidebar. Use three pinned extensions, the Extensions button,
three pinned browser actions and the menu. Drag the first browser action
from x = 154 to x = 232, 26 pt from the bottom. Repeat with ten pinned
browser actions from (179, 58) to (60, 26), measuring y from the bottom.
Track the menu dots through mouse-up and at least 500 ms after release.
The menu center should stay within 1 pt of (294, 94) measured from the
capture's top left.

First stationary-window preview with `helium/ui/sidebar-footer-drop-handoff.patch`
(SHA-256 `91963e81139a38fb55e269b15d9ae5c879293249f2aba292f62f35d9d1b5187e`),
framework SHA-256 `a0fa214eb34403a96b682e75080f2096f04ef0bb80f461921b46497da4ba4329`.
The same measurement found zero excursions in 173 one-row and 169
wrapped frames. Both reorder operations moved Downloads to the intended
destination. Drop tests at 3 pt from the bottom and 4 pt from the left
succeeded. A preliminary padded input host blocked the splitter. After
restricting the host to the grid, a 48 pt drag beside the buttons widened
the pinned sidebar from 320 to 368 pt. A separate bottom resize reduced
the window height from 680 to 636 pt. All eleven touched files passed
the same two-order replay against the locked platform.

## Continuous native highlight

The stationary window still had a separate fill defect. The Views
placeholder disappeared one frame before the AppKit hover appeared
(frames 95 and 113 in the two recordings). The revised handoff patch
uses the same AppKit highlight through drag, landing and pointer hover.
Its SHA-256 is `7e46bb90d97a9286d7a63acdf234bfc247cc5d6bf303830517429d2a12ca6d47`.
The revised arm64 framework SHA-256 is
`a3ca90d00d881701983a1a24c89f132d493a6b720e400ab2a6a46a4a8009ecd3`.

- No menu displacement in 188 single-row and 177 wrapped frames.
  Compare the grayscale level 10–13.5 pt left of the destination center
  with the clear margin below. Both earlier missing frames fell below a
  five-level difference. All 42 single-row and 26 wrapped landing samples
  retained the fill. The glyph itself briefly darkened during drag-image
  overlap in the single-row recording, with no change to the background.
- Both padding drops passed. Dragging the divider beside the footer widened
  the sidebar by 48 pt and dragging the bottom edge resized the window.
- With three pinned test extensions, switch from the footer to the pinned
  glass toolbar. Both placements use the same 1 pt puzzle-piece adjustment.
  In the two 2× captures, the visible puzzle mask at green < 175 covered
  pixels −14 through +16 relative to each slot center.
- Arm64 UI and settings smoke passed. Reorder checks covered extension
  and pinned actions, cross-row moves, short-row gaps and reversals.
  One right-side test started before the sidebar reached the expected
  coordinates. The isolated repeat measured the settled 320 pt width
  before dragging and passed both directions.

## Horizontal row transitions

The fifth patch, `helium/ui/sidebar-footer-row-motion.patch`, has SHA-256
`985f26b36149f0303b45ce1260ca3c00c4e000957098dda1a55aa2972eb70811`.
The arm64 framework SHA-256 is
`405893fce8d0b21a037fb960773ad4168a575d436760de01581fe89d21628961`.
All 13 affected paths matched in the two-order zero-fuzz replay.

- The grid fixture passed on arm64 and x86_64 under Rosetta. It steps
  through both directions with a full and a short outgoing row.
- At 320 pt, drag Downloads from the fifth upper slot to the second
  lower slot, then back. In the 2× recordings, Copy URL exited through
  the lower left and entered through the upper right (frames 60–65).
  The reverse drag clipped it at the upper right and brought it back
  at the lower left (frames 58–65). The final order matched the initial
  order. The icon stayed on the two row centerlines.
- Menu position held across 147 single-row frames and 151 and 145
  wrapped frames. All 34 single-row and 28 wrapped landing samples
  retained the highlight using the same fill check as above.
- Arm64 UI and settings smoke passed, as did the reorder checks for
  extensions, pinned actions, reversals, short-row gaps and the right sidebar.

## Footer background and local checkpoint

Platform topic `topic/sidebar-toolbar-alignment` at
`5f07ac595a91be9f49457c0f01a55dc66b39092a` includes all six patches.
The final patch `helium/ui/sidebar-footer-background.patch` has SHA-256
`de9fada8543faf85bd5f6e495414a8578b10e00592ab112d5c062b4ede9cb818`.
The arm64 framework SHA-256 is
`5f1adc17247efd8ca2646500d5b9875c551e4ff63eab8ce4e8b6f66778970db9`.
The two-order replay and arm64 UI and settings smoke passed. Full paired
adoption remains separate. The development lock is unchanged.

- At 320 pt width and a 1000 × 680 pt window, drag 65 pt right and
  45 pt up from the blank tab area. Repeat at x=260 on a single row,
  x=256 in the last row of an 8/7 split and x=198 between two upper
  buttons. Use y=26 and 58 pt from the bottom. On the right repeat
  the unused slot at window x=936. Each moved the window from (140,90)
  to (205,45). The initial sequence mixed menu dismissal and drags and
  lost the expected window position. The isolated repeat checked the
  window bounds after each move and restored the starting position.
- Right-clicking the single-row gap and the empty wrapped slot opened
  the same menu as the empty sidebar, including Sidebar on right, Show
  toolbar and Customize Lune. Sidebar on right was checked on the right.
- Both padding drops passed. The splitter widened the sidebar by 48 pt
  and dragging the bottom edge reduced the window height to 640 pt.
