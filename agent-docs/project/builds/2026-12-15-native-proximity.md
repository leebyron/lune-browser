# Native chrome proximity

The macOS patches `native-idle-polling` and `native-proximity-events` remove
unnecessary collapse and refresh work, then replace the active window's
continuous proximity check with AppKit movement notifications. The global
monitor requests mouse movement only. Local observation covers other Lune
windows and left-button release. The existing hit tests decide presentation.

## Preview measurements

Four interleaved arm64 triplets on December 15 used Lune at `e28e158a2`
with the first patch, the same input with both patches, and Helium 0.23.1.1.
The two Lune builds used Chromium 159.0.8154.59 and Helium used 159.0.8154.58.
The browser process used isolated profiles and a single local page. Movement
samples posted 180 mouse moves per condition. Each launch verified the
framework hash before and after execution. Earlier disposable copies that
auto-updated were excluded. Final trials routed updates to loopback.

| Median | First patch | Both | Helium | Paired change from first, median [range] |
| --- | ---: | ---: | ---: | ---: |
| Idle CPU, % of one core | 0.716 | 0.176 | 0.178 | −0.535 [−0.600, −0.405] |
| Interrupt wakeups/s | 33.65 | 22.43 | 22.12 | −11.25 [−12.02, −10.68] |
| Exterior movement CPU | 1.933 | 1.580 | 1.272 | −0.353 [−0.512, −0.173] |
| Interior movement CPU | 4.796 | 4.688 | 2.952 | −0.107 [−0.428, +0.429] |

The three-second idle traces recorded 29–30 proximity callbacks with the
first patch and zero with both. The paired idle CPU difference from Helium
ranged from −0.020 to +0.026 points. The short samples on an active desktop
cannot establish equivalence or battery impact. Interior motion still costs
more than Helium. Raw samples, traces and identities are retained locally in
`.work/perf-helium/chrome/event/final/`.

## Native checks

The preview revealed the toolbar and sidebar from 10 points outside,
dismissed them on departure, followed a window moved under the stationary
pointer, and revealed the toolbar at the fullscreen menu strip. Dragging
at 27 points moved the window while dragging at 60 points did not.
Notification-based menu retention passed. The remote green-button menu
fixture requires an AppKit field absent on this Mac, including on the
control. Remote tracking, permissions-denied behavior and Dock transitions
remain unverified. Pointer warps without a movement event may wait for
another invalidation.

The adoption commit records the paired build and smoke results. The
performance samples describe the isolated preview before later UI inputs.

## Combined adoption

The complete series on `95a4b8703` passed zero-fuzz preparation. The four
expected source files matched the focused replay. The only difference
from the first combined replay was the corrected Helium license comment
in the new header. All other 573,065 source file hashes matched.

Both arm64 and x86_64 under Rosetta passed the geometry, drag, focus,
toolbar and globe fixtures and browser smoke tests. Disposable copies
of both builds passed the exterior edge, fullscreen strip and stationary
pointer checks. Three seconds at rest in each active window produced no
proximity timer callbacks. The first Intel probe timed out at startup.
A longer DevTools wait passed on the same signed copy. The remote menu
limitation above still applies.
