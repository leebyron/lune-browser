# Native Tab Search

[Issue #37](https://github.com/leebyron/lune-browser/issues/37) tracks the macOS
Tab Search palette. **Customize Toolbar → Tab Search** controls the magnifying
glass beside the sidebar toggle. Search is immediately to the left of the
toggle on either side of the window and gets a single-button pill when the
toggle is hidden. The Customize Toolbar icon uses the same SF Symbol.

The toolbar button, **Tabs → Search Tabs**, and **⌘⇧A** use the focused editor
and result rows from ⌘T. The shortcut and menu command work with the toolbar
button hidden and with ⌘T disabled. Search matches title, URL and group text,
ignoring case and accents. It searches normal windows with the same profile
and includes the current tab. Results update as tabs change and scroll past
the five visible rows. Up to two recent tabs join the first five rows. Result
rows omit a close action.

An open result switches to the exact tab and raises its window. **Reopen Tab**
uses Chromium's restore service and its normal placement semantics, including
the original tab position and window when available. Recent tabs can come from
individual, group, split or window entries. Ordinary ⌘T also searches open tabs
in other windows and ranks **Reopen Tab** below **Switch to Tab** and above
history while preserving direct navigation and search actions.

Both palettes offer restore entries from the previous 24 hours. When result
sources contain the same URL, an open tab suppresses its restore entry and a
recent restore entry suppresses history, even if an open tab also matches.
With no eligible restore entry, ordinary ⌘T can show both **Switch to Tab**
and **History**. Browsing history is available only in ordinary ⌘T.

[Paired source and runtime validation](../builds/2026-12-02-tab-search-toolbar-polish.json)
[Result filtering validation](../builds/2026-12-02-tab-result-filtering.json)
