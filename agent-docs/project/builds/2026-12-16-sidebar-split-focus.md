# Sidebar split focus preview

Tested the local arm64 build on December 16, 2026 against main
`bf8ce9c06`, with `helium/ui/sidebar-split-focus.patch` appended to
the macOS series. Patch SHA-256
`115ca3384e9ef38f644f283ef5f2559cc5cad2abb16e2c47cae41eb717a6d21c`.
The patch passed series lint and zero-fuzz replay against the two original
prepared files. Both replayed files matched the preview. Incremental
build took 2m16s. Tested framework SHA-256
`376c7001837bdef6fb2f1a15082b863a4cc95e67310593092aee27caac72cebf`.

## Native regression

Use a temporary profile with a pinned 320 pt sidebar. Split Credits on
the left and About Version on the right. Keep a third tab outside the
split. The preview used native synthetic mouse and key events, window
titles and screenshots.

1. With the top toolbar, alternate left, right and left. The window title
   followed the clicked page each time. Switch to the third tab, then click
   the right half. About Version became active.
2. Enable the sidebar toolbar. Move across the halves. The hovered half
   showed its own address and the window title stayed unchanged.
3. Click the opposite label. Confirm the title changed and the editor
   expanded from that half with its full address selected. Type a character
   to replace the selection. Escape and repeat in reverse. Both directions
   passed. Returning from the third tab selected the targeted pane without
   opening an editor.
4. On the initial run one click changed the title without a visible panel
   at capture time. Repeated tests including a five-second hover and a
   fresh profile opened the correct editor. Lee accepted the native preview.

Strict preparation of macOS input `3320b079df92cccc2361205516ac0c4885d57614`
applied all 488 platform patches. Both changed files matched the preview.
See the [combined adoption record](2026-12-16-tabs-and-window-focus.md) for paired build and smoke results.
