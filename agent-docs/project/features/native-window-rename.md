# Native window naming sheet

On macOS, **Name Window…** opens an AppKit sheet on the window that initiated
the command. Other browser windows can still be brought forward and named while
the sheet is open. All existing command paths share the same prompt.

The localized, single-line field is 220 points wide and receives initial focus
with the current name prefilled. Return confirms the edit, Cancel or Escape
discards it, and confirming an empty field clears the custom name. The sheet
writes through Chromium's window metadata controller, which handles session
persistence.

[Paired build and native checks](../builds/2026-11-30-native-window-rename.json)
