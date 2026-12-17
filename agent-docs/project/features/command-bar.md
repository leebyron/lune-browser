# Native glass Command-T palette

Development prototype requested November 6, 2026. The owner requested native
glass, prominent navigation/search actions, and Helium bangs. The owner also
explicitly rejected explanatory UI such as “Esc to exit”; the provider name appears as an inline pill at the start of the input.

## Behavior

On macOS, ⌘T opens the palette. A second press dismisses it without opening
a tab, even with a query or search scope active. In Settings → Appearance and
behavior → Behavior, **Open a new tab when pressing ⌘T twice** restores the
usual New Tab command on the second press. The profile preference
`helium.browser.new_tab_on_second_command_t` defaults to false. Holding ⌘T
does not count as a second press. Tab Search keeps its own keyboard handling.

The sidebar **New Tab** button follows the same setting. Either ⌘T or a
click can open the palette, and the other can finish the gesture. With the
setting off, the second action dismisses the palette without creating a tab.
With it on, the second action opens one blank tab in the regular or private
context captured when the palette opened. The native outside-click handler
lets the button record the open palette on mouse-down so focus loss before
release cannot turn the click into another invocation.
[Button and keyboard validation](../builds/2026-12-16-new-tab-button-second-click.json)

On macOS 26+, the palette uses AppKit `NSGlassEffectView` with a native
`NSTextField` and native result buttons. Earlier macOS versions use
`NSVisualEffectView` with the popover material. Native semantic text and selection
colors follow the profile's Light/Dark choice, or the OS in System mode. Favicons
keep their source artwork. The material has a 20 pt corner radius; results use
52 pt rows. The panel shows at most five results at once, with a native scroll
view for the remaining results. Up/Down scrolls the selected row into view,
including wraparound; changing the result list resets the scroll position.
Other platforms retain their existing Views implementation.

The visible macOS panel is centered and capped at 720 pt. In narrower windows
it leaves 36 pt on each side. The width is the same with or without results,
including in the shared Cmd+/ view. The surrounding translucent widget leaves
48 pt per side for glass effects and shadow. [Width validation](../builds/2026-11-19-native-search-width.json)

URL-looking input uses Chromium's omnibox classification, including local hosts,
IP addresses and internal browser pages. The direct URL action is first, even
when an existing tab matches. Ordinary text keeps the direct search first,
as described in [search suggestions](search-suggestions.md). Existing
new-tab-page reuse is preserved.

### Inline completion

In both ⌘T and ⌘L, Up and Down put the highlighted result in the editor.
A prefix match keeps the typed characters and selects the rest. Otherwise
the whole result appears with the caret at the end. Moving back to the
typed search restores the original query. Pointer hover in ⌘T can suggest
a suffix but never replaces the whole query.

Preview text uses the editor's typing attributes. In particular, pressing
Down immediately after ⌘T shows the URL in the same 18 pt system font as
typed text. `scripts/check-command-inline.py` checks the font, full URL,
caret position and unchanged query before the first keystroke.

⌘T can find a page by title, but the editable text for a destination is
its URL. This includes Switch to Tab, history, bookmarks and navigation
suggestions. Prefix matching allows an omitted HTTP(S) scheme and www.
Search suggestions use their query, bangs their trigger, and commands
their title. ⌘L uses Chromium's editable match text.

Only edits change the query sent to providers. Typing replaces the suffix,
Backspace removes it, and Right accepts it for editing. Enter keeps the
highlighted row's action, including switching to an existing tab. Result
refreshes respect manual selections, moved carets and marked text. Tab Search
keeps its own editing behavior.

In the arm64 destination URL preview, typing `verd` matched the Verdant
tab by title alone. Down showed its full loopback URL ending in `/green`,
Up restored `verd`, and typing after Down appended to the URL. Enter on
the unedited preview switched tabs. The inline, address and focus fixtures
passed on arm64 and x86_64 under Rosetta.

The original December 15 preview exercised “ze” and “cross” against
“Zebra crossing” in ⌘T. Up restored the query, typing replaced the suffix
or appended after the title, and Enter switched tabs. In ⌘L “local”
selected the suffix of a loopback history URL and “cross” showed the full
address. Up restored both queries and Enter opened the page.

The development input `inputs/inline-completion-1/macos` adds
`helium/ui/command-inline.patch`. A context refresh retained the pinned-tab
cleanup added since the preview. All added and removed lines matched the
accepted edits. Strict preparation changed only the four expected files
relative to `0d1de82ed` and matched the focused replay byte for byte.

The arm64 and x86_64 builds passed browser and driver smoke tests for
navigation, persistence, UI and settings. The shared editor, address scopes,
command bangs, search selection and native focus fixtures passed on both.
Intel execution used Rosetta. Detailed logs and parity hashes are in
`.work/inline-completion-adoption/`.

### Tabs and scopes

Same-profile windows participate in open-tab results. Closed sessions appear as
**Reopen Tab**, between open-tab actions and browsing history. See
[Native Tab Search](tab-search.md) for search mode and restore semantics.

Helium's `TemplateURLService` stores bangs with their leading `!`; the palette
now preserves that prefix and uses the installed catalogue, search templates,
active-engine rules and user keyword precedence. Partial bang triggers offer
completion. A recognized keyword followed by Space enters the provider scope;
Enter runs its search, and Tab can activate a scope hint. Escape leaves a scope,
then dismisses the palette. Backspace at the start of the query converts the
provider pill back into its original editable bang text, preserving the query
and placing the caret immediately after the trigger. Text selection and IME composition
retain normal deletion behavior. Search
terms that happen to start with the active keyword are kept verbatim. Pasted
multiword queries with trailing whitespace are not discarded by scope entry.
Catalogue and engine changes refresh the visible results. Reopening always
populates the newly created view, including when its query matches the previous
invocation.

The scoped input has no placeholder: the installed Helium catalogue and
`TemplateURL` model have no registered placeholder field. No placeholder is
generated from the provider name. Leaving the scope restores the ordinary
search/address placeholder.

The implementation adds no separate bang fetcher or new service preference.
Unknown/disabled bangs remain ordinary query text outside a scope.

## Inputs and validation

Platform input: `inputs/command-bar-3/macos`, commit
`5e18e95fed03fbe6907bc71debcf7c3caff0cb82`.
The source input is retained by an immutable Git tag. No browser release has
been published for this feature.
The quilt patch is `patches/helium/ui/native-glass-command-bar.patch`, developed
in the prepared Chromium tree, refreshed, and unmerged into an isolated platform
clone at `.work/command-bar/platform` on `command-bar-glass`. It depends on the
existing Xelium command palette and current native floating-chrome inputs.

Validation evidence is in `.work/command-bar/`:

- `model-test.json`: ten focused C++ regression cases execute the production
  ranking and keyword resolver functions, including 30 matching tabs and distinct
  bang/plain keywords. Service/URL types are minimal test doubles; this does not
  replace a complete Chromium unit-test suite.
- `replay.json`: strict zero-fuzz replay reproduces all eight changed source files.
- `gn-check.log`: command-palette header dependency check passes.
- `test-backspace.py`: production handler restores empty and nonempty bang
  queries, retains Unicode text, and positions the caret after the trigger.
- `token-layout-test.json`: native pill/input layout, long provider names,
  five-row viewport, and scrolling first/last results fully into view pass.
- `repository-tests.log`: all 44 repository tests pass.
- `component-checks.log`: locked platform/core patch and translation checks pass.
- Native Apple silicon inspection verifies native glass and text input, search
  second among 12 matching tabs, direct URL first beside a matching tab,
  repeated opening, and typed `!w cats` resolving through a locally served
  Helium-format catalogue to a new tab at `/wiki?q=cats`.
  Final native inspection verifies the five-row viewport, Down selecting the
  seventh result while scrolling it fully into view, the empty scoped
  placeholder, and Backspace restoring the pill plus `cats` to plain `!w cats`.
- `build-arm64.log` and `build-x86_64.log`: both final builds pass.
- `smoke-arm64.json` and `smoke-intel.json`: final page/JavaScript, profile
  persistence, UI default, and settings checks pass on both architectures
  (Intel runs under Rosetta on the Apple silicon host).

The isolated native test app uses a different development bundle ID and a
throwaway profile so it can be distinguished from the owner's other Lune
previews. Its local catalogue tests the real loader/resolver without depending
on a live remote service. It is not a published browser artifact.

Native Intel hardware, pre-macOS-26 fallback, Reduce Transparency, VoiceOver,
IME composition, fullscreen, and broad pointer/keyboard acceptance remain open.
No signed release, update feed, deployment, or release acceptance is implied.

## Catalogue-wide suggestions candidate

The November 10 [bang suggestions candidate](command-bar-bangs.md) adds provider/trigger matching on ordinary text, explicit bang priority, personal frequency/recency, and immediate scope application on selection. Its record distinguishes the candidate from the current development lock and frozen releases.
