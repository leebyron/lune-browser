# Glass browser notices

Lune’s macOS toasts, floating page warnings, and hover-link URL previews use the toolbar’s regular AppKit Liquid Glass, profile tint, and Content Aware Chrome setting. Earlier macOS versions use the toolbar’s native visual-effect fallback. Browser-owned glyphs use 16-point SF Symbols in the notice text color. The sharing footer and sidebar use `interface.window.on.rectangle` for tab sharing.

## Toasts and link previews

- Center toasts 8 points below the window edge when the toolbar is hidden and 8 points below the 52-point toolbar when it is visible. Ease to the new position over 120 ms if the toolbar appears or disappears during a toast.
- Fade and drop toasts six points on entry over 180 ms. Fade and raise them over 130 ms on ordinary dismissal. A replacement fades the old toast in place. Reduce Motion suppresses the custom toast motion.
- A hovered link shows its URL in a bottom-left glass capsule. The existing URL formatting, sizing, and fades apply. When the pointer approaches the capsule, it can move to the other corner.

## Footer warnings

- Center each content-sized capsule in the footer stack and cap it at the available width. Keep its height and vertical position fixed during the 130 ms ease-out entry and 160 ms ease-out dismissal. Reflow the stack as the warning appears and after dismissal. Reduce Motion uses immediate transitions.
- Center the leading icon and trailing control on their respective capsule ends. A warning without a close control uses its final button’s vertical inset as the end inset. The close control shows its circular fill on pointer hover.
- Draw actions as flat, translucent AppKit buttons. For a pair with primary and secondary roles, use a slightly darker translucent fill on the primary. Use the system font weight for every button.
- Keep Learn More as a link before Opt Out in the DevTools process-sharing warning. The extension-install and blocked web-app update warnings use the close control for acknowledgment. Other actions retain their callbacks, focus, and accessibility.

See the [adoption validation record](../builds/2026-11-29-glass-notices.json).
