# Theme edges

The accepted arm64 preview used Custom seed `#00caff`. In Settings → Appearance, Reset to default matched the Interface size dropdown in both appearances. Button text and dropdown colors were unchanged. In Customize Toolbar, the divider below Main Menu blended with the underlying card. The segmented button mapping was checked in source.

| Appearance | Button and dropdown border | Divider |
| --- | --- | --- |
| Light | `#bec8ce` | 6% black |
| Dark | `#6f787e` | 10% white |

The accepted quilt patch `helium/ui/neutral-theme-edges.patch` has SHA-256 `2676cce03984bcde481cfed96492974254dadc6e54c8344232b1c455177cbf1f`. Its two color mixers matched the isolated strict preparation byte for byte. The automated check compares computed button, dropdown, label and divider colors against the preview in both appearances.
