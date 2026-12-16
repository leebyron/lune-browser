# Toolbar drop and visibility

Tested on Apple silicon with Chromium 159.0.8154.108 and macOS component
`1935a12510e5` plus `toolbar-drop-handoff.patch` and
`sidebar-toolbar-show-menu.patch`. Both patches replayed with zero fuzz
against the prepared originals. All eight files matched the arm64 build
sources byte for byte.

- Recorded the same extension drag before and after in a 2100 pt window.
  Released off center, then moved the pointer to the slot center. The
  36 pt image now lands centered in the 32 pt footer slot without the
  previous 2 pt correction on each axis.
- In the glass toolbar, the same sample inside the highlight stayed at
  grayscale 216 through release and hover. Previously it changed from
  207 to 225 to 216. These are observations from the light appearance.
- Right-clicked blank sidebar space with the sidebar toolbar on, off
  and on again in the same window. Show toolbar appeared only while off.
  Checked the empty footer menu while enabled as well.
- UI and Settings smoke passed. Use sidebar toolbar preceded Show toolbar,
  hid it when enabled and restored the saved hover mode when disabled.
  Native toolbar and unified sidebar grid checks passed.

## Main build validation

The macOS input `5463cb5b8d8b4e08e54fa03a0648abc950b0600a` includes both
reviewed commits. Fresh strict preparation completed all 487 platform
patches. All eight edited files and both generated Appearance JavaScript
files matched the accepted preview. Component, translation, UI source
and workflow checks passed. The test suite ran 110 tests with one skip.

Built Lune and ChromeDriver for both architectures. UI and Settings
smoke, native toolbar, grid and media checks passed on Apple silicon
and on x86_64 under Rosetta. Both restored the saved hover mode.

| Target | Lune Framework SHA-256 |
| --- | --- |
| arm64 | `4277069c53d5e46cef491aa65afd8cd20b9612b1dec35af4a414fecfa2fbac4a` |
| x86_64 | `ff866c1de21bbdb0bbef3f1d556d99596609ab829035c48b1d37321e805ac35d` |
