# Scroll to the current tab

When the selected row scrolls entirely out of view, a glass bubble points
toward it from the top or bottom center of its scroll area. Pinned and regular
tabs scroll independently. The favicon sits in the center of a
32 px circle. A five-pixel pointer flows into its edge like the pointer on
a macOS Dock tooltip. Missing and default favicons use the sidebar’s
SF Symbol globe.

Use the toolbar’s native glass surface, appearance, theme tint and
content-aware backdrop setting. On macOS 26 and later, let AppKit merge
the circular body and tip in an NSGlassEffectContainerView. The system
draws the rim around the whole outline. Masking a larger glass capsule
cuts away its highlights. On older systems, clip the within-window visual
effect to the callout shape. The native surface passes pointer input
through to the underlying button.

The bubble fades and scales in over 190 ms and out over 145 ms. The point
stays fixed ten logical pixels from the viewport edge. The favicon travels
straight toward or away from that point along the vertical centerline.
Use the backing layer’s actual anchor on both axes when scaling. Reversing
scroll direction mid-transition reverses the animation from its current progress.
Reduced Motion skips the transition.

Hover slightly darkens the entire glass shape, including the shoulders
and pointer. Pressing brightens the same outline and grows the bubble by
6% from its tip. Keep the favicon above both fills. Use the same
35 ms press, 100 ms scale release and 420 ms glow release as the
picture-in-picture buttons. Reduce Motion keeps the color changes and
skips the growth.

Clicking scrolls the same tab into view over 260 ms with a fast-out,
slow-in curve. Manual scrolling takes over immediately. Reduce Motion
returns the tab directly. Finish the scroll even as the button fades,
leaving the same clearance above or below the row as along its sides.
Use the tab layout’s horizontal padding
plus any extra sidebar content inset. Limit the margin to available scroll
range and leave room for the full row in small viewports.

As soon as any part of its row returns, the button stops receiving input
and starts disappearing. It takes no space in the list. The tooltip and accessible name are “Scroll to current tab”.

## Preview checks

Select the first tab in an overflowing sidebar and scroll to the end. Click
the upward-pointing bubble and verify the first row returns. Repeat from the
last tab. Check a site favicon and a tab without one. Scroll back over the
control and watch the tip during both transitions. In light and dark
appearances, hover and hold the button at each edge. Check that the
background darkens, then brightens on press while the tip stays still.

[Arm64 preview evidence](../builds/2026-12-15-active-tab-reveal.md)
