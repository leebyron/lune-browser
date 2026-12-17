# Reopen closed browser windows

[Lune issue #58](https://github.com/leebyron/lune-browser/issues/58) covers
window recovery while the app is running. Browser windows keep independent tab
sets.

## Close and reopen

- The red close button and File → Close Window show a native confirmation
  for any named window and for windows with two or more tabs. The sheet title
  includes the tab count and, when set, the window name, as in
  `Close “Research” with 1 tab?` Pinned tabs and Older Tabs count toward the
  total. Cancel leaves the window open. An unnamed one-tab window
  closes without the window confirmation. Page unload and download
  confirmations still run when applicable. Regular Close Tab and app quit use
  their existing paths.
- The Dock and File menus show **Reopen Window**. It is disabled when there
  are no eligible windows. In File it sits directly below Reopen Closed Tab
  and above Open File. The lists show explicitly named windows and windows
  with two or more tabs for the active regular profile, newest first. A named
  window uses its name. An unnamed multi-tab window uses its selected page
  title or host. Private windows, entries for live windows, and startup
  snapshots are excluded. A window leaves the list once restored.
  Selecting a window brings it to the front and gives it keyboard focus,
  including when another app was active. The menu handler locates the browser
  containing the restored tabs and makes its window key before activating Lune.
- With Lune running and its browser windows closed, a Dock click or ⌘N restores
  the most recently closed window that qualifies for **Reopen Window**. They
  open a fresh window when the list is empty. With an existing browser window,
  the Dock raises it and ⌘N opens a fresh one. Selecting **New Window** from
  File or the command palette always opens a fresh window.
- Closing multi-tab Main and then an unnamed single-tab Scratch makes Main
  the automatic recovery target. If Scratch is named, it comes back first.
  History retains ordinary recent entries for unnamed single-tab windows with
  restorable content. Whole-window restore keeps the selected tab, groups,
  pins, split views and Older Tabs metadata. Tabs within a collapsed group
  can reopen in reverse order, as in Chromium’s existing whole-window restore.

Both menus and the automatic paths use Chromium's existing per-profile recently
closed records. Chromium retains up to 25 entries shared across windows, tabs,
groups and splits, and prunes by count. Later closes can therefore displace
earlier windows. The existing History menu displays up to 10 recently closed
entries. [Chromium retention limit](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/components/sessions/core/tab_restore_service_helper.h#79)
· [Chromium pruning](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/components/sessions/core/tab_restore_service_helper.cc#1435)
· [macOS History menu](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/chrome/browser/ui/cocoa/history_menu_bridge.mm#76)

## Implementation

The macOS component's `helium/ui/window-recovery.patch` routes whole-window
confirmation through the existing unload controller, and uses the local tab
restore service to populate the two menus and restore a selected window by ID.
The keyboard path distinguishes the AppKit ⌘N event from activating New Window
by name. The Dock path shares the last-window logic after the existing
launch-time and profile-picker checks.
The AppController retains the most recently active persistent regular profile while its
recovery menus need access to session history, including when no browser
windows remain. It releases the profile on a profile switch or app quit.

The tab restore service updates browser associations only for entries
that belong to the restored browser. Restoring Scratch therefore leaves
Main eligible in both menus while Scratch is open.

## Adoption validation

The owner accepted the Apple silicon preview. Fresh locked preparations and
packaged builds passed on arm64 and x86_64, with Intel checks run under Rosetta.
Native checks covered the red close button, File and Dock recovery, both close
orders, the keyboard shortcuts, empty menus, cancellation, and clean restart.
Named alerts put the name and tab count in their title. Layout checks compared
pin, group, split and selection behavior with the previous main build. The
Older Tabs regression verified metadata and order after whole-window restore.
[Paired build and native validation](../builds/2026-11-30-window-recovery.json)

## Reopen Window focus check

Close a two-tab Main window, leave Scratch open, and activate Finder.
Select Main from Lune’s Dock → Reopen Window menu. Verify both tabs return,
Lune becomes frontmost, and Main has keyboard focus. Repeat with three
surviving windows. Both cases passed in the arm64 preview and its baseline.
The reported failure did not reproduce in these runs.
