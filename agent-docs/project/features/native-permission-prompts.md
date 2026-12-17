# Native site permission dialogs

Lune presents standard floating site permission requests at the upper trailing
corner of the requesting pane. The browser leaves keyboard focus with the
page, keeps other tabs usable, and hides the request when its tab is inactive.
Chromium still owns the permission decision, temporary grants, and input
protection.

## Placement and controls

- The card sits 8 points below the presented toolbar, or 12 points from the
  pane edge with the toolbar hidden. It moves with the toolbar and uses the
  Link Copied toast’s 6-point fade and drop over 180 ms. Reduce Motion uses the
  resting position immediately.
- AppKit regular Liquid Glass and the shared notice shadow render in the
  browser window. Older macOS versions use the native popover material.
  The 20-point corner and 24-point circular hover target share a center.
- Flat AppKit buttons use the Cmd-D bookmark dialog’s Large control size.
  Two actions share the row equally with an 8-point gap. Temporary choices
  stack across the content width.

## Copy and media previews

Compact prompts use one leading-aligned sentence with the site in bold.
Cross-site storage names both sites in the sentence, uses the standard
320-point card, and puts the help link before the buttons. Window management
uses one sentence without an icon.

Camera, microphone, and combined requests use one sentence. The camera feed
and microphone level meter sit directly on the card. AppKit pop-up buttons
choose the source through Chromium’s existing media coordinator, including its
eligible-device handling and ranking of the chosen device.

See the [adoption validation record](../builds/2026-12-02-native-permission-prompts.json).

## Opening an external app

When a link asks to open an installed app, macOS centers a modal sheet in
the requesting browser window. The sheet blocks page input and tab switching
in that window until dismissed. Other windows remain usable. The heading
reads “{site} wants to open {app}”.
**Open {app}** opens this link once. **Always Allow** opens it and remembers
the decision for this origin and protocol. It appears only when Chromium
permits a remembered approval. **Not Now** dismisses without saving a choice.

Escape cancels the request. Navigating away or closing the initiating tab
also cancels it. The browser checks the initiating document and protects
against unintended clicks before launching the app.

The [original external app checks](../builds/2026-12-10-native-external-app.json)
cover reopening after dismissal and the scope of remembered approvals.
