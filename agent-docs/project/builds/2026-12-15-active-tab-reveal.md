# Scroll to the current tab

## Accepted arm64 preview

The final preview used main `e28e158a2` with the unmerged platform patch
`helium/ui/active-tab-reveal.patch`. Its SHA-256 was
`4b90ce72886b80eb9c700b0a487055ea1dfbca98004b2a484b2f241850f7c80e`.
The Lune Framework SHA-256 was
`39eab079d89c499b1570cc30019eb615bff94bb8caff6f032ff7c71cbb770d15`.

In a 1030 × 730 Comfortable window at (1550, 240), open 38 tabs. Select
tab 1 without a favicon and scroll it below the viewport. Click the lower
globe. Select tab 38 with a blue favicon and scroll it above the viewport.
Click the upper favicon. Sample each row’s accessibility position from
mouse-up until it stops moving.

| Button | Row top at click | Final row top | Distinct positions | Elapsed |
| --- | ---: | ---: | ---: | ---: |
| Lower globe | 1736 | 925 | 13 | 255 ms |
| Upper favicon | −519 | 301 | 17 | 268 ms |

Both traces were monotonic. The viewport ran from y = 292 to 970.
The 36 pt rows returned 9 pt from the edge at either end. This matched
the horizontal inset of a 222 pt row in a 240 pt sidebar.

## Earlier visual checks

- The original clipped capsule lost its rim along the shoulders. Merging
  the body and tip with AppKit restored the continuous outline. In one
  light appearance capture the callout and toolbar toggle had interior
  RGB samples of (221, 232, 226) and (224, 234, 227) respectively.
- Compensating for the backing layer’s actual anchor eliminated sideways
  motion. During entry and exit at both edges the blue favicon stayed
  within 0.5 pt of the vertical centerline in measurable frames.
- On the dark lower button, mean RGB values in the body, shoulders and
  pointer were 85.6, 97.6 and 98.8 at rest, 82.3, 93.6 and 94.1 on hover,
  and 104.3, 113.9 and 115.2 during a press. The upper press also brightened
  all three regions. The upper hover capture was unchanged and the light
  run ended before a full sequence was recorded.

## Adoption checks

The standalone candidate based on `e102e9c8c` passed full zero-fuzz
preparation. All five files matched the accepted preview. Its arm64
browser repeated both clicks in the same fixture, with 17 and 14
distinct positions respectively. Both margins were 9 pt. See the
combined adoption record for final build and smoke results.

Manual scroll interruption, Reduce Motion, pinned-grid overflow,
detached sidebars and the older macOS fallback remain unverified.
