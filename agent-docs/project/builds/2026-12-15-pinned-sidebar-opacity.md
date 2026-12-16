# Sidebar opacity

## Solid pinned backing in macOS fullscreen

This arm64 iteration restores the original solid fill for pinned app
fullscreen and leaves windowed and detached opacity adjustable. The patch
matches the isolated macOS export and passes lint. The 22 backing cases
include entry and exit at 0%, 43.7%, 70% and 100%. Native sidebar theme
and tab selection checks passed.

| SHA-256 | Input or output |
| --- | --- |
| `f4e1f1496dd8293db238da44fea47afb75288b681566f8ec97e3e1500ca8c28e` | Quilt patch |
| `038b3ac8c7d71fe7ee6a31393d73218294c25f4309357f88853d4f7124f89960` | Lune Framework |
| `8c6bc83d61dfa165969734a1542b890f0a0f174ccbf8e10ea0474d594a9cc234` | resources.pak |

Active Lune windows sampled 85 pt from the left and 410 pt from the top
produced the same fullscreen RGB at 0%, 70% and 100%. Each matched its
windowed 100% reference. The preference read 70% on exit and the window
returned to the previous 70% sample.

| Appearance | Windowed 70% before and after | Fullscreen 70% before fix | Fullscreen after fix |
| --- | --- | --- | --- |
| Light | 218, 224, 215 | 198, 203, 195 | 230, 235, 227 |
| Dark | 54, 74, 86 | 30, 49, 62 | 33, 53, 67 |

## Slider checks

The built slider keyboard methods passed 8,008 cases across
1,001 tenth-percent values, four arrow keys and two text directions.

In pinned Light and detached Dark, both panels opened at 70% and both
handles reported a computed box shadow of none. Pointer events five CSS
pixels either side of 70% returned 70%. At seven pixels they produced
fractional values. Home and End reached 0% and 100% and the profile saved
40.6% on exit. At 0% the tinted glass still sampled the backing surface.
At 100% the detached Dark fill measured (37, 52, 66) over both page colors.
