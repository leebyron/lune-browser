# Private tabs

[Behavior and integration criteria](../features/private-tabs.md) · [Issue #63](https://github.com/leebyron/lune-browser/issues/63)

## Review on Chromium 159.0.8154.59

The final arm64 preview framework SHA-256 was
`4a5221e67210cb6931a66f10bbedc27d383fa7a21a4d8bde80d39edf874e617a`.
All 13 BrowserNavigatorTest.PrivateTab* tests passed with retries disabled.
The focused runner used test-only fixes for upstream test interfaces,
fixtures and WebUI resources. Those changes were excluded from the browser.
The full Chromium suite was not run. The runner logged Sparkle bundle
and compositor diagnostics.

The tests cover cross-profile requests, renderer children, session lifetime,
duplication, groups, splits, inactivity, commands, unsafe targets, link menus,
sidebar indicators, replay and sampling. During manual review the web app
timer crashed while reading an absent helper in a mixed window. Sampling now
skips other profiles and missing helpers. PrivateTabSamplingAndSwitch calls
the production callback and switches in both directions without creating tabs.

With sidebar controls enabled, captures in Native and Lune light and dark,
Teal light and Violet dark showed the same hover color and black active
rows. Idle and deselected rows matched the sidebar. Close replaced the eye
on hover. Additional development checks exercised search pills, private
commands, menus, media, extension visibility and download history.

## Mixed-window regression on Chromium 159.0.8154.108

The [combined build](2026-12-16-tabs-and-window-focus.md) used the locked
browser sources without the development runner. Its arm64 app ran on the
internal drive with fresh profiles, synthetic loopback sites and unique
markers. The framework matched the smoke-tested artifact.

- Check cookies, local storage, IndexedDB, Cache Storage, service workers,
  blob URLs, SharedWorker, broadcast and storage events. State was shared
  within a context, isolated across contexts and absent in a fresh private
  session after closing the last private tab.
- Compare a private tab with a Private Window. Permission queries agreed,
  and the control profile's notification grant did not carry over.
- Observe navigation, history and requests from a temporary extension
  without private access. Control events appeared and private markers
  were absent.
- Edit an address, follow a redirect and change zoom. Only the live
  destination appeared as Switch to Tab in the other context. After close
  no private result remained. Zoom stayed isolated. Control visits appeared
  in History. No private marker appeared in History or in the live and
  post-quit UTF-8 and UTF-16 scans of profile files under 100 MB.
- Close a mixed window and restore it. Recently Closed and the restored
  window retained the non-private tabs in order. Repeat individual close,
  clean quit and forced termination with a private tab between two controls.
  The controls survived recovery and the private page was not restored.

The initial suggestion fixture rejected any open private result. It was
updated to require the exact live Switch to Tab row and still reject closed
destinations and earlier navigation entries. Full logs are in the adoption
workspace under privacy/combined and privacy/mixed.

## Limits

The local checks do not establish absence of encoded traces or OS metadata.
Live sync and arbitrary third-party extensions with private access remain
outside this test matrix. An extension can infer hidden activity if no
visible tab in the window is marked active. User-saved files can persist.
