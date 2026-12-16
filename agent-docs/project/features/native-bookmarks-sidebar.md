# Native Bookmarks sidebar

[Issue #60](https://github.com/leebyron/lune-browser/issues/60) tracks the native macOS Bookmarks sidebar. The accepted design uses the same theme, row shape, spacing, and font settings as the tab sidebar. The sidebar defaults and snaps to 260 pt in Standard and 300 pt in Comfortable, clamped to the minimum width of its toolbar. On the left, that minimum includes the window controls.

- **Show Bookmarks** and **Hide Bookmarks** reflect visibility in Cmd-/ and the native menus. Option-Command-B toggles the pane. Command-D and Shift-Command-D retain their bookmark actions.
- The native glass toolbar contains **Add current tab**, **Filter**, and **Search**, with a separate close button. It remains visible inside the pane. The empty header space can drag the window, and entering the header reveals browser toolbars according to the usual hover behavior.
- Search expands across the header and makes room for window controls on the left. Cancel, Escape, or blurring an empty query dismisses it. Expanding a matching folder keeps the query active and shows its children inline. A child shown in the folder appears only once in the results.
- Folder rows toggle inline with a click, Space, or Return and respond to Left and Right arrows. A double-click counts as a single toggle. The title fades when truncated, and the tooltip shows the full title. Bookmark rows have a trailing delete button. Native context menus provide the other row actions and the background New Folder and Sort By actions.
- Dragging keeps the source row’s space, anchors the preview to the grab position, and highlights the active folder target. Hovering over a closed folder for two seconds expands it. Dropping on the background targets the root (Other Bookmarks). The undo toast uses the floating footer glass and its Undo button.
- Real favicons use their existing slots. The 14 pt fallback globe is centered in both sidebars and the native Bookmarks, Tabs, and History menus. Tab rows show the globe for an empty or default favicon. History rows show it while waiting for a site favicon and keep it when none is available. The built-in New Tab pages supply no site favicon on macOS. [Menu favicon validation](../builds/2026-12-01-menu-favicon-globe.json)
- Sidebar and menu fallbacks share up to four successfully rendered globes on the UI thread, keyed by exact tint including alpha. Failed lookups retry. Real site icons bypass this cache and menus still convert their own template images. [Performance and recovery checks](../builds/2026-12-15-sidebar-globe.md)

The macOS component contains `native-bookmarks-sidebar-actions.patch` and `bookmarks-inline-folders.patch` under `patches/helium/ui/`. [Initial sidebar build validation](../builds/2026-12-01-native-bookmarks-sidebar.json) [Inline folder validation](../builds/2026-12-01-bookmarks-inline-folders.json)

## Current page bookmark dialog

Command-D opens a native AppKit sheet centered in the initiating browser window. The sheet focuses the current bookmark name and offers the native recent-folder menu. **Remove** uses AppKit’s destructive button style and sits to the left of **Done**. Return saves the name and folder, and Escape dismisses the sheet without applying pending edits. Choose Another Folder opens the full bookmark editor.

[Dialog build validation](../builds/2026-12-01-native-bookmark-dialog.json)
