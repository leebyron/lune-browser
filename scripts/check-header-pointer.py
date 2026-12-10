#!/usr/bin/env python3
"""Exercise Cocoa renderer hover and drag routing beneath overlapping chrome."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path)
parser.add_argument('--arch', choices=('arm64', 'x86_64'), required=True)
args = parser.parse_args()
source = (args.source / 'content/app_shim_remote_cocoa/render_widget_host_view_cocoa.mm').read_text()


def method(signature):
    start = source.index(signature + ' {')
    return source[start:source.index('\n}', start) + 2]


fixture = r'''
#import <AppKit/AppKit.h>
#include <cassert>
enum class AcceptMouseEvents { kAlways, kWhenInActiveWindow, kWhenInActiveApp };
@interface Page : NSView {
 @public
 BOOL _hasOpenMouseDown;
 BOOL _mouseEventWasIgnored;
 NSCursor* _currentCursor;
}
@end
@implementation Page
- (AcceptMouseEvents)acceptsMouseEventsOption { return AcceptMouseEvents::kAlways; }
- (BOOL)shouldChangeCurrentCursor { return NO; }
''' + method('- (BOOL)shouldIgnoreMouseEvent:(NSEvent*)theEvent') + '\n' + method(
    '- (void)updateCursor:(NSCursor*)cursor') + r'''
@end
int main() {
 @autoreleasepool {
  [NSApplication sharedApplication];
  NSWindow* window = [[NSWindow alloc] initWithContentRect:NSMakeRect(0,0,800,600)
      styleMask:NSWindowStyleMaskBorderless backing:NSBackingStoreBuffered defer:NO];
  NSView* root = window.contentView;
  Page* page = [[Page alloc] initWithFrame:root.bounds];
  NSView* bar = [[NSView alloc] initWithFrame:NSMakeRect(200,556,400,36)];
  [root addSubview:page];
  [root addSubview:bar];
  auto ignored = [&](NSEventType type, CGFloat y) {
    NSEvent* event = [NSEvent mouseEventWithType:type location:NSMakePoint(400,y)
        modifierFlags:0 timestamp:1 windowNumber:window.windowNumber context:nil
        eventNumber:1 clickCount:1 pressure:0];
    return [page shouldIgnoreMouseEvent:event];
  };
  assert(!ignored(NSEventTypeMouseMoved, 500));
  assert(ignored(NSEventTypeMouseMoved, 570));
  page->_hasOpenMouseDown = YES;
  assert(!ignored(NSEventTypeLeftMouseDragged, 570));
  assert(!ignored(NSEventTypeLeftMouseUp, 570));
  // Simulate a release consumed by another native event loop.
  assert(ignored(NSEventTypeMouseMoved, 570));
  page->_mouseEventWasIgnored = YES;
  [page updateCursor:NSCursor.IBeamCursor];
  assert(!page->_currentCursor);
  bar.hidden = YES;
  assert(!ignored(NSEventTypeMouseMoved, 570));
  page->_mouseEventWasIgnored = NO;
  [page updateCursor:NSCursor.IBeamCursor];
  assert(page->_currentCursor == NSCursor.IBeamCursor);
 }
}
'''
with tempfile.TemporaryDirectory() as directory:
    binary = Path(directory) / 'pointer'
    subprocess.run(['xcrun', 'clang++', '-arch', args.arch, '-std=c++20',
                    '-fobjc-arc', '-framework', 'AppKit', '-x', 'objective-c++',
                    '-', '-o', binary], input=fixture, text=True, check=True)
    subprocess.run([binary], check=True)
print(f'{args.arch} header pointer checks passed')
