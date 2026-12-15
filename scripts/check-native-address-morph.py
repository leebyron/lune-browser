#!/usr/bin/env python3
"""Resize the production sidebar mask twice on a deterministic AppKit timeline."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path)
parser.add_argument('--arch', choices=('arm64', 'x86_64'), required=True)
args = parser.parse_args()
src = args.source.resolve()
frame = (src / 'chrome/browser/ui/views/frame/browser_frame_view_mac.mm').read_text()
start = frame.index('- (void)animateSidebarMask {')
end = frame.index('- (void)morphFromTab {', start)
methods = frame[start:end].split('- (void)hideSourcePin {', 1)[0]
methods = methods.replace('CACurrentMediaTime()', 'nowForTest')
fixture = r'''
#import <AppKit/AppKit.h>
#import <QuartzCore/QuartzCore.h>
#include "ui/gfx/geometry/cubic_bezier.h"
#undef NDEBUG
#include <initializer_list>
#include <cassert>

static CFTimeInterval nowForTest;
@interface Editor : NSView <CAAnimationDelegate>
@property BOOL resultsAbove;
@end
@implementation Editor {
  NSView* _material;
  NSTextField* _address;
  BOOL _pendingPinMorph;
  NSRect _sidebarMorphSource;
  CGFloat _sidebarMorphRadius;
  CFTimeInterval _sidebarMorphStart;
  CFTimeInterval _sidebarMorphEnd;
}
PRODUCTION_METHODS

- (void)checkResizeFrom:(NSRect)tile {
  _material = [[NSView alloc] initWithFrame:self.bounds];
  _material.wantsLayer = YES;
  _material.autoresizingMask = NSViewWidthSizable | NSViewHeightSizable;
  [self addSubview:_material];
  _address = [[NSTextField alloc] init];
  _sidebarMorphSource = tile;
  _sidebarMorphRadius = 9;
  nowForTest = _sidebarMorphStart = CACurrentMediaTime();
  _sidebarMorphEnd = nowForTest + .180;
  _pendingPinMorph = HAS_PIN_HANDOFF && NSMinX(tile) > 0;
  [self animateSidebarMask];
  if (_pendingPinMorph) {
    // A resize before the first commit must still start at the pin.
    nowForTest += .04;
    [self setFrameSize:NSMakeSize(416, 204)];
    CABasicAnimation* initial =
        (CABasicAnimation*)[_material.layer.mask animationForKey:@"sidebarMorph"];
    assert(initial.delegate == self && initial.beginTime == 0);
    NSRect first = CGPathGetBoundingBox((__bridge CGPathRef)initial.fromValue);
    assert(NSMinX(first) == NSMinX(tile) && NSWidth(first) == NSWidth(tile));
    _pendingPinMorph = NO;
    _sidebarMorphStart = nowForTest;
    _sidebarMorphEnd = nowForTest + .180;
  }
  const double deadline = _sidebarMorphEnd;
  CGFloat previousWidth = NSWidth(tile);
  CGFloat previousX = NSMinX(tile);
  for (int height : {308, 204}) {
    CAShapeLayer* old = (CAShapeLayer*)_material.layer.mask;
    nowForTest += .045;
    [self setFrameSize:NSMakeSize(416, height)];
    CAShapeLayer* mask = (CAShapeLayer*)_material.layer.mask;
    assert(mask && mask != old && NSEqualRects(mask.frame, self.bounds));
    CABasicAnimation* motion = (CABasicAnimation*)[mask animationForKey:@"sidebarMorph"];
    assert(fabs(motion.beginTime + motion.duration - deadline) < .00001);
    NSRect from = CGPathGetBoundingBox((__bridge CGPathRef)motion.fromValue);
    assert(self.resultsAbove ? NSMinY(from) == 0 : fabs(NSMaxY(from) - height) < .001);
    assert(NSWidth(from) > previousWidth && NSWidth(from) < 416);
    assert(previousX == 0 ? NSMinX(from) == 0 :
                            NSMinX(from) > 0 && NSMinX(from) < previousX);
    previousX = NSMinX(from);
    assert(NSEqualRects(CGPathGetBoundingBox(mask.path), self.bounds));
    previousWidth = NSWidth(from);
  }
}
@end

int main() { @autoreleasepool {
  [NSApplication sharedApplication];
  for (bool above : {false, true}) {
    for (NSRect tile : {NSMakeRect(0, 0, 200, 32),
                        NSMakeRect(8, 0, 52, 36),
                        NSMakeRect(356, 0, 52, 36)}) {
      Editor* editor = [[Editor alloc] initWithFrame:NSMakeRect(0, 0, 416, 152)];
      editor.resultsAbove = above;
      if (!above)
        tile.origin.y = NSHeight(editor.bounds) - NSHeight(tile);
      [editor checkResizeFrom:tile];
    }
  }
  puts("PASS: sidebar mask tracks 2 to 5 to 3 results above and below, retaining input edge and deadline");
} }
'''.replace('PRODUCTION_METHODS', methods)
fixture = fixture.replace('HAS_PIN_HANDOFF', 'YES' if '_pendingPinMorph' in methods else 'NO')

with tempfile.TemporaryDirectory(prefix='lune-address-morph-') as tmp:
    out = Path(tmp)
    (out / 'check.mm').write_text(fixture)
    gen = src / 'out' / ('Default' if args.arch == 'arm64' else 'Intel') / 'gen'
    allocator = 'base/allocator/partition_allocator/src'
    clang = ['xcrun', 'clang++', '-std=c++20', '-DNDEBUG', '-I', src, '-I', gen,
             '-I', src / allocator, '-I', gen / allocator, '-arch', args.arch]
    subprocess.run([*clang, '-c', src / 'ui/gfx/geometry/cubic_bezier.cc',
                    '-o', out / 'curve.o'], check=True)
    subprocess.run([*clang, '-fobjc-arc', '-framework', 'AppKit', '-framework', 'QuartzCore',
                    out / 'check.mm', out / 'curve.o', '-o', out / 'check'], check=True)
    subprocess.run(['/usr/bin/arch', '-' + args.arch, out / 'check'], check=True)
