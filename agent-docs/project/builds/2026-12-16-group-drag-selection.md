# Group drag selection preview

Local arm64 preview on macOS component 3320b079d with
`helium/ui/group-drag-selection.patch` appended. SHA-256
`19229f88f388c3808e058f716afa9aadb55a27269867ac6bf1eaf8562f66b8d1`.
Series lint passed. Zero-fuzz replay matched all three preview sources.
The incremental build passed in 2m58s.

In a fresh profile with the sidebar pinned, use native mouse events and
observe chrome.tabs.onActivated, tab order and the active tab ID.

1. Drag an expanded two-tab group below the active loose tab and two other
   rows. The group collapsed, moved and expanded without activating a tab.
2. Drag a collapsed two-tab group past the same row and the first group.
   It stayed collapsed and the loose tab stayed active.
3. Select the second member of the expanded group and drag its header back
   above the loose tabs. The second member stayed active throughout.

All three passed with synthetic mouse input. Cross-window moves, Intel and
full preparation remain unverified for this preview.
