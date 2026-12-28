#!/usr/bin/env python3
"""Compare real AppKit window buttons across sidebar address focus changes."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
parser.add_argument("--arch", required=True, choices=("arm64", "x86_64"))
args = parser.parse_args()
frame = (args.source / "chrome/browser/ui/views/frame/browser_frame_view_mac.mm").read_text()
window = args.source / "components/remote_cocoa/app_shim/browser_native_widget_window_mac"
header = window.with_suffix(".h").read_text()
impl = window.with_suffix(".mm").read_text()
assert "_tabPanel = [[HeliumAddressPanel alloc]" in frame
assert "panel_ = [[HeliumKeyablePanel alloc]" in frame
start = frame.index("@interface HeliumKeyablePanel :")
panels = frame[start:frame.index("@end", frame.index("@implementation HeliumAddressPanel")) + 4]
start = impl.index("- (BOOL)hasKeyAppearance {")
appearance = impl[start:impl.index("\n}", start) + 2]
start = header.index("@protocol BrowserChromeEditingPanel")
protocol = header[start:header.index("@end", start) + 4]

fixture = r'''
#import <AppKit/AppKit.h>
#include <cassert>
#include <initializer_list>
@interface NSWindow (KeyAppearance)
- (BOOL)hasKeyAppearance;
@end
PROTOCOL
PANELS
@interface Browser : NSWindow
@end
@implementation Browser
APPEARANCE
@end

void Pump() {
  NSDate* end = [NSDate dateWithTimeIntervalSinceNow:0.3];
  while (end.timeIntervalSinceNow > 0) {
    NSEvent* event = [NSApp nextEventMatchingMask:NSEventMaskAny untilDate:end
                                          inMode:NSDefaultRunLoopMode dequeue:YES];
    if (event) [NSApp sendEvent:event];
    [NSApp updateWindows];
  }
}

// Sample away from the hover glyph. Compare against this Mac's appearance,
// including Graphite and accessibility settings, without hard-coded colors.
NSArray* Samples(NSWindow* window) {
  Pump();
  NSMutableArray* result = [NSMutableArray array];
  for (NSButton* button in window.contentView.subviews) {
    assert(button.enabled);
    auto* rep = [button bitmapImageRepForCachingDisplayInRect:button.bounds];
    [button cacheDisplayInRect:button.bounds toBitmapImageRep:rep];
    [result addObject:[rep colorAtX:rep.pixelsWide / 3 y:rep.pixelsHigh / 2]];
  }
  assert(result.count == 3);
  return result;
}

int main() { @autoreleasepool {
  [NSApplication sharedApplication];
  [NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
  [NSApp finishLaunching];
  [NSApp activateIgnoringOtherApps:YES];
  auto style = NSWindowStyleMaskTitled | NSWindowStyleMaskClosable |
               NSWindowStyleMaskMiniaturizable | NSWindowStyleMaskResizable;
  Browser* host = [[Browser alloc] initWithContentRect:NSMakeRect(100,200,500,350)
      styleMask:style backing:NSBackingStoreBuffered defer:NO];
  int x = 40;
  for (auto type : {NSWindowCloseButton, NSWindowMiniaturizeButton, NSWindowZoomButton}) {
    NSButton* button = [NSWindow standardWindowButton:type forStyleMask:style];
    [host.contentView addSubview:button];
    [button setFrameOrigin:NSMakePoint(x, 250)];
    x += 24;
  }
  [host makeKeyAndOrderFront:nil];
  NSArray* active = Samples(host);
  assert(host.keyWindow && host.mainWindow);
  auto panel = ^(Class cls) {
    NSPanel* child = [[cls alloc] initWithContentRect:NSMakeRect(210,260,300,120)
        styleMask:NSWindowStyleMaskBorderless backing:NSBackingStoreBuffered defer:NO];
    [host addChildWindow:child ordered:NSWindowAbove];
    [child makeKeyWindow];
    return child;
  };
  NSPanel* editor = panel(HeliumAddressPanel.class);
  NSTextField* field = [NSTextField textFieldWithString:@"example.org"];
  [editor.contentView addSubview:field];
  [editor makeFirstResponder:field];
  assert([Samples(host) isEqual:active]);
  assert(host.mainWindow && !host.keyWindow && editor.keyWindow && field.currentEditor);
  NSPanel* footer = panel(HeliumKeyablePanel.class);
  NSArray* inactive = Samples(host);
  assert(footer.keyWindow && host.mainWindow && ![host hasKeyAppearance]);
  for (int i = 0; i < 3; ++i) assert(![inactive[i] isEqual:active[i]]);
  [editor makeKeyWindow];
  assert([Samples(host) isEqual:active]);
  Browser* other = [[Browser alloc] initWithContentRect:NSMakeRect(500,200,400,300)
      styleMask:style backing:NSBackingStoreBuffered defer:NO];
  [other makeKeyAndOrderFront:nil];
  assert([Samples(host) isEqual:inactive]);
  assert(other.keyWindow && !host.mainWindow);
  [host makeKeyAndOrderFront:nil];
  assert([Samples(host) isEqual:active]);
  puts("PASS address field focus, all three traffic lights, footer, other window and return");
} }
'''
with tempfile.TemporaryDirectory(prefix="lune-address-lights-") as temp:
    path = Path(temp) / "lights.mm"
    path.write_text(fixture.replace("PROTOCOL", protocol).replace("PANELS", panels)
                    .replace("APPEARANCE", appearance))
    binary = path.with_suffix("")
    subprocess.run(["xcrun", "clang++", "-arch", args.arch, "-std=c++20", "-fobjc-arc",
                    "-framework", "AppKit", str(path), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
