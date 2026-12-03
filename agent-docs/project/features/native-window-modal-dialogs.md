# Centered native window dialogs

JavaScript alerts, confirmations and prompts, HTTP sign-in, client certificate
selection, web-app installation, and the tab-attached sharing picker open as
AppKit sheets centered on their initiating browser window. AppKit dims that
window and directs its input to the sheet. Other browser windows remain usable.

JavaScript dialogs and HTTP sign-in use AppKit labels, buttons and fields.
The prompt initially selects its prefilled text. HTTP sign-in starts in the
username field and uses a secure password field. The certificate list,
web-app installer, and sharing picker use Chromium controls inside their sheets.

The browser still manages tab-modal queues, navigation dismissal and the
dialog actions. The install sheet stays centered when advancing to its second
step. When its tab moves to another window, a sheet closes with its original
window association. The browser lets AppKit handle dimming and minimization.

See the [validated adoption](../builds/2026-12-03-native-window-modal-dialogs.json).
