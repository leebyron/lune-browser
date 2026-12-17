# Tabs and window focus on Chromium 159.0.8154.108

The combined development input uses core `df651d7cea4f0d2254ea8e04c30a9bd41314855d`
and macOS `8037e7115fec247916d9b31ff0d737b4749b7f0b`.
The permanent platform ref is `inputs/private-tabs-and-window-focus-1/macos`.
The locked .107 archives and reviewed .108 reconstruction are unchanged.

| Change | Platform commit | Evidence |
| --- | --- | --- |
| Split pane focus and address | 3320b079d | [Sidebar gesture checks](2026-12-16-sidebar-split-focus.md) |
| Private tabs | d35b874b2 | [Mixed-window checks](2026-12-16-private-tabs.md) |
| Background group drag | e6d040572 | [Selection and collapse](2026-12-16-group-drag-selection.md) |
| Dock and File window focus | 8037e7115 | [Window recovery](../features/window-recovery.md) |

## Validation

All 491 patches applied with zero fuzz. The final source inventory contained
573,119 files and 130 symlinks. All 89 affected files matched expected hashes,
including the composed tab view and both drag implementations. The UI source
checks, component lint and translation checks passed.

Both architectures built and passed headless UI and Settings smoke with the
matching driver, including persistence across restart. Intel ran under Rosetta
on Apple silicon. Framework SHA-256 values follow.

- arm64 `308c1a0b6afe4a69035457583491dd735c5e83156973079ee041b7892dcf415f`
- x86_64 `bebc61e7cdd39b8928cab5f6f7a2569b79f32023f0863712286598fab5c2e696`

Toolbar, sidebar grid, media, address scope, command bang and group selection
fixtures passed on both architectures. The toolbar and command fixtures were
updated to cover private indicator spacing and suppression of provider usage
writes in a mixed window. The group fixture checks extracted selection guards.
Pointer gestures were tested on the arm64 previews.

Native Dock checks used reidentified copies with matching executable sections.
With Finder active and one or three surviving windows, reopening Main restored
both tabs and focused Main on both architectures. The original arm64 baseline
also passed. The Intel fixture needed a longer startup wait under Rosetta.
The mixed-window privacy checks ran against the combined arm64 app.

Local evidence is under .work/private-tabs-adoption, including prepared.json,
parity.json, per-architecture smoke reports, stage and focus reports, fixture
logs and privacy results. This adoption does not change a published release.
