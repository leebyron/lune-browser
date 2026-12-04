# Inline and Full Screen media controls

On macOS, the browser-provided HTML media controls follow the
[Picture-in-Picture](automatic-picture-in-picture.md) transport and timeline.
Pages that provide their own controls keep their own layout.

## Video

Inline video uses the PiP full-content fade. Play/Pause and the available
transport actions sit in the center. Seekable finite media offers ten-second
skips. Previous and Next appear as a pair when either Media Session action is
supported, with the unavailable action disabled. Enter Full Screen and Enter
Picture in Picture share a top-left glass pill when both actions are available.
A single available action uses a standalone glass button.

Full Screen uses square video corners and a 640 × 160 pt panel centered 32 pt
from the bottom, with the transport row centered vertically above the timeline
and the exit button at the top left. The panel has a 40% black tint with 2 pt
backdrop blur and equal 14 pt insets at the sides and bottom. Inline video
uses 12 pt insets. All bottom-row glass controls are 30 pt high.

## Audio and shared controls

Inline audio uses a 32% black backdrop with 2 pt blur and 10 pt insets on all
edges. Play/Pause shares one glass pill with visible transport actions. A
grouped button shows an inset hover background. A standalone button shades
across its surface. Glass controls have 4 pt backdrop blur. Pressing a button
brightens the fill and expands the glass surface and its contents around the
center. Wider pills scale by a smaller factor. Play and Pause scale through
zero over 240 ms.

The timeline and volume slider have a continuous baseline beneath the played
or filled portion. The thumb centers over the rail endpoints and appears
with the thicker rail on hover, focus, or drag. The clocks use white 12 pt
tabular digits, with the elapsed clock right-aligned in its column. Live audio
keeps the elapsed clock and a non-seekable rail that pulses during playback.
When paused or Reduce Motion is enabled, the rail is still.

The speaker uses `speaker.wave.3.fill` with its waves linked to volume,
including at zero. Mute shows `speaker.slash.fill`. The volume pill opens
after a 200 ms hover and holds the speaker in place while it expands.

## Narrow players

The ellipsis yields first, then the ten-second skips, then Previous and Next,
then the timestamps. The closed layout shows timestamps when at least half
the pill can be rail. The playtrack pill stays down to 80 px. When the clocks
hide, the rail endpoints align with the centers of the rounded ends. The
speaker toggle remains as long as it fits. Play/Pause has highest priority.
Compact video can move Play/Pause into the footer when the center is too short.

An open volume slider can temporarily reduce the rail to 25% of its pill and
keeps the closed layout's timestamps visible. If it would leave less than 25%
or reduce the playtrack pill below 80 px, the speaker is a standalone toggle.

## Native menus

The media context menu groups Play/Pause, Loop, Playback Speed, Show All
Controls, and available presentation commands before Download and the
remaining media commands. The inline ellipsis offers Loop, Playback Speed,
available presentation commands, and Download. The presentation labels are
**Enter Full Screen** and **Enter Picture in Picture**. Full Screen omits
both presentation commands, and its ellipsis omits Download and its separator.

Playback Speed shares the native choice picker with the toolbar's Zoom row.
The row highlights on hover or keyboard focus and clears the highlight while
its picker is open. Return, keypad Enter, Space, or Right Arrow opens the
picker. Up and Down move through choices, Return or keypad Enter selects,
and Left Arrow or Escape closes the picker. The picker aligns with the row's
current value. Standard playback speed reads **Normal** and other speeds use
localized numbers followed by x.

See the [paired build and focused checks](../builds/2026-12-04-inline-media-controls.json).
