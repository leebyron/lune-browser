# Sidebar pin priority and window creation

December 15, 2026. The macOS patch `helium/ui/sidebar-pin-flex-order.patch`
changes one flex priority in `VerticalTabStripHeaderView::AttachToolbarControls`.
The pin remains at child index zero. Its priority is 1, matching the primary
navigation buttons. Chromium 159 checks that the priority is at least 1 and
marks the check fatal beginning at M163.

## Diagnosis

In each of two arm64 traces per build, creating the first window blocked
the browser main thread in `DumpWithoutCrashing` for 241–247 ms on development
commit `1726aab2c` and 238–249 ms on signed Lune 26.1215.1. Later windows
still failed the check but the dump throttle reduced each call to 1–4 µs.
The corrected preview had no such check or dump. The remaining cost of opening
additional windows is separate.

## Paired preview measurements

Six counterbalanced pairs per launch method on the same Apple silicon Mac.
Each launch used a fresh copy of a settled disposable profile, one restored
tab and one new loopback page. All recorded uBlock Origin 1.77.4 ready at
the post-launch check. Times include the launcher. Values are milliseconds.

| Launch method | Baseline median FCP | Preview median FCP | Median paired saving | Paired range of savings |
| --- | ---: | ---: | ---: | ---: |
| Direct executable | 777 | 526 | 255 | 170–275 |
| Launch Services, background | 747 | 529 | 228 | 176–268 |

The paired median time from process birth to navigation fell by 257 and
222 ms respectively. No consistent improvement appeared for subsequent
windows. The host was shared, caches were warm and the preview was a
development build. These are exploratory measurements, not a signed release
benchmark. The separate toolbar appearance experiment is excluded.

## Adoption checks

The full series replayed with zero fuzz. Only the expected header
implementation differed from the prior prepared sources and its bytes
matched the preview. Both architectures built the browser and ChromeDriver
and passed isolated UI, settings and internal icon smoke checks. A separate
profile opened five windows per architecture without the flex diagnostic.
Left and right pinning reserved 216 px at standard density and 240 px at
comfortable density. Intel execution used Rosetta on Apple silicon.

- arm64 framework SHA-256 `f6e039b1574e6dc4a1748face660cd67ba5039c4f3673593d99a0c8fd3422f6d`
- x86_64 framework SHA-256 `e0db764e20eb347ffe0d9633f5a66d0da6c5c7d1f22903c032418ded0f6a4357`
- macOS input `1636d9dea142f5e9308297568745792f8f5ef9c7`
- Browser lock SHA-256 `5e85a35a97c908d2545d3e82d9fbd135e170493a9c9ac47500f518700a25384a`
