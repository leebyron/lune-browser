#!/usr/bin/env python3
"""Check native toolbar symbols, semantic colors, and press-menu routing."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path)
parser.add_argument('--arch', choices=('arm64', 'x86_64'))
parser.add_argument('--symbols-only', action='store_true',
                    help='Check symbol rendering and semantic colors without input fixtures')
parser.add_argument('--matching-media-ring', action='store_true',
                    help='Require Media Controls and Downloads to share their outer ring')
parser.add_argument('--centered-media-transport', action='store_true',
                    help='Check optical alignment of the ten-second playback symbols')
parser.add_argument('--centered-extensions', action='store_true',
                    help='Check the visual center of the Extensions toolbar symbol')
args = parser.parse_args()
root = args.source / 'chrome/browser/ui/views/helium'
source = (root / 'native_frame_materials_mac.mm').read_text()
header = (root / 'native_frame_materials.h').read_text()
start = header.index('enum class NativeGlassColorRole')
enum = header[start:header.index('};', start) + 2]
start = source.index('\n    switch (role) {')
end = source.index('    NSColor* color =', start)
color_switch = source[start:end].replace('views::FooterPopupDirection(view->GetWidget())', 'footer')
selector = 'NSColor* SelectColor(NativeGlassColorRole role, bool footer=false) {\nNSColor* semantic=NSColor.labelColor;\n' + color_switch + 'return semantic;\n}\n'
start = source.rindex('namespace {', 0, source.index('constexpr int kNativeDownloadToolbarSymbolPointSize'))
end = source.index('\ngfx::ImageSkia NativeUBlockToolbarIcon(', start)
artwork_size = header.index('inline constexpr int kNativeToolbarArtworkSize')
render_start = source.rindex('gfx::ImageSkia RenderToolbarSymbol(')
render_start = source.rindex('namespace {', 0, render_start)
render_function = source.index('gfx::ImageSkia NativeToolbarSymbolForName(', render_start)
render_end = source.index('\n}', render_function) + 2
symbol_decl = header.index('gfx::ImageSkia NativeToolbarSymbolForName(')
symbol = (header[artwork_size:header.index('\n', artwork_size)] + '\n' +
          header[symbol_decl:header.index(';', symbol_decl) + 1] + '\n' +
          source[start:end] + '\n' + source[render_start:render_end])
symbol_constants = (args.source / 'chrome/browser/ui/helium/helium_command_symbols.h').read_text()
symbol_constants += '\nnamespace command_symbols = helium::command_symbols;\n'
action_source = (root / 'native_frame_materials.cc').read_text()
start = action_source.index('const char* NativeToolbarSymbolNameForAction(')
end = action_source.index('\n}', start) + 2
action_symbols = ('enum { kActionDevTools, kActionTaskManager, kActionSidePanelShowBookmarks, '
                  'kActionSidePanelShowCustomizeChrome, '
                  'kActionSidePanelShowCustomizeChromeToolbar, kActionTabSearch };\n' +
                  action_source[start:end])
frame = (args.source / 'chrome/browser/ui/views/frame/browser_frame_view_mac.mm').read_text()
start = frame.index('constexpr CGFloat kToolbarHoverDiameter')
end = frame.index('\n}  // namespace', start)
highlight_helpers = frame[start:end] + '\n'
start = frame.index('@interface HeliumGlassToolbarButton')
end = frame.index('\n@end', frame.index('@implementation HeliumSemanticToolbarButton', start))
glass_button = frame[start:end + len('\n@end')] + '\n'
start = frame.index('@interface HeliumHeaderSymbolButton')
end = frame.index('\n@end', frame.index('@implementation HeliumHeaderSymbolButton', start))
header_button = highlight_helpers + glass_button + frame[start:end + len('\n@end')] + '\n'
start = frame.index('static NSRect HeliumAddressEditingFrame(')
end = frame.index('\n}', start) + 2
address_editing_frame = frame[start:end] + '\n'
start = frame.index('  const CGFloat trailing = NSWidth(_controls.bounds) - 18')
end = frame.index('\n', frame.index('editing ? HeliumAddressEditingFrame(field_bounds)', start))
address_layout = address_editing_frame + (
    'void ApplyAddressLayout(NSView* _controls, NSView* _addressContainer, '
    'NSTextField* _address, bool show_reload, bool editing, CGFloat outset = 0, '
    'LayoutHost* self = nil, NSRect site_frame = NSZeroRect, '
    'NSView* _privateIndicator = nil, NSView* _privatePill = nil, NSView* _reload = nil) {\n' +
    '  const bool is_private = _privateIndicator != nil;\n' +
    '  bool _tabPanel = self != nil; CGFloat reduction = self.pinnedSource ? 4 : 0;\n' +
    frame[start:end] + '\n}\n')
avatar_source = (args.source / 'chrome/browser/ui/views/profiles/avatar_toolbar_button.cc').read_text()
start = avatar_source.index('void AvatarToolbarButton::AnimationProgressed(')
avatar_callbacks = avatar_source[start:avatar_source.index('\nstd::optional<SkColor>', start)]
# Stand-ins isolate the AppKit calls from Chromium's Views and Skia runtime.
# Actual image masking, input and layout are checked in the browser preview.
prefix = r'''
#import <AppKit/AppKit.h>
#include <algorithm>
#include <cassert>
#include <cmath>
#include <map>
#include <tuple>
#include <string_view>
#include <initializer_list>
#include <optional>
#include <string>
#import "native_toolbar_button_style_mac.h"
namespace toolbar_button = helium::toolbar_button;
// Exercise the renderer's cache keys and lookups without Chromium lifetime
// management or eviction. The fixture has no browser window or active drag.
namespace base {
template <class T> struct NoDestructor {
  T value;
  explicit NoDestructor(size_t capacity) : value(capacity) {}
  T* operator->() { return &value; }
};
template <class K, class V> struct LRUCache {
  std::map<K, V> items;
  explicit LRUCache(size_t) {}
  auto Get(const K& key) { return items.find(key); }
  auto end() { return items.end(); }
  void Put(K key, V value) { items.insert_or_assign(std::move(key), value); }
};
std::string SysNSStringToUTF8(NSString* text) { return text ? text.UTF8String : ""; }
}
namespace gfx { using NativeWindow = NSWindow*; }
struct BrowserView {
  static BrowserView* GetBrowserViewForNativeWindow(gfx::NativeWindow) { return nullptr; }
  BrowserView* browser_widget() { return this; }
  BrowserView* GetFrameView() { return this; }
  bool IsFloatingChromeDragging() { return false; }
};
namespace helium {
bool IsNativeToolbarWindowActive(NSWindow*) { return true; }
}
void DrawSidebarToolbarHighlight(NSWindow*, NSRect, BOOL) {}
@interface HeliumToolbarWindowActivation : NSObject
@end
@implementation HeliumToolbarWindowActivation
- (instancetype)initWithChangeHandler:(void (^)(void))handler { return [super init]; }
@end
@interface HeliumGlassContent : NSView
@end
@implementation HeliumGlassContent
@end
@interface HeliumFlatHeaderControls : NSView
@end
@implementation HeliumFlatHeaderControls
@end
@interface LayoutHost : NSView
@property BOOL resultsAbove;
@property BOOL pinnedSource;
@property NSRect tabLabelSource;
@property CGFloat tabContentShift;
@end
@implementation LayoutHost
@end
using SkColor = unsigned;
unsigned SkColorGetA(SkColor color) { return color >> 24; }
constexpr int kNativeDownloadProgressKey = 0;
namespace views { struct View { bool floating; double GetProperty(int) const { return 0; } }; }
bool IsFloatingToolbarControl(const views::View* view) { return view->floating; }
namespace gfx {
struct Bitmap {
 NSBitmapImageRep* pixels;
 int width() const { return static_cast<int>(pixels.pixelsWide); }
 int height() const { return static_cast<int>(pixels.pixelsHigh); }
 SkColor getColor(int x, int y) const {
  return static_cast<SkColor>(std::lround([pixels colorAtX:x y:y].alphaComponent * 255)) << 24;
 }
 Bitmap GetBitmap() const { return *this; }
};
struct ImageSkia {
 NSImage* image = nil;
 operator NSImage*() const { return image; }
 bool isNull() const { return image == nil; }
 Bitmap GetRepresentation(int scale) const {
  const NSInteger width = std::ceil(image.size.width * scale);
  const NSInteger height = std::ceil(image.size.height * scale);
  NSBitmapImageRep* pixels = [[NSBitmapImageRep alloc]
      initWithBitmapDataPlanes:nil pixelsWide:width pixelsHigh:height
      bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO
      colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
  [NSGraphicsContext saveGraphicsState];
  NSGraphicsContext.currentContext = [NSGraphicsContext graphicsContextWithBitmapImageRep:pixels];
  [image drawInRect:NSMakeRect(0, 0, width, height) fromRect:NSZeroRect
      operation:NSCompositingOperationCopy fraction:1];
  [NSGraphicsContext restoreGraphicsState];
  return {pixels};
 }
};
ImageSkia ImageSkiaFromNSImage(NSImage* image) { return {image}; }
struct ImageSkiaOperations {
 static ImageSkia CreateColorMask(ImageSkia image, SkColor) { return image; }
};
}
'''
press_fixture = r'''
@interface ToolbarClickTarget : NSObject
@property(nonatomic) NSInteger clicks;
- (void)clicked:(id)sender;
@end
@implementation ToolbarClickTarget
- (void)clicked:(id)sender { ++_clicks; }
@end
'''
avatar_fixture = r'''
namespace gfx {
struct Animation { double value = 0; double GetCurrentValue() const { return value; } };
enum { ELIDE_TAIL };
}
#define CHECK_EQ(a, b) assert((a) == (b))
struct ToolbarButton {
  gfx::Animation hover;
  int hover_progressed = 0, hover_ended = 0;
  const gfx::Animation& hover_animation() const { return hover; }
  void AnimationProgressed(const gfx::Animation*) { ++hover_progressed; }
  void AnimationEnded(const gfx::Animation*) { ++hover_ended; }
};
struct AvatarToolbarButton : ToolbarButton {
  gfx::Animation slide_animation_;
  int size_changes = 0, text_updates = 0, highlight_updates = 0, elide_updates = 0;
  AvatarToolbarButton* label() { return this; }
  void SetElideBehavior(int) { ++elide_updates; }
  void PreferredSizeChanged() { ++size_changes; }
  void SetHighlight(std::u16string, std::nullopt_t) { ++highlight_updates; }
  void UpdateText() { ++text_updates; }
  void AnimationProgressed(const gfx::Animation*);
  void AnimationEnded(const gfx::Animation*);
};
'''
tests = r'''
int main() {
 @autoreleasepool {
  AvatarToolbarButton avatar;
  avatar.AnimationProgressed(&avatar.hover);
  avatar.AnimationEnded(&avatar.hover);
  assert(avatar.hover_progressed == 1 && avatar.hover_ended == 1);
  assert(avatar.size_changes == 0 && avatar.text_updates == 0 && avatar.elide_updates == 0);
  avatar.AnimationProgressed(&avatar.slide_animation_);
  assert(avatar.size_changes == 1 && avatar.hover_progressed == 1);
  avatar.slide_animation_.value = 1;
  avatar.AnimationEnded(&avatar.slide_animation_);
  assert(avatar.elide_updates == 1 && avatar.text_updates == 0);
  avatar.slide_animation_.value = 0;
  avatar.AnimationEnded(&avatar.slide_animation_);
  assert(avatar.elide_updates == 2 && avatar.text_updates == 1 && avatar.highlight_updates == 1);
  assert(avatar.hover_ended == 1);
  puts("PASS: production Profile callbacks separate hover and identity-pill animations");
  setbuf(stdout, nullptr);
  [NSApplication sharedApplication];
  NSView* controls = [[NSView alloc] initWithFrame:NSMakeRect(0,0,480,36)];
  NSView* container = [[NSView alloc] initWithFrame:NSMakeRect(40,8,400,20)];
  NSTextField* address = [[NSTextField alloc] initWithFrame:container.bounds];
  [controls addSubview:container];
  [container addSubview:address];
  address.font = [NSFont systemFontOfSize:13];
  address.stringValue = @"example.com";
  ApplyAddressLayout(controls, container, address, true, false);
  assert(NSWidth(container.frame) == 400 && NSWidth(address.frame) == 400);
  ApplyAddressLayout(controls, container, address, false, false);
  assert(NSMinX(container.frame) == 40 && NSWidth(container.frame) == 432);
  assert(NSWidth(address.frame) == 400);
  address.stringValue = [@"long-address-segment/" stringByPaddingToLength:200
      withString:@"long-address-segment/" startingAtIndex:0];
  ApplyAddressLayout(controls, container, address, false, false);
  assert(NSWidth(address.frame) == 432);
  address.stringValue = @"example.com";
  ApplyAddressLayout(controls, container, address, false, true);
  assert(NSMinX(container.frame) == 38 && NSMinX(address.frame) == 2 &&
         NSWidth(address.frame) == 430);
  NSView* eye = [[NSView alloc] init];
  NSView* pill = [[NSView alloc] initWithFrame:NSMakeRect(390,6,84,24)];
  NSView* reload = [[NSView alloc] initWithFrame:NSMakeRect(0,2,32,32)];
  for (bool visible : {true, false}) {
    ApplyAddressLayout(controls, container, address, visible, false, 0, nil,
                       NSZeroRect, eye, pill, reload);
    assert(NSMaxX(container.frame) + 8 <= NSMinX(eye.frame));
    assert(NSMidX(reload.frame) - NSMidX(eye.frame) == (visible ? 28 : 0));
  }
  ApplyAddressLayout(controls, container, address, false, true, 0, nil,
                     NSZeroRect, eye, pill, reload);
  assert(NSMaxX(container.frame) + 8 == NSMinX(pill.frame));
  puts("PASS: private eye precedes Reload and editing leaves room for the pill");
  controls.frame = NSMakeRect(0,0,504,36);
  ApplyAddressLayout(controls, container, address, false, true, 12);
  const NSRect expanded = [controls convertRect:address.frame fromView:container];
  assert(NSMinX(expanded) == 52 && NSMaxX(expanded) == 494);
  if (HAS_PIN_LAYOUT) {
    LayoutHost* pin = [[LayoutHost alloc] init];
    pin.pinnedSource = YES;
    const NSRect icon = NSMakeRect(8, 2, 32, 32);
    ApplyAddressLayout(controls, container, address, false, true, 8, pin, icon);
    const NSRect url = [controls convertRect:address.frame fromView:container];
    assert(NSMinX(url) == NSMidX(icon) + 15 && NSMinX(address.frame) == 2);
  }
  puts("PASS: aligned editing column, fixed scroll inset, idle centering and expanded trailing inset");
  HeliumHeaderSymbolButton* button = [HeliumHeaderSymbolButton
      buttonWithImage:[NSImage imageWithSystemSymbolName:@"arrow.clockwise"
          accessibilityDescription:nil] target:nil action:nil];
  button.frame = NSMakeRect(0, 0, 32, 32);
  button.bordered = NO;
  __block int contextMenus = 0;
  button.onContextMenu = ^(NSView* sender) { ++contextMenus; };
  NSEvent* rightClick = [NSEvent mouseEventWithType:NSEventTypeRightMouseDown
      location:NSZeroPoint modifierFlags:0 timestamp:0 windowNumber:0
      context:nil eventNumber:1 clickCount:1 pressure:1];
  [button rightMouseDown:rightClick];
  assert(contextMenus == 1);
  button.enabled = NO;
  [button rightMouseDown:rightClick];
  assert(contextMenus == 1);
  button.enabled = YES;
  NSEvent* controlClick = [NSEvent mouseEventWithType:NSEventTypeLeftMouseDown
      location:NSZeroPoint modifierFlags:NSEventModifierFlagControl
      timestamp:0 windowNumber:0 context:nil eventNumber:1 clickCount:1 pressure:1];
  [button mouseDown:controlClick];
  assert(contextMenus == 2);
  puts("PASS: native right-click and Control-click routing honors enabled state");
  // Exercise AppKit's actual recognizer and NSButton event delivery.
  // Requires access to the logged-in macOS window server.
  NSWindow* window = [[NSWindow alloc] initWithContentRect:NSMakeRect(80,80,80,80)
      styleMask:NSWindowStyleMaskBorderless backing:NSBackingStoreBuffered defer:NO];
  window.releasedWhenClosed = NO;
  [window.contentView addSubview:button];
  [window orderFront:nil];
  ToolbarClickTarget* clicks = [[ToolbarClickTarget alloc] init];
  button.target = clicks;
  button.action = @selector(clicked:);
  auto send = [&](NSEventType type, NSPoint point, NSEventModifierFlags flags) {
    [NSApp postEvent:[NSEvent mouseEventWithType:type location:point
        modifierFlags:flags timestamp:NSProcessInfo.processInfo.systemUptime
        windowNumber:window.windowNumber context:nil eventNumber:1
        clickCount:1 pressure:type == NSEventTypeLeftMouseUp ? 0 : 1] atStart:NO];
  };
  auto press = [&](double duration, bool dragOut, bool disable, bool detach) {
    [NSRunLoop.mainRunLoop addTimer:[NSTimer timerWithTimeInterval:duration repeats:NO block:^(NSTimer*) {
      send(NSEventTypeLeftMouseUp, dragOut ? NSMakePoint(60,60) : NSMakePoint(16,16), 0);
    }] forMode:NSRunLoopCommonModes];
    if (dragOut || disable || detach) {
      [NSRunLoop.mainRunLoop addTimer:[NSTimer timerWithTimeInterval:.05 repeats:NO block:^(NSTimer*) {
        if (dragOut) send(NSEventTypeLeftMouseDragged, NSMakePoint(60,60), 0);
        if (disable) button.enabled = NO;
        if (detach) [button removeFromSuperview];
      }] forMode:NSRunLoopCommonModes];
    }
    send(NSEventTypeLeftMouseDown, NSMakePoint(16,16), 0);
    NSDate* end = [NSDate dateWithTimeIntervalSinceNow:duration+.15];
    while (end.timeIntervalSinceNow > 0) {
      NSEvent* event = [NSApp nextEventMatchingMask:NSEventMaskAny untilDate:end
          inMode:NSDefaultRunLoopMode dequeue:YES];
      if (event) [NSApp sendEvent:event];
    }
    printf("press %.2f drag=%d disable=%d detach=%d clicks=%ld\n",
        duration, dragOut, disable, detach, (long)clicks.clicks);
  };
  press(.05, false, false, false);
  assert(clicks.clicks == 1 && contextMenus == 2);
  press(.7, false, false, false);
  assert(clicks.clicks == 1 && contextMenus == 3);
  press(.7, true, false, false);
  assert(clicks.clicks == 1 && contextMenus == 3);
  press(.7, false, true, false);
  assert(clicks.clicks == 1 && contextMenus == 3);
  button.enabled = YES;
  press(.7, false, false, true);
  assert(clicks.clicks == 1 && contextMenus == 3);
  [window.contentView addSubview:button];
  press(.05, false, false, false);
  assert(clicks.clicks == 2 && contextMenus == 3);
  button.canShowContextMenu = ^BOOL(NSView*) { return NO; };
  press(.7, false, false, false);
  assert(clicks.clicks == 3 && contextMenus == 3);
  button.canShowContextMenu = nil;
  [button removeFromSuperview];
  [window close];
  HeliumFlatHeaderControls* sidebar = [[HeliumFlatHeaderControls alloc] init];
  [sidebar addSubview:button];
  button.enabled = NO;
  [button rightMouseDown:rightClick];
  assert(contextMenus == 4 && !button.enabled);
  [button mouseDown:controlClick];
  assert(contextMenus == 5 && !button.enabled && clicks.clicks == 3);
  [button removeFromSuperview];
  button.enabled = YES;
  puts("PASS: disabled sidebar arrows accept secondary clicks without navigation");
  button.onContextMenu = nil;
  puts("PASS: short click, held menu without click, drag-out, disable, detach, reuse, and unavailable-menu click fallback");
  const NSRect left = ToolbarHighlightRect(NSMakeRect(0, 0, 36, 36), false);
  const NSRect right = ToolbarHighlightRect(NSMakeRect(36, 0, 36, 36), false);
  assert(NSEqualRects(left, NSMakeRect(3, 3, 30, 30)));
  assert(NSEqualRects(right, NSMakeRect(39, 3, 30, 30)));
  assert(NSEqualRects(ToolbarHighlightRect(NSMakeRect(0, 0, 32, 32), false),
                      NSMakeRect(1, 1, 30, 30)));
  puts("PASS: grouped highlights stay centered in each toolbar slot");
  NSImage* surface = [[NSImage alloc] initWithSize:button.frame.size];
  auto draw = [&] {
    [surface lockFocus];
    [button drawRect:button.bounds];
    [surface unlockFocus];
    return [button.contentTintColor colorUsingColorSpace:NSColorSpace.sRGBColorSpace];
  };
  auto wait = [](double seconds) {
    [NSRunLoop.mainRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:seconds]];
  };
  draw();
  [button setHovered:YES];
  wait(.04);
  double middle = [[button valueForKey:@"hoverAmount"] doubleValue];
  assert(middle > 0 && middle < 1);
  // Reversing while in flight must begin at the current amount.
  [button setHovered:NO];
  double reversed = [[button valueForKey:@"hoverAmount"] doubleValue];
  assert(reversed >= middle && reversed < 1);
  wait(.13);
  assert([[button valueForKey:@"hoverAmount"] doubleValue] == 0);
  [button setHovered:YES];
  wait(.13);
  assert([[button valueForKey:@"hoverAmount"] doubleValue] == 1);
  auto sameColor = [](NSColor* a, NSColor* b) {
    b = [b colorUsingColorSpace:NSColorSpace.sRGBColorSpace];
    printf("actual %.4f %.4f %.4f %.4f expected %.4f %.4f %.4f %.4f\n",
        a.redComponent,a.greenComponent,a.blueComponent,a.alphaComponent,
        b.redComponent,b.greenComponent,b.blueComponent,b.alphaComponent);
    return std::abs(a.redComponent-b.redComponent) < .002 &&
        std::abs(a.greenComponent-b.greenComponent) < .002 &&
        std::abs(a.blueComponent-b.blueComponent) < .002 &&
        std::abs(a.alphaComponent-b.alphaComponent) < .002;
  };
  for (NSAppearanceName name in @[NSAppearanceNameAqua,NSAppearanceNameDarkAqua]) {
    button.appearance = [NSAppearance appearanceNamed:name];
    [button.appearance performAsCurrentDrawingAppearance:^{
      assert(sameColor(draw(), SelectColor(NativeGlassColorRole::kToolbarHover)));
      button.cell.highlighted = YES;
      assert(sameColor(draw(), SelectColor(NativeGlassColorRole::kToolbarPressed)));
      button.enabled = NO;
      assert(sameColor(draw(), SelectColor(NativeGlassColorRole::kDisabledLabel)));
      button.enabled = YES;
      button.cell.highlighted = NO;
    }];
  }
  [sidebar addSubview:button];
  for (NSAppearanceName name in @[NSAppearanceNameAqua,NSAppearanceNameDarkAqua]) {
    button.appearance = [NSAppearance appearanceNamed:name];
    [button.appearance performAsCurrentDrawingAppearance:^{
      [button setHovered:YES];
      wait(.13);
      assert(sameColor(draw(), SelectColor(NativeGlassColorRole::kToolbarHover,true)));
      assert(sameColor([toolbar_button::SidebarIconTint(YES,0)
          colorUsingColorSpace:NSColorSpace.sRGBColorSpace],
          SelectColor(NativeGlassColorRole::kToolbarPressed,true)));
    }];
  }
  [button removeFromSuperview];
  puts("PASS: sidebar header and footer share hover and pressed symbol colors");
  puts("PASS: native header hover fades, reversal, and semantic pressed/disabled colors");
  assert([NSImage imageWithSystemSymbolName:@"slider.horizontal.below.rectangle"
      accessibilityDescription:nil]);
  assert([NSImage imageWithSystemSymbolName:@"play.circle"
      accessibilityDescription:nil]);
  for (auto [action, name] : {
       std::pair{kActionSidePanelShowBookmarks, command_symbols::kBookmarks},
       std::pair{kActionDevTools, command_symbols::kDeveloperTools},
       std::pair{kActionTaskManager, command_symbols::kTaskManager},
       std::pair{kActionSidePanelShowCustomizeChrome, command_symbols::kCustomizeAppearance},
       std::pair{kActionSidePanelShowCustomizeChromeToolbar, command_symbols::kCustomizeToolbar}}) {
    assert(std::string_view(NativeToolbarSymbolNameForAction(action)) == name);
    assert(NativeToolbarSymbolForName(name, 20, 0));
  }
  assert(!NativeToolbarSymbolNameForAction(-1));
  assert(NativeToolbarSymbolForName(command_symbols::kPinToolbar, 20, 0));
  assert(NativeToolbarSymbolForName(command_symbols::kSidebarLeft, 20, 0));
  assert(NativeToolbarSymbolForName(command_symbols::kSidebarRight, 20, 0));
  views::View view{true};
  for (auto name : {"kMoreVertIcon", "kChromeExtensionIcon", "kDownloadIcon",
                    "kPrintIcon", "kHistoryIcon", "kTranslateIcon", "kShareIcon",
                    "kSplitSceneIcon", "kSplitSceneOldIcon", "kHotelClassIcon",
                    "kDeleteIcon", "kCastIcon", "kQrCodeIcon", "kCodeIcon",
                    "kTableChartIcon", "kLinkIcon", "kEditIcon", "kAccountBoxIcon",
                    "kQueueMusicIcon", "kAccountCircleIcon", "kManageSearchIcon",
                    "kMediaToolbarButtonChromeRefreshOldIcon",
                    "kMediaToolbarButtonTouchOldIcon",
                    "kTabSearchTabStripOldIcon", "kIncognitoIcon",
                    "kIncognitoRefreshMenuOldIcon", "kHomeIcon", "kAddIcon", "kGlobeIcon",
                    "kArrowBackIcon", "kArrowForwardIcon", "kRefreshIcon",
                    "kSidebarLeftIcon", "kSidebarRightIcon"}) {
   NSImage* image=NativeToolbarSymbol(&view,name,20,0,nullptr);
   assert(image && NSEqualSizes(image.size,NSMakeSize(20,20)));
   for (int scale : {1, 2}) {
    const int pixels = 20 * scale;
    NSBitmapImageRep* bitmap = [[NSBitmapImageRep alloc]
        initWithBitmapDataPlanes:nil pixelsWide:pixels pixelsHigh:pixels
        bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO
        colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
    [NSGraphicsContext saveGraphicsState];
    NSGraphicsContext.currentContext =
        [NSGraphicsContext graphicsContextWithBitmapImageRep:bitmap];
    NSAffineTransform* transform = [NSAffineTransform transform];
    [transform scaleBy:scale];
    NSImageRep* rep = [image bestRepresentationForRect:NSMakeRect(0,0,20,20)
        context:nil hints:@{NSImageHintCTM:transform}];
    [rep drawInRect:NSMakeRect(0,0,pixels,pixels) fromRect:NSZeroRect
        operation:NSCompositingOperationCopy fraction:1 respectFlipped:NO
        hints:nil];
    [NSGraphicsContext restoreGraphicsState];
    int count=0, left=pixels, right=0, bottom=pixels, top=0;
    for (int y=0;y<pixels;++y) for (int x=0;x<pixels;++x) {
     if ([bitmap colorAtX:x y:y].alphaComponent > .1) {
      ++count; left=std::min(left,x); right=std::max(right,x);
      bottom=std::min(bottom,y); top=std::max(top,y);
     }
    }
    printf("%s @%dx pixels=%d bounds=%d,%d-%d,%d\n",name,scale,count,left,bottom,right,top);
    assert(count > 4 * scale * scale);
   }
  }
  assert(!NativeToolbarSymbol(&view,nullptr,20,0,nullptr));
  assert(!NativeToolbarSymbolForIcon(nullptr,20,0));
  assert(!NativeToolbarSymbol(&view,"unrecognized-extension-artwork",20,0,nullptr));
  assert(!NativeToolbarSymbol(&view,"kChromeExtensionOffIcon",20,0,nullptr));
  view.floating=false;
  assert(!NativeToolbarSymbol(&view,"kMoreVertIcon",20,0,nullptr));
  for (NSAppearanceName name in @[NSAppearanceNameAqua,NSAppearanceNameDarkAqua]) {
   [[NSAppearance appearanceNamed:name] performAsCurrentDrawingAppearance:^{
    NSColor* normal=[SelectColor(NativeGlassColorRole::kToolbarLabel)
        colorUsingColorSpace:NSColorSpace.sRGBColorSpace];
    NSColor* hover=[SelectColor(NativeGlassColorRole::kToolbarHover)
        colorUsingColorSpace:NSColorSpace.sRGBColorSpace];
    NSColor* pressed=[SelectColor(NativeGlassColorRole::kToolbarPressed)
        colorUsingColorSpace:NSColorSpace.sRGBColorSpace];
    NSColor* disabled=[SelectColor(NativeGlassColorRole::kDisabledLabel)
        colorUsingColorSpace:NSColorSpace.sRGBColorSpace];
    assert(normal.alphaComponent > 0 && normal.alphaComponent < 1);
    assert(![normal isEqual:hover] && ![normal isEqual:pressed]);
    assert(disabled.alphaComponent < normal.alphaComponent);
    assert([name isEqual:NSAppearanceNameAqua]
        ? normal.redComponent < .1 : normal.redComponent > .9);
   }];
  }
  puts("PASS: SF Symbol availability/size, original-artwork fallback, floating scope, light/dark native state colors");
 }
}
'''
if args.symbols_only:
    tests = ('int main() { @autoreleasepool {\n' +
             tests[tests.index('  assert([NSImage imageWithSystemSymbolName:'):])
if args.centered_extensions:
    tests = tests.replace('  views::View view{true};', r'''
  views::View view{true};
  for (int scale : {1, 2}) {
    const auto pixels = NativeToolbarSymbol(&view, "kChromeExtensionIcon",
                                            20, 0, nullptr)
                            .GetRepresentation(scale);
    double weight = 0, x_sum = 0;
    for (int y = 0; y < pixels.height(); ++y) {
      for (int x = 0; x < pixels.width(); ++x) {
        const auto alpha = SkColorGetA(pixels.getColor(x, y));
        weight += alpha;
        x_sum += alpha * (x + 0.5);
      }
    }
    assert(weight > 0);
    const double center = x_sum / weight / scale;
    printf("Extensions @%dx ink center %.2f, target 10\n", scale, center);
    // The one-point correction leaves some asymmetry in the puzzle piece.
    // Keep the visible ink within a point and the protruding tab unclipped.
    assert(std::abs(center - 10) < 1);
    for (int y = 0; y < pixels.height(); ++y) {
      assert(SkColorGetA(pixels.getColor(pixels.width() - 1, y)) < 32);
    }
  }
''')
if args.matching_media_ring:
    tests = tests.replace('  views::View view{true};', r'''
  views::View view{true};
  for (int scale : {1, 2}) {
   const auto download =
       NativeToolbarSymbol(&view, "kDownloadIcon", 20, 0, nullptr)
           .GetRepresentation(scale);
   for (const char* name : {"kQueueMusicIcon",
                            "kMediaToolbarButtonChromeRefreshOldIcon",
                            "kMediaToolbarButtonTouchOldIcon"}) {
    const auto media =
        NativeToolbarSymbol(&view, name, 20, 0, nullptr)
            .GetRepresentation(scale);
    int ring_pixels = 0;
    int different_glyph_pixels = 0;
    for (int y = 0; y < media.height(); ++y) {
     for (int x = 0; x < media.width(); ++x) {
      const auto media_alpha = SkColorGetA(media.getColor(x, y));
      const auto download_alpha = SkColorGetA(download.getColor(x, y));
      const double radius =
          std::hypot((x + 0.5) / scale - 10, (y + 0.5) / scale - 10);
      if (radius >= 6) {
       assert(media_alpha == download_alpha);
       ring_pixels += media_alpha > 32;
      } else {
       different_glyph_pixels += media_alpha != download_alpha;
      }
     }
    }
    assert(ring_pixels > 20 * scale * scale && different_glyph_pixels > 0);
   }
  }
  puts("PASS: Media Controls and Downloads have identical ring pixels at 1x and 2x");
''')
if args.centered_media_transport:
    tests = tests.replace('  views::View view{true};', r'''
  views::View view{true};
  for (auto [name, extent] : {std::pair{"backward.fill", 14},
                              std::pair{"forward.fill", 14},
                              std::pair{"gobackward.10", 14},
                              std::pair{"goforward.10", 14}}) {
   const int canvas_size = ((extent + 1) / 2) * 2 + 4;
   auto artwork = NativeToolbarSymbolForName(name, canvas_size, 0,
                                              canvas_size - 2, extent);
   assert(!artwork.isNull());
   for (int scale : {1, 2}) {
    const auto pixels = artwork.GetRepresentation(scale);
    double weight = 0, x_sum = 0, y_sum = 0, ring_x_sum = 0;
    int widest_span = 0, ring_rows = 0, bottom = 0;
    const bool seek = std::string_view(name).ends_with(".10");
    for (int y = 0; y < pixels.height(); ++y) {
     int left = pixels.width(), right = 0;
     for (int x = 0; x < pixels.width(); ++x) {
      const auto alpha = SkColorGetA(pixels.getColor(x, y));
      if (alpha < 32) continue;
      assert(x > 0 && x < pixels.width() - 1 && y > 0 && y < pixels.height() - 1);
      weight += alpha;
      x_sum += alpha * (x + 0.5);
      y_sum += alpha * (y + 0.5);
      left = std::min(left, x);
      right = x + 1;
     }
     if (right <= left) continue;
     bottom = y + 1;
     const int span = right - left;
     if (span > widest_span) {
      widest_span = span;
      ring_x_sum = 0;
      ring_rows = 0;
     }
     if (span == widest_span) {
      ring_x_sum += (left + right) / 2.0;
      ++ring_rows;
     }
    }
    assert(weight > 0);
    const double x = (seek ? ring_x_sum / ring_rows : x_sum / weight) / scale;
    const double y = (seek ? bottom - widest_span / 2.0 : y_sum / weight) / scale;
    printf("%s @%dx %s center %.2f,%.2f; target %.2f\n",
           name, scale, seek ? "ring" : "ink", x, y, canvas_size / 2.0);
    assert(std::abs(x - canvas_size / 2.0) < 0.5);
    assert(std::abs(y - canvas_size / 2.0) < 0.5);
   }
  }
''')
tests = tests.replace('HAS_PIN_LAYOUT', 'true' if 'self.pinnedSource' in address_layout else 'false')
with tempfile.TemporaryDirectory(prefix='lune-toolbar-') as directory:
    path = Path(directory) / 'test.mm'
    press_source = ('' if args.symbols_only else header_button + address_layout +
                    press_fixture + avatar_fixture + avatar_callbacks)
    path.write_text(prefix + symbol_constants + action_symbols + enum + selector + symbol +
                    press_source + tests)
    binary = path.with_suffix('')
    subprocess.run(['xcrun', 'clang++', *(['-arch', args.arch] if args.arch else []),
                    '-std=c++20', '-fobjc-arc', '-I', str(root), '-framework', 'AppKit', str(path),
                    '-o', str(binary)], check=True)
    subprocess.run([str(binary)], check=True, timeout=30)
