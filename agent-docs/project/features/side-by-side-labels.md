# Side by Side Tabs wording

English source audit of the [macOS feature](side-by-side-tabs.md). Locations
refer to Chromium 159.0.8154.108 with the side-by-side patch applied. The table
includes fallback strings and Chromium surfaces that Lune may hide. It
lists source occurrences, including distinct sentence and title case
variants. English wording does not establish translation coverage.

## Native controls

Verified on screen with the native preview unless marked source only.

| Where | Label |
| --- | --- |
| Active tab and command bar | Add Side by Side Tab |
| Inactive tab and command bar | Move Tab to Side by Side |
| First section of a shared tab’s menu and the command bar | Separate All Tabs, Arrange Tabs Vertically or Arrange Tabs Horizontally, Add Side by Side Tab |
| Open tab results when choosing a pane | Split with Tab |
| Link Peek button, `chrome/browser/ui/helium/helium_link_peek_view.cc:196` | Open Link in Side by Side (source only) |
| Tab Search row title, `chrome/browser/resources/tab_search/tab_data.ts:80` | Side by Side Tabs (source only) |
| Screen reader for a set of three or four, `chrome/browser/ui/views/tabs/tab/tab_accessibility.cc` | Side by Side Tabs, position of count (source only) |

The tab menu is built in `chrome/browser/ui/tabs/tab_menu_model.cc`.
Native command labels and search aliases live in
`chrome/browser/ui/helium/helium_command_bar_commands.cc`. The picker
tag comes from `chrome/browser/ui/helium/helium_command_bar_view_mac.mm`.
The old term is still searchable.

## English resource changes

These entries are source checks. The command bar replaces the original
new-tab chooser. The tab-row context menu no longer uses the old submenu.
The Linux-only entry shares the same resource file.

| Where | Line | Previous text | Preview text |
| --- | ---: | --- | --- |
| Web link context menu | `generated_resources.grd:820` | Open link in split view | Open Link in Side by Side |
| Web link context menu | `generated_resources.grd:1139` | Open Link in Split View | Open Link in Side by Side |
| Recent Tabs restore action | `generated_resources.grd:1699` | Restore split view | Restore Side by Side Tabs |
| Window menu reopen action | `generated_resources.grd:1711` | Reopen closed split view | Reopen closed Side by Side Tabs |
| Window menu reopen action | `generated_resources.grd:1742` | Reopen Closed Split View | Reopen Closed Side by Side Tabs |
| Settings keyboard shortcuts | `generated_resources.grd:1844` | New split tab | Add Side by Side Tab |
| Fallback tab chooser | `generated_resources.grd:9699` | Complete your split view | Choose a Side by Side Tab |
| Fallback tab chooser | `generated_resources.grd:9705` | Choose a tab to add to split view | Choose a tab to add to Side by Side Tabs |
| Feature tutorial | `generated_resources.grd:9717` | Quickly create a split view when you need it | View tabs side by side |
| Feature tutorial | `generated_resources.grd:9721` | Pin Split View | Pin Side by Side Tabs |
| Feature tutorial | `generated_resources.grd:9726` | Pin split view | Pin Side by Side Tabs |
| Feature tutorial | `generated_resources.grd:9730` | Split view makes it easier to multitask | Side by Side Tabs make it easier to multitask |
| Feature tutorial | `generated_resources.grd:9736` | Right-click on this tab and select “New split view with current tab” | Right-click on this tab and select “Move Tab to Side by Side” |
| Feature tutorial | `generated_resources.grd:9739` | You can now use split view to compare, multitask, and more | You can now use Side by Side Tabs to compare, multitask, and more |
| Feature tutorial | `generated_resources.grd:9742` | Click here to separate or arrange the split view | Click here to separate or arrange the Side by Side Tabs |
| Page-edge drop target | `generated_resources.grd:9745` | Create split view | Create Side by Side Tabs |
| Stacked layout tip | `generated_resources.grd:9766` | Try stacked split view | Arrange Tabs Vertically |
| Stacked layout tip | `generated_resources.grd:9769` | Use the split view menu to switch between side by side and stacked layouts. | Use the Side by Side Tabs menu to switch between side by side and stacked layouts. |
| Organizer panel | `generated_resources.grd:10037` | Split view | Side by Side Tabs |
| Organizer panel | `generated_resources.grd:10064` | Close split view: [tab title], [tab title] | Close Side by Side Tabs: [tab title], [tab title] |
| Toolbar button accessibility | `generated_resources.grd:10341` | Open tab in split view | Move Tab to Side by Side |
| Toolbar button accessibility | `generated_resources.grd:10344` | Arrange split view - left view active | Arrange Side by Side Tabs - left view active |
| Toolbar button accessibility | `generated_resources.grd:10347` | Arrange split view - right view active | Arrange Side by Side Tabs - right view active |
| Toolbar button accessibility | `generated_resources.grd:10350` | Arrange split view - top view active | Arrange Side by Side Tabs - top view active |
| Toolbar button accessibility | `generated_resources.grd:10353` | Arrange split view - bottom view active | Arrange Side by Side Tabs - bottom view active |
| Legacy tab context menu | `generated_resources.grd:11538` | Add tab to new split view | Add Side by Side Tab |
| Legacy tab context menu | `generated_resources.grd:11541` | New split view with current tab | Move Tab to Side by Side |
| Legacy tab context menu | `generated_resources.grd:11544` | Arrange split view | Arrange Side by Side Tabs |
| Legacy tab context menu | `generated_resources.grd:11547` | Move tab into split view | Move Tab to Side by Side |
| Legacy tab context menu | `generated_resources.grd:11695` | Add Tab to New Split View | Add Side by Side Tab |
| Legacy tab context menu | `generated_resources.grd:11698` | New Split View with Current Tab | Move Tab to Side by Side |
| Legacy tab context menu | `generated_resources.grd:11701` | Arrange Split View | Arrange Side by Side Tabs |
| Legacy tab context menu | `generated_resources.grd:11704` | Move Tab into Split View | Move Tab to Side by Side |
| Resize handle accessibility | `generated_resources.grd:11756` | Split View Resize Handle (draggable) | Side by Side Tab Resize Handle (draggable) |
| Customize Toolbar | `generated_resources.grd:11760` | Open in split view | Open in Side by Side Tab |
| Customize Toolbar | `generated_resources.grd:11831` | Open In Split View | Open in Side by Side Tab |
| Tab Search accessibility | `generated_resources.grd:11915` | Split View Closed | Side by Side Tabs Closed |
| Tab Search accessibility | `generated_resources.grd:11933` | Open split view | Open Side by Side Tabs |
| Tab Search accessibility | `generated_resources.grd:11942` | Recently closed split view | Recently closed Side by Side Tabs |
| Tab Search accessibility | `generated_resources.grd:11945` | Split view | Side by Side Tabs |
| Recently closed set in History and Recent Tabs | `generated_resources.grd:14124` | Split View | Side by Side Tabs |
| Recently closed set in History and Recent Tabs | `generated_resources.grd:14138` | Split view | Side by Side Tabs |
| macOS History restore action | `generated_resources.grd:14947` | Restore Split View | Restore Side by Side Tabs |
| Linux History restore action | `generated_resources.grd:15098` | Restore split view | Restore Side by Side Tabs |
| Toolbar overflow menu | `generated_resources.grd:18321` | Split View | Side by Side Tabs |
| Command bar resource | `generated_resources.grd:19204` | New Split View | Add Side by Side Tab |
| Legacy tab menu plural forms | `generated_resources.grd:19368` | Add Tab to New Split View | Add Side by Side Tab |
| Legacy tab menu plural forms | `generated_resources.grd:19369` | Add Tabs to New Split View | Move Tabs to Side by Side |
| Bookmark bar | `bookmarks_strings.grdp:119` | Open in split view | Open in Side by Side Tab |
| Bookmark bar | `bookmarks_strings.grdp:195` | Open in Split View | Open in Side by Side Tab |
| Bookmark Manager | `bookmarks_strings.grdp:493` | Open in split view | Open in Side by Side Tab |
| Settings drag preference | `settings_strings.grdp:536` | Allow split view drag-and-drop on left, right, or bottom edge of window | Allow Side by Side Tabs drag-and-drop on left, right, or bottom edge of window |

## Related wording still present

The separate toolbar and divider menu in
`chrome/browser/ui/tabs/split_tab_menu_model.cc` uses **Separate Views**,
**Show Stacked**, **Show Side by Side**, **Reverse Views**, and directional
close actions. Individual mute and swap actions use left, right, top or
bottom. They do not contain “Split View” but some still assume a pair.
The macOS window manager has its own split-screen terms outside Lune.

No “Split View” matches were found in the tracked website or top-level
README. Developer-facing extension API descriptions, diagnostics,
internal identifiers and comments retain Chromium terminology.
