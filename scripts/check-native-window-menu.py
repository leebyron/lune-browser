#!/usr/bin/env python3
"""Run native menu lifetime regression checks against a prepared Chromium tree.

Compiles the production controls implementation with minimal BrowserWindow and
ObjCCast stubs. The remote helper is an isolated fixture: no menu service is run.
Requires macOS and the configured Xcode toolchain.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path, help="Prepared Chromium source tree")
parser.add_argument("--arch", choices=("arm64", "x86_64"))
args = parser.parse_args()
src = args.source.resolve()
controls = src / "chrome/browser/ui/views/helium/fullscreen_window_controls_mac"
header = controls.with_suffix(".h").read_text()
source = controls.with_suffix(".mm").read_text()
# Keep system imports; substitute only the Chromium dependencies above.
source = "\n".join(
    line for line in source.splitlines()
    if not line.startswith(('#import "', '#include "'))
)
prefix='''#import <AppKit/AppKit.h>
#import <objc/runtime.h>
#include <cassert>
@interface BrowserNativeWidgetWindow : NSWindow
@property(nonatomic) BOOL testKey;
- (void)setAppKitFullscreenOverlaySuppressed:(BOOL)suppressed;
@end
@implementation BrowserNativeWidgetWindow
- (BOOL)isKeyWindow { return self.testKey; }
- (void)setAppKitFullscreenOverlaySuppressed:(BOOL)suppressed {}
@end
namespace base::apple { template<typename T> T* ObjCCast(id object) { return [object isKindOfClass:[T class]] ? (T*)object : nil; } }
'''
# Substitute only the remote class lookup. Keep the production state reader,
# owning button, view traversal and notification handling intact.
lookup = 'NSClassFromString(@"NSThemeWidgetZoomMenuRemoteView")'
assert source.count(lookup) == 1
source = source.replace(lookup, f"(fixtureClass ?: {lookup})")
prefix += '''
static Class fixtureClass;
@interface FakeRemote : NSView { @public NSInteger _remoteState; } @end
@implementation FakeRemote @end
@interface LegacyRemote : NSView { @public BOOL _runningMenu; NSInteger _remoteState; } @end
@implementation LegacyRemote @end
@interface BoolRemote : NSView { @public bool _runningMenu; } @end
@implementation BoolRemote @end
@interface InvalidLegacy : NSView { @public int _runningMenu; NSInteger _remoteState; } @end
@implementation InvalidLegacy @end
@interface ChangedRemote : NSView { @public int _remoteState; } @end
@implementation ChangedRemote @end
'''
tests='''
static void post(NSString* name,id object) { [NSNotificationCenter.defaultCenter postNotificationName:name object:object]; }
static NSButton* zoom(HeliumFullscreenWindowControls* controls) { for(NSButton* button in controls.subviews) if(button.action==@selector(toggleFullScreen:))return button;return nil; }
int main(){@autoreleasepool {
 [NSApplication sharedApplication];
 BrowserNativeWidgetWindow* window=[[BrowserNativeWidgetWindow alloc] initWithContentRect:NSMakeRect(0,0,700,450) styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskResizable backing:NSBackingStoreBuffered defer:NO];
 HeliumFullscreenWindowControls* a=[[HeliumFullscreenWindowControls alloc] initWithWindow:window size:NSMakeSize(80,36)];
 HeliumFullscreenWindowControls* b=[[HeliumFullscreenWindowControls alloc] initWithWindow:window size:NSMakeSize(80,36)];
 [window.contentView addSubview:a];[window.contentView addSubview:b];
 assert(!a.windowManagementMenuOpen && !b.windowManagementMenuOpen);
 NSMenu* menu=[[NSMenu alloc] initWithTitle:@"Test"];
 menu.delegate=(id<NSMenuDelegate>)zoom(a).cell;
 NSMenu* other=[[NSMenu alloc] initWithTitle:@"Other"];
 other.delegate=(id<NSMenuDelegate>)zoom(b).cell;
 post(NSMenuDidBeginTrackingNotification,menu);
 assert(a.windowManagementMenuOpen && !b.windowManagementMenuOpen);
 post(NSMenuDidBeginTrackingNotification,other);
 assert(a.windowManagementMenuOpen && b.windowManagementMenuOpen);
 post(NSMenuDidEndTrackingNotification,other);
 assert(a.windowManagementMenuOpen && !b.windowManagementMenuOpen);
 post(NSMenuDidEndTrackingNotification,menu);
 assert(!a.windowManagementMenuOpen);
 // An unrelated child or menu cannot retain controls.
 NSView* child=[[NSView alloc] initWithFrame:NSZeroRect];[zoom(a) addSubview:child];
 assert(!a.windowManagementMenuOpen);[child removeFromSuperview];
 NSMenu* unrelated=[[NSMenu alloc] initWithTitle:@"Unrelated"];
 post(NSMenuDidBeginTrackingNotification,unrelated);assert(!a.windowManagementMenuOpen);
 // The host's real helper must be idle when first attached. Never write
 // AppKit storage. Exercise both layouts with test-owned views below.
 Class remoteClass=NSClassFromString(@"NSThemeWidgetZoomMenuRemoteView");
 if(remoteClass) {
   NSView* actual=[[remoteClass alloc] initWithFrame:NSZeroRect];
   [zoom(a) addSubview:actual];assert(!a.windowManagementMenuOpen);
   [actual removeFromSuperview];
 }
 window.testKey=YES;
 FakeRemote* remote=[FakeRemote new];
 fixtureClass=FakeRemote.class;
 [zoom(a) addSubview:remote];
 assert(!a.windowManagementMenuOpen);
 if (@available(macOS 27.0, *)) {
   for(NSInteger value : {1,2,0,1,0,1,2,0,3,-1,42}) {
     remote->_remoteState=value;
     assert(a.windowManagementMenuOpen==(value==1 || value==2));
     assert(!b.windowManagementMenuOpen);
   }
   remote->_remoteState=2;
   window.testKey=NO;assert(!a.windowManagementMenuOpen);
   window.testKey=YES;assert(a.windowManagementMenuOpen);
   [a removeFromSuperview];assert(!a.windowManagementMenuOpen);
   [window.contentView addSubview:a];
 } else {
   remote->_remoteState=2;
   assert(!a.windowManagementMenuOpen);
 }
 [remote removeFromSuperview];assert(!a.windowManagementMenuOpen);
 LegacyRemote* legacy=[LegacyRemote new];
 fixtureClass=LegacyRemote.class;
 [zoom(a) addSubview:legacy];
 legacy->_remoteState=2;
 window.testKey=NO;
 for(bool active : {false,true,false,true,false}) {
   legacy->_runningMenu=active;
   assert(a.windowManagementMenuOpen==active && !b.windowManagementMenuOpen);
 }
 [legacy removeFromSuperview];
 BoolRemote* boolean=[BoolRemote new];
 fixtureClass=BoolRemote.class;
 [zoom(a) addSubview:boolean];
 boolean->_runningMenu=true;assert(a.windowManagementMenuOpen);
 boolean->_runningMenu=false;assert(!a.windowManagementMenuOpen);
 [boolean removeFromSuperview];
 window.testKey=YES;
 InvalidLegacy* invalid=[InvalidLegacy new];
 fixtureClass=InvalidLegacy.class;
 invalid->_runningMenu=1;
 invalid->_remoteState=2;
 [zoom(a) addSubview:invalid];assert(!a.windowManagementMenuOpen);
 [invalid removeFromSuperview];
 ChangedRemote* changed=[ChangedRemote new];
 fixtureClass=ChangedRemote.class;
 changed->_remoteState=2;
 [zoom(a) addSubview:changed];assert(!a.windowManagementMenuOpen);
 [changed removeFromSuperview];
 fixtureClass=NSView.class;
 [zoom(a) addSubview:child];assert(!a.windowManagementMenuOpen);
 [child removeFromSuperview];
 fixtureClass=Nil;
 // Detachment releases notification retention.
 post(NSMenuDidBeginTrackingNotification,menu);assert(a.windowManagementMenuOpen);
 [a removeFromSuperview];assert(!a.windowManagementMenuOpen);
 a=nil;post(NSMenuDidEndTrackingNotification,menu);
 puts("PASS: owning-control identity, independent menus, unrelated end/children, cached remote helper, legacy and modern reopen cycles, unknown type and state, remote-view detach, detach and observer teardown");
}}
'''
with tempfile.TemporaryDirectory(prefix="lune-native-menu-") as temp:
    source_file = Path(temp) / "controls-test.mm"
    source_file.write_text(prefix + header + source + tests)
    binary = source_file.with_suffix("")
    subprocess.run([
        "xcrun", "clang++", *(["-arch", args.arch] if args.arch else []),
        "-mmacosx-version-min=13.0", "-Werror=unguarded-availability",
        "-std=c++20", "-fobjc-arc", "-framework", "AppKit",
        str(source_file), "-o", str(binary),
    ], check=True)
    subprocess.run([str(binary)], check=True)
