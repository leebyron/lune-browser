# Selected address-bar suggestions

Issue: [#12](https://github.com/leebyron/lune-browser/issues/12).

## Behavior

### Address and result favicon preview

Opening ⌘L or clicking the idle bar selects the full address and leaves
every result unhighlighted. Enter revisits the original URL, even if a
provider suggests a different destination. An empty New Tab stays empty.
Before the first edit, the address participates in arrow navigation.
Returning to it restores the text selection and the page icon. Typing
resumes ordinary autocomplete ranking and selection.

The leading icon follows the highlighted row. Destination rows and the
editor share the site's locally cached favicon, with a globe as fallback.
Search rows use the magnifying glass. A bang can supply a cached provider
icon. A late icon belongs to the row that requested it, so moving to a
different row or starting another query cannot put it on the wrong result.

The arm64 preview used macOS input `36cfbc150e46` plus
`helium/ui/address-result-icon.patch` (patch SHA-256
`9d35ee3bbba5cdbdf78e10c1087625c2080b69ecd03e14c069afca59897ff8ee`).
Native testing verified the initial selection, Down and Up restoring the
address, Enter requesting the same URL with both query parameters, and
switching between a search icon and another page's favicon. Address bangs,
inline completion, address suggestions and focus fixtures passed on arm64
and x86_64 under Rosetta. The supplemental GN frame check reported six
existing include errors on both the base and preview.

### Shared editing behavior

The [shared inline completion behavior](command-bar.md#inline-completion)
keeps the original query while Up and Down preview editable result text.
The selected range covers the suffix for a prefix match. Other matches
place the caret at the end. Above-field results retain reversed arrow order.

The selected native address-bar suggestion has a rounded background, using
`selectedContentBackgroundColor` at 25% opacity, a 10 pt corner radius, and a
1 pt vertical inset. The title uses semantic label color in every row.

At the owner's request, both address suggestions and Command-T use the same
`HeliumNativeResultRow` button and shared geometry constants. The renderer lives
in `chrome/browser/ui/helium/native_result_row_mac.{h,mm}` with a small macOS-only
GN target depended on by both callers. The address dropdown adopts Command-T's
52 pt rows, 8 pt outer insets, 16 pt semantic icons, 13 pt primary text, and 11 pt
secondary text. URL titles appear above their address; searches retain their
query as primary text. Command-T retains its optional action label and favicon
updates. Untagged rows use the available text width; narrow rows prioritize text.

A later owner-requested refinement reduces the editor-to-results gap to 4 pt.
When results are present, the glass expands 10 pt on each side while header
controls retain their screen coordinates. Result icon centers and primary-text
columns move toward the site-information control and address field. The owner
then requested two successive 1 pt additions to padding on each side of row
icons in both menus, moving the icon right 2 pt and text right 4 pt relative to
Test 5. The final iteration widens the glass by another 2 pt per side, bringing
its total expansion to 10 pt per side. The expansion
disappears with the final result. Shared SF Symbols use native 16 pt
medium optical sizing without resizing; downloaded favicons are fitted
proportionally. See the linked refinement evidence for these later checks.

The shared button draws selection, icons, and text and invalidates when selection
or effective appearance changes. Colors resolve at draw time; no layer color is
cached. Callers retain result sources, ranking, count limits, activation, index
tags, and keyboard handling. Hover selection remains enabled only for Command-T;
address rows do not install tracking areas. Both keep focus in their editor.
The subsequent [Command-T corner/layout refinement](command-bar-corners.md)
records the accepted issue #13 fixes and spacing, native symbol sizing, and
action-label adjustments. Its signed source stack ends at `7b9dda91` on
`topic/command-bar-corners-reviewed`; the owner accepted final alignment in
Lune Corners Test 7 on November 8, 2026 and authorized pushing and resolution.

## Provenance

Developed in the prepared Chromium 158 tree with quilt and unmerged into the
macOS platform as `helium/ui/address-suggestion-selection.patch` followed by
`helium/ui/shared-native-result-rows.patch`. The first signed platform commit is
`3379baa00fd622288991b641815762f55b78878a`, based on the accepted
header-scroll candidate `d0c49b0a`. The shared-renderer refinement is signed
commit `f0e2df52f03072644fca10e66cd6cf429fcbaa1a`, the head of
`topic/address-suggestion-selection`.
This candidate does not update the development lock or published binaries.

## Validation

Strict zero-fuzz replay of 79 relevant patches reproduces all six changed source
and build files from the canonical core/platform series. Platform patch lint passes.

The native fixture compiles and renders the production button class on arm64
and x86_64 under Rosetta. It checks selected/cleared pixels, transparent rounded
corners, Light/Dark/high-contrast appearance invalidation, narrow/wide sizing,
truncated primary/secondary text, autoresizing, target/action/index dispatch,
editor focus policy, and optional Command-T-only hover tracking.

```sh
python3 scripts/check-native-address-suggestions.py .work/chromium-158/macos/build/src --arch arm64
python3 scripts/check-native-address-suggestions.py .work/chromium-158/macos/build/src --arch x86_64
```

Both browser architecture builds pass. Live arm64 inspection confirms:

- Matching native row styling in the address dropdown and Command-T.
- Exactly one initial and keyboard-selected highlight, including Up/Down wrapping.
- Correct reset when typing replaces five results with one, and no rows/fill
  after clearing the query.
- Readable primary/secondary labels at 760 pt and 1354 pt window widths.
- Light, Dark, and Device profile appearances, including switching appearance
  and reopening the dropdown.
- Suggestion clicks, Return navigation, Command-Return opening a second tab,
  Escape dismissal, and focus-loss dismissal.
- Command-T keyboard selection scrolling beyond its five visible rows.

The first preview mistakenly enabled `zen_mode_top_chrome_pinned`, which disables
the floating address bar in this layout. The isolated profile was corrected and
restarted before these checks. The identified preview is **Lune Suggestions Test**
(`computer.lune.browser.suggestionstest`), with test pages served only on loopback.

Browser UI/settings/persistence smoke checks pass on arm64 and Intel under
Rosetta. Native Intel hardware remains unverified. The owner accepted the shared address
and Command-T selection styling on November 8, 2026, requesting a smaller
address-to-results gap and the Command-T refinements tracked in issue #13. The fixture does not change the
user's macOS accent setting or establish live accent-change acceptance.

Local build, replay, native-check, and preview evidence is under
`.work/address-suggestions/`.
