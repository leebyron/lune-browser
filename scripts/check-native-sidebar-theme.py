from pathlib import Path
import argparse, subprocess, tempfile
parser = argparse.ArgumentParser(description='Check production pinned and detached sidebar color policy with native AppKit appearances.')
parser.add_argument('source', type=Path)
parser.add_argument('--arch', required=True, choices=('arm64', 'x86_64'))
args = parser.parse_args()
tmp = tempfile.TemporaryDirectory(prefix='lune-sidebar-colors-')
o=Path(tmp.name);s=args.source
t=(s/'chrome/browser/ui/views/helium/native_frame_materials_mac.mm').read_text()
start=t.index('SkColor PinnedSidebarStateOverlay(')
resolve=t.index('std::optional<SkColor> NativeGlassColor(')
fn=t[start:t.index('}  // namespace',start)]+t[resolve:t.index('\n}',resolve)+2]
h=(s/'chrome/browser/ui/views/helium/native_frame_materials.h').read_text();enum=h[h.index('enum class NativeGlassColorRole'):h.index('std::optional<SkColor> NativeGlassColor')]
prefix=(s/'chrome/browser/ui/views/helium/native_toolbar_button_style_mac.h').read_text()+r'''
#import <AppKit/AppKit.h>
#import <objc/runtime.h>
#include <algorithm>
#include <optional>
#include <string>
#include <cassert>
#include <cmath>
using SkColor = uint32_t;
int SkColorGetR(SkColor c){return (c>>16)&255;}
int SkColorGetG(SkColor c){return (c>>8)&255;}
int SkColorGetB(SkColor c){return c&255;}
constexpr SkColor SK_ColorBLACK=0xff000000;
SkColor SkColorSetARGB(unsigned a,unsigned r,unsigned g,unsigned b){return (a<<24)|(r<<16)|(g<<8)|b;}
constexpr int kColorTabBackgroundActiveFrameActive=1,kColorTabBackgroundActiveFrameInactive=2,
 kColorTabForegroundActiveFrameActive=3,kColorTabForegroundActiveFrameInactive=4,
 kColorTabBackgroundInactiveHoverFrameActive=5,kColorTabBackgroundInactiveHoverFrameInactive=6,
 kColorToolbarText=7;
namespace ui {
struct ColorProviderKey {
 enum class ColorMode { kLight,kDark }; ColorMode color_mode=ColorMode::kLight;
 enum class ContrastMode { kNormal,kHigh }; ContrastMode contrast_mode=ContrastMode::kNormal;
 enum class ForcedColors { kNone,kActive }; ForcedColors forced_colors=ForcedColors::kNone;
 enum class FrameStyle { kDefault,kSystem }; FrameStyle frame_style=FrameStyle::kDefault;
 bool custom_theme=false,app_controller=false;
 int theme=0;
};
struct Provider { ColorProviderKey key; SkColor GetColor(int role)const {
 return 0xff000000 | key.theme<<16 | (key.color_mode==ColorProviderKey::ColorMode::kDark ? 0x100:0) | role;
}};
struct ColorProviderManager { Provider provider; static auto& Get(){static ColorProviderManager m;return m;}
 Provider* GetColorProviderFor(ColorProviderKey key){provider.key=key;return &provider;}
};
struct NativeTheme {
 enum class PreferredColorScheme { kLight,kDark };
 static NativeTheme* GetInstanceForNativeUi(){static NativeTheme n;return &n;}
 PreferredColorScheme preferred_color_scheme(){return PreferredColorScheme::kLight;}
};
}
struct ThemeService {
 enum class BrowserColorScheme { kLight,kDark,kSystem }; bool device=false;
 BrowserColorScheme GetBrowserColorScheme(){return BrowserColorScheme::kLight;}
 bool UsingDeviceTheme(){return device;}
};
struct ThemeServiceFactory { static ThemeService* GetForProfile(ThemeService* p){return p;} };
struct BrowserView;
namespace views {
struct Native { NSView* view; NSView* GetNativeNSView(){return view;} };
struct Widget {
 NSView* native=[[NSView alloc]init];std::string name="Floating sidebar controls";
 BrowserView* owner=nullptr;ui::ColorProviderKey key;bool active=true;
 Native GetNativeView(){return {native};} BrowserView* GetNativeWindow(){return owner;}
 const std::string& GetName(){return name;}
 ui::ColorProviderKey GetColorProviderKey(){return key;}
 bool ShouldPaintAsActive(){return active;}
};
struct View { Widget* widget;bool Contains(const View* other)const{return this==other;}Widget* GetWidget()const{return widget;} };
}
struct BrowserView {
 views::Widget widget;ThemeService theme;bool attached=true;
 views::View* sidebar=nullptr;bool materials=true;
 views::View* GetSidebarView(){return sidebar;}
 static BrowserView* GetBrowserViewForNativeWindow(BrowserView* p){return p;}
 views::Widget* browser_widget(){return &widget;} views::Widget* GetWidget(){return &widget;}
 ThemeService* GetProfile(){return &theme;}
 struct Palette {
  SkColor selection=0xffd6e1d2, hover=0x73d6e1d2;
  SkColor GetColor(int role)const{
   switch(role){
    case kColorTabBackgroundActiveFrameActive:return selection;
    case kColorTabBackgroundInactiveHoverFrameActive:return hover;
    case kColorTabBackgroundActiveFrameInactive:return 0xffb4b4b4;
    case kColorTabBackgroundInactiveHoverFrameInactive:return 0x73b4b4b4;
    default:assert(false);return 0;
   }
  }
 } palette;
 Palette* GetColorProvider(){return attached?&palette:nullptr;}
};
SkColor NativePinnedSidebarBackgroundColor(const BrowserView& b){
 return b.widget.key.color_mode==ui::ColorProviderKey::ColorMode::kDark?0xff203543:0xffe6ebe3;
}
char kGlassControlAppearanceKey;
bool IsNativeGlassControl(const views::View* v){return v && v->GetWidget() && !v->GetWidget()->name.empty();}
bool ShouldUseNativeFrameMaterials(BrowserView* b){return b->materials;}
namespace views { int FooterPopupDirection(const Widget*) {return 1;} }
namespace toolbar_button = helium::toolbar_button;
'''
feedback=(s/'chrome/browser/ui/views/helium/sidebar_button_feedback.h').read_text()
prefix+=r"""
unsigned SkColorGetA(SkColor c){return c>>24;}
SkColor SkColorSetA(SkColor c,unsigned a){return (c&0xffffff)|(a<<24);}
"""
prefix+=feedback[feedback.index('namespace helium {'):feedback.index('#endif')]
test=r'''
int main(){@autoreleasepool {
 [NSApplication sharedApplication];
 BrowserView browser;views::Widget child;child.owner=&browser;views::View row{&child};
 NSAppearance* light=[NSAppearance appearanceNamed:NSAppearanceNameAqua];
 NSAppearance* dark=[NSAppearance appearanceNamed:NSAppearanceNameDarkAqua];
 auto appearance=[&](NSAppearance* a){objc_setAssociatedObject(child.native,&kGlassControlAppearanceKey,a,OBJC_ASSOCIATION_RETAIN_NONATOMIC);};
 auto color=[&](NativeGlassColorRole role){return *NativeGlassColor(&row,role);};
 for(NSAppearance* a in @[light,dark]) {
  [a performAsCurrentDrawingAppearance:^{
   CGFloat previous=0;
   for(NSColor* ink in @[toolbar_button::SidebarIconTint(NO,0),
                         toolbar_button::SidebarIconTint(NO,1),
                         toolbar_button::SidebarIconTint(YES,1)]) {
    NSColor* rgb=[ink colorUsingColorSpace:NSColorSpace.sRGBColorSpace];
    CGFloat expected=a==dark?1:0;
    assert(fabs(rgb.redComponent-expected)<.01 && fabs(rgb.greenComponent-expected)<.01 &&
           fabs(rgb.blueComponent-expected)<.01);
    assert(rgb.alphaComponent>previous && rgb.alphaComponent<1);
    previous=rgb.alphaComponent;
   }
  }];
 }
 for(int theme : {2,7})for(bool is_dark : {false,true})for(bool active : {false,true}) {
  browser.widget.key.theme=theme;browser.widget.active=active;appearance(is_dark?dark:light);
  const uint32_t base=0xff000000 | theme<<16 | (is_dark?0x100:0);
  assert(color(NativeGlassColorRole::kSelection)==(base|(active?1:2)));
  assert(color(NativeGlassColorRole::kSelectedLabel)==(base|(active?3:4)));
  assert(color(NativeGlassColorRole::kHover)==(base|(active?5:6)));
  assert(color(NativeGlassColorRole::kSidebarToolbarLabel)==(base|7));
 }
 appearance(light);browser.widget.key.theme=7;browser.widget.active=true;
 const auto themed=color(NativeGlassColorRole::kSelection);
 browser.theme.device=true;const auto system=color(NativeGlassColorRole::kSelection);assert(system!=themed);
 browser.theme.device=false;child.name="Floating browser actions";assert(color(NativeGlassColorRole::kSelection)==system);
 child.name="Floating sidebar controls";browser.widget.key.contrast_mode=ui::ColorProviderKey::ContrastMode::kHigh;
 assert(color(NativeGlassColorRole::kSelection)==system);
 browser.widget.key.contrast_mode=ui::ColorProviderKey::ContrastMode::kNormal;
 browser.widget.key.forced_colors=ui::ColorProviderKey::ForcedColors::kActive;
 assert(color(NativeGlassColorRole::kSelection)==system);
 assert(color(NativeGlassColorRole::kSidebarToolbarLabel)==color(NativeGlassColorRole::kLabel));
 browser.widget.key.forced_colors=ui::ColorProviderKey::ForcedColors::kNone;
 browser.attached=false;assert(color(NativeGlassColorRole::kSelection)==system);
 browser.attached=true;const auto label=color(NativeGlassColorRole::kLabel);
 browser.theme.device=true;assert(color(NativeGlassColorRole::kLabel)==label);
 browser.widget.key.frame_style=ui::ColorProviderKey::FrameStyle::kSystem;
 assert(color(NativeGlassColorRole::kHover)==(0xff070000|5));
 assert(color(NativeGlassColorRole::kSidebarToolbarLabel)==(0xff070000|7));
 appearance([NSAppearance appearanceNamed:NSAppearanceNameAccessibilityHighContrastDarkAqua]);
 assert(color(NativeGlassColorRole::kSidebarToolbarLabel)==(0xff070100|7));
 assert(!NativeGlassColor(nullptr,NativeGlassColorRole::kLabel));
 child.name.clear();
 auto overlay=[&](){return NativeGlassColor(&row,NativeGlassColorRole::kHover);};
 assert(!overlay());
 browser.sidebar=&row;
 for(bool dark_mode : {false,true}){
  browser.widget.key.color_mode=dark_mode?ui::ColorProviderKey::ColorMode::kDark:ui::ColorProviderKey::ColorMode::kLight;
  browser.palette.selection=dark_mode?0xff2a4c62:0xffd6e1d2;
  browser.palette.hover=browser.palette.selection&0x73ffffff;
  const auto hover=overlay().value();
  const auto selected=color(NativeGlassColorRole::kSelection);
  assert((hover>>24)>0 && (hover>>24)<(selected>>24) && (selected>>24)<128);
  assert((hover&0xffffff)==(selected&0xffffff));
  const auto pressed=helium::SidebarButtonFill(hover,true);
  assert(helium::SidebarButtonFill(hover,false)==hover);
  assert((pressed&0xffffff)==(hover&0xffffff));
  assert((hover>>24)==38 && (pressed>>24)==52 && (selected>>24)==76);
  assert(helium::SidebarButtonFill(0xff123456,true)==0xff123456);
  const int mean=(SkColorGetR(selected)+SkColorGetG(selected)+SkColorGetB(selected))/3;
  assert(mean==(dark_mode?164:136));
  // The detached widget owns the rows. Toolbar fills still query the
  // sidebar in the parent widget, which no longer contains the rows.
  views::Widget parent;parent.owner=&browser;parent.name="Browser";
  views::View root{&parent};
  browser.sidebar=&root;child.name="Floating sidebar controls";
  assert(!root.Contains(&row));
  assert(NativeGlassColor(&root,NativeGlassColorRole::kHover)==hover);
  assert(NativeGlassColor(&root,NativeGlassColorRole::kSelection)==selected);
  assert(overlay().value()==hover && color(NativeGlassColorRole::kSelection)==selected);
  child.name.clear();assert(!overlay());
  browser.sidebar=&row;
  if(dark_mode){
   assert(SkColorGetB(selected)>SkColorGetG(selected) && SkColorGetG(selected)>SkColorGetR(selected));
  }else{
   assert(SkColorGetG(selected)>SkColorGetR(selected) && SkColorGetG(selected)>SkColorGetB(selected));
  }
  const auto base=NativePinnedSidebarBackgroundColor(browser);
  const int delta=SkColorGetG(selected)-SkColorGetG(base);
  assert(dark_mode?delta>0:delta<0);
  browser.palette.hover=0xffbc8888;
  assert(overlay().value()!=hover && color(NativeGlassColorRole::kSelection)==selected);
  browser.widget.active=false;
  assert(overlay().value()!=hover && color(NativeGlassColorRole::kSelection)!=selected);
  browser.widget.active=true;
 }
 browser.attached=false;assert(!overlay());browser.attached=true;
 browser.materials=false;assert(!overlay());browser.materials=true;
 browser.widget.key.contrast_mode=ui::ColorProviderKey::ContrastMode::kHigh;
 assert(!overlay());
 browser.widget.key.contrast_mode=ui::ColorProviderKey::ContrastMode::kNormal;
 browser.widget.key.forced_colors=ui::ColorProviderKey::ForcedColors::kActive;
 assert(!overlay());
 puts("PASS: translucent sidebar icons, matching pinned and detached hover and selection, exclusions, owning theme, glass scheme, activation, Native hover, shared sidebar toolbar foreground, accessibility, startup and native labels");
}}
'''
p=o/'sidebar-colors.mm';p.write_text(prefix+enum+fn+test);arch=args.arch
exe=o/f'sidebar-colors-{arch}'
subprocess.run(['xcrun','clang++','-std=c++20','-fobjc-arc','-arch',arch,'-framework','AppKit',str(p),'-o',str(exe)],check=True)
subprocess.run(['/usr/bin/arch','-'+arch,str(exe)],check=True)
