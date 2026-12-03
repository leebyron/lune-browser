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
