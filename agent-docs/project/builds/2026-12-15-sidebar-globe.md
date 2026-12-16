# Reusing the fallback globe

On the e28e158a2 arm64 control, 560 of 1,336 sampled main-thread stacks during sequential close reached the globe through tab painting and 165 through native menus. The accepted preview changed only the fallback image cache. The separate Older Tabs index experiment is excluded.

Four alternating pairs per size used disposable, ad hoc signed builds, isolated profiles, a loopback page without a favicon, 1280 × 800 windows and a dashboard. Open and close are sequential DevTools requests for all but the dashboard. The 200-tab open includes 250 ms pacing every 20 targets. Selection measures native sidebar AXPress to observed window title, twelve actions per trial. Times are medians in milliseconds. Ranges cover the paired changes, with negative values indicating faster completion.

| Tabs | Action | Control | Cache | Paired range |
| --- | --- | ---: | ---: | ---: |
| 20 | Open | 174 | 160 | −45 to +9 |
| 20 | Select | 13.2 | 10.7 | −5.2 to +8.1 |
| 20 | Close | 281 | 164 | −252 to +251 |
| 200 | Open | 7889 | 4274 | −3833 to −176 |
| 200 | Select | 18.6 | 13.7 | −9.7 to +8.4 |
| 200 | Close | 9700 | 1916 | −8208 to −146 |

One large pair showed little benefit and slower selection. Helium 0.23.1.1 remained faster in two reversed scroll triplets. The candidate increased paired process-tree footprint five seconds after closing by a median 10 MB at 200 tabs. Group toggles had variable callback times, with 14 of 24 over 100 ms versus 11 on control. No general memory, group speed or real-site favicon improvement is claimed.

Two relaunches of an eight-tab seeded session preserved identities, group membership, restored order and three frozen Older dates and close clocks. The [focused fixture](../../../scripts/check-sidebar-globe.py) compiles the production function against a counted renderer and test LRU. It checks 200 repeated requests, tint and alpha, eviction, geometry and failed render and crop retries. Both arm64 and x86_64 under Rosetta passed on replayed source. Combined build validation is separate.

Preview framework SHA-256 after signing was `439865cb3907c42dbb03c855065084416644ca372f50c17275a1b072c7a0e01e`. The exported patch SHA-256 was `588243bd06db4b151714843155a13ce5d62bc27c406aae87c35901d572f0de59`.
