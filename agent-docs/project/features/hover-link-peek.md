# Link Peek on hover

**Preview links on hover** is on by default in Appearance settings. A saved
hover preference takes precedence. The former click preference has no effect.
Shift-clicks, new-tab links and popups follow normal browser behavior unless
the user selects an open preview. Only HTTP(S) links qualify, excluding downloads.
Links that open a new browsing context start a two-second dwell. Holding Shift starts a 750-millisecond
dwell and makes other eligible hyperlinks qualify, including when pressed after
the pointer is already over a link. Releasing Shift before the dwell completes
resets the timer. In the local [Side by Side preview](side-by-side-tabs.md), Command and
Option together use the same dwell to preview a right pane. This gesture
is suppressed in an existing set, where Command-Option-click reuses a pane.
Control or either Command or Option alone suppresses the dwell.
While a hover peek is open and for three seconds after it closes, the dwell
for another eligible link is 500 milliseconds, including with Shift held.
Each new peek keeps this shorter timer active through its own close.

Blink reports hyperlink hit tests. The browser evaluates native modifiers
and tracks the source document. At least 75% of the popover’s area must lie
inside the source browser window. The body slides along the edge while the
native arrow stays aligned with the cursor, about 16 points away. A link near
a corner can therefore open a full-size preview with its arrow near one end.
The popover opens to the right at the requested size whenever it fits on the
desktop and at least 75% remains inside the browser window. Otherwise it
chooses the largest fit, favoring greater overlap when sizes are equal. If
no side meets the 75% minimum at the requested size, the preview shrinks at
the viewport’s aspect ratio. Moving or resizing the browser window triggers
a fresh placement check.
AppKit animates the entrance from that anchor when system motion is enabled.
The preview uses the source browser window’s color scheme from preload through
expansion. A site that follows the browser’s appearance therefore stays light
when Lune is set to Light on a dark desktop, and stays dark in the reverse case.
Hover previews attach Chromium’s tab preference helper before
navigation, so changes to profile settings such as the default font size reach
the page while the preview is open. The destination’s saved site zoom applies
independently of the preview’s Page scale. With macOS Reduce Motion enabled,
the page sees the reduced-motion preference and the native preview opens,
closes, and expands into a tab without animation.
The page extends to the native rounded corners. On macOS 14 and later, the
popover clips a reflection of the live page edge into its arrow, so scrolling
content and the surrounding page background meet at the same seam.

**Preview size** and **Page scale** are independent controls in Appearance settings. The preview size targets 20–60% of the destination viewport, subject
to the available screen space. The page can be drawn at 20–100% scale.
Both start at 50%, so a half-size preview has the same layout viewport as
the destination. A Shift preview from a side-by-side tab uses the full
page area of the set. A Command-Option preview uses the new right half.
At 50% preview size and 67% page scale, the preview lays the
page out at about 75% of the source viewport while drawing text larger.
At 100% page scale, the preview shows the page at full size in a smaller
viewport.

The preview accepts wheel and trackpad scrolling. A left click on the
preview or its source link opens the already-loaded page in a new tab.
For a Command-Option preview the new tab opens beside the source page.
The source shrinks in sync with the preview's expansion.
The live page expands over 240 milliseconds with an ease-out curve while
the display scale returns to 100%. During the final handoff, a temporary
window displays the same live renderer surface as the preview. The preview
stays visible until that window presents. The tab then takes ownership of
the page and replaces the temporary window when its own frame is on screen.
The native context menu offers
Open Link in New Tab, Open Link in Side by Side on a standalone page, the hover toggle, and presets
that resize or rescale the current preview immediately. Switching the hover
preference off in the menu lets the current preview stay open until dismissal.
Moving farther than 32 points from the popover starts a 110-millisecond fade.
The popover stops accepting input as the fade starts. With reduced motion,
it closes immediately.
Hovering over another eligible link in this area starts a fresh dwell.
The new preview replaces the current one when that dwell completes. Escape,
a click outside the popover, and leaving the source tab or window also dismiss it.

The preview starts its document request 300 milliseconds before the dwell
deadline. Leaving the link or otherwise cancelling that dwell discards the
pending navigation and aborts an outstanding request. When the dwell completes,
the popover uses that same navigation. Redirects and page scripts wait until
the popover has its viewport. Hover navigation carries no click activation or
outgoing click referrer. Script-driven actions without a hyperlink have no
hover destination.

## Native preview verification

In the December 7 arm64 preview, a continuously moving marker stayed visible
when opening the page from either the bubble or the source link. With a 50%
bubble and 67% page scale, the longest repeated marker position in the first
750 milliseconds at full size dropped from 100 to 33 milliseconds for a bubble
click and from 133 to 33 milliseconds for a source-link click. The recordings
were sampled at 60 Hz. The default 50% page scale also measured 33 milliseconds
and preserved the layout viewport throughout expansion. Each test observed one
page load and retained the original JavaScript state and animation.

On Wikipedia, scrolling the *Internet* article in the preview left it at the
same 625-pixel scroll offset in the tab. Article detail remained visible in
all 68 samples around the click.

The placement and dismissal preview was exercised on all four sides of an
anchor. In 477 samples at 60 Hz, the arrow and adjacent page edge changed
from orange to blue on the same frame as the test page scrolled. The first
solid-colored tip pixel was 18–19 points from the pointer. The exit recording
showed intermediate opacity levels before the window disappeared.

A local HTTP fixture observed one document request per completed hover. During
a cold hover the request arrived at 1.71 seconds. With a peek already open
for over three seconds, the replacement request arrived at 234 milliseconds
and the new page ran its first script at 566 milliseconds. The shorter dwell
also worked after dismissal and after opening a peek as a tab. Leaving during
a pending response closed the server connection. Leaving after a response
arrived but before the bubble opened prevented its script from running.

An AppKit placement check measured the actual popover window at 1,716
combinations of cursor position, browser window geometry, and target size
(20%, 50%, and 60%). It covered wide and narrow windows, windows at the
screen edge, and a window partly offscreen. With the movable arrow, 1,713
placements retained the full requested size. The smallest observed overlap
was 75.7% of the popover area.

Live browser checks covered twelve cursor positions each at 50% and 60% preview
size. All twenty-four kept the requested page dimensions. At both sizes the
popover opened right with about 77% of its area inside the browser window
and opened left when the right side would have kept about 73% inside.
At the lower-right link, the painted tip
was 161 and 198 points off center respectively. Scrolling changed the color
of the page and its arrow at both sizes. The tests also checked a moving page
element to catch a hidden preloaded view showing only its background.

With the 32-point keep-open distance, a live pointer test held the preview
open at exactly 32 points from an edge and dismissed it at 33. Diagonal
movements past a corner also respected the radial distance.

The [display preference fixture](../../../scripts/fixtures/link-peek-preferences.html)
can be served over local HTTP to compare the page’s initial and current settings
in a preview and after expansion. In the arm64 preview build, changing the default
font from 20 to 26 pixels updated the open preview before expansion. The
destination retained its saved 120% site zoom and loaded once. With Reduce Motion
enabled, expansion reported one viewport width. With motion enabled, it reported
twelve. Increased contrast and forced page colors were both visible to the page
from its first script through expansion.

The [paired build verification](../builds/2026-12-08-hover-link-peek.json)
records the macOS input and the checks run for its adoption.
The [display preference verification](../builds/2026-12-08-link-peek-display-preferences.json)
records the appearance, live font size, site zoom, contrast, and motion checks
for the updated macOS input.

The [hover-only verification](../builds/2026-12-10-hover-only-link-peek.json)
records both packaged Settings checks, native dwell timings and navigation
with the former click preference saved on.
