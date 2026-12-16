#!/usr/bin/env python3
"""Check pinned sidebar paint changes at unchanged layout geometry.

Compile the part of the production method before resizing and corner layout
so the fixture exercises the same early-return behavior as the browser.
"""
from pathlib import Path
import argparse
import subprocess
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
parser.add_argument("--arch", required=True, choices=("arm64","x86_64"))
args = parser.parse_args()
path = args.source/"chrome/browser/ui/views/frame/vertical_tab_strip_region_view.cc"
source = path.read_text()
start = source.index("void VerticalTabStripRegionView::SetFloatingStyleForLayout(")
end = source.index("  resize_area_->SetVisible(", start)
production = source[start:end] + "}\n"
paint = path.with_name("custom_corners.cc").read_text()
start = paint.index("if (std::holds_alternative<NativeSidebarTheme>(color_choice.color)) {")
start = paint.index("\n", start)
end = paint.index("color = helium::NativePinnedSidebarBackgroundColor", start)
opacity = paint[start:end]

prefix = r'''
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <variant>
#define BUILDFLAG(x) 1
constexpr int kColorToolbar = 1;
namespace prefs { constexpr int kPinnedSidebarOpacity = 2; }

struct BrowserView {
  double saved_opacity = 70;
  BrowserView* GetProfile() { return this; }
  BrowserView* GetPrefs() { return this; }
  double GetDouble(int) const { return saved_opacity; }
  bool fullscreen = false;
  bool pinned = true;
  bool content_fullscreen = false;
  bool materials = true;
  bool IsFullscreen() const { return fullscreen; }
  bool IsZenModeEnabledForLayout() const { return true; }
  bool IsVerticalAddressBarInSidebar() const { return true; }
  bool IsZenModeSideChromePinnedForLayout() const {
    return pinned && !content_fullscreen;
  }
};
namespace helium {
bool ShouldUseNativeFrameMaterials(const BrowserView* browser) {
  return browser->materials;
}
}
struct CustomCornersBackground {
  struct FrameTheme {};
  struct NativeSidebarTheme {};
  using ColorChoice = std::variant<FrameTheme, int, NativeSidebarTheme>;
  void SetPrimaryColor(ColorChoice color) {
    uses_sidebar_theme = std::holds_alternative<NativeSidebarTheme>(color);
  }
  void SetPaintWithNativeFrameMaterials(bool paint) {
    paints_with_native = paint;
  }
  bool is_visible() const { return true; }
  bool uses_sidebar_theme = false;
  bool paints_with_native = false;
};
struct VerticalTabStripRegionView {
  enum class FloatingStyle { kNone, kDetached, kAttachedLeading, kAttachedTrailing };
  FloatingStyle floating_style_ = FloatingStyle::kNone;
  int floating_corner_radius_ = 0;
  bool floating_below_toolbar_ = false;
  BrowserView browser;
  CustomCornersBackground backing;
  BrowserView* browser_view() { return &browser; }
  float FillOpacity() {
    auto browser_view = [this]() -> BrowserView& { return browser; };
    struct { float opacity = 1; } color_choice;
''' + opacity + r'''
    return color_choice.opacity;
  }
  CustomCornersBackground* background() { return &backing; }
  void SetFloatingStyleForLayout(FloatingStyle style, int corner_radius,
                                 bool below_toolbar);
};
'''
fixture = r'''
int main() {
  using Style = VerticalTabStripRegionView::FloatingStyle;
  VerticalTabStripRegionView sidebar;
  unsigned checks = 0;
  unsigned failed = 0;
  auto case_for = [&](const char* title, Style style, bool sidebar_fill,
                      bool native_paint) {
    ++checks;
    sidebar.SetFloatingStyleForLayout(style, 0, false);
    if (sidebar.backing.uses_sidebar_theme != sidebar_fill ||
        sidebar.backing.paints_with_native != native_paint) {
      ++failed;
      std::printf("Failed %s: sidebar_theme=%d native=%d\n", title,
                  sidebar.backing.uses_sidebar_theme,
                  sidebar.backing.paints_with_native);
    }
  };
  case_for("pinned and windowed", Style::kNone, true, true);
  sidebar.browser.fullscreen = true;
  case_for("enter fullscreen without changed geometry", Style::kNone, true, true);
  case_for("pinned and expanded on hover", Style::kAttachedLeading, true, true);
  case_for("pinned and expanded from right", Style::kAttachedTrailing, true, true);
  sidebar.browser.pinned = false;
  case_for("detach while fullscreen", Style::kDetached, false, true);
  sidebar.browser.pinned = true;
  case_for("re-pin while fullscreen", Style::kNone, true, true);
  sidebar.browser.content_fullscreen = true;
  case_for("webpage fullscreen suppresses sidebar", Style::kNone, false, false);
  sidebar.browser.content_fullscreen = false;
  sidebar.browser.materials = false;
  case_for("native materials ineligible", Style::kNone, false, false);
  sidebar.browser.materials = true;
  case_for("materials eligible again", Style::kNone, true, true);
  sidebar.browser.fullscreen = false;
  case_for("exit fullscreen without changed geometry", Style::kNone, true, true);
  for (double saved : {0.0, 43.7, 70.0, 100.0}) {
    sidebar.browser.saved_opacity = saved;
    for (bool full : {false, true, false}) {
      sidebar.browser.fullscreen = full;
      ++checks;
      const float fill = sidebar.FillOpacity();
      if (std::abs(fill - (full ? 1.0 : saved / 100)) > 0.00001 ||
          sidebar.browser.saved_opacity != saved) {
        ++failed;
        std::printf("Failed fullscreen=%d saved=%g fill=%g\n", full, saved, fill);
      }
    }
  }
  if (!failed) std::printf("PASS: %u pinned sidebar parity policy cases\n", checks);
  return failed != 0;
}
'''
with tempfile.TemporaryDirectory(prefix="lune-sidebar-backing-policy-") as temp:
    path = Path(temp)
    source = path/"policy.cc"
    source.write_text(prefix+production+fixture)
    executable = path/"policy"
    subprocess.run(["xcrun","clang++","-std=c++20","-arch",args.arch,
                    str(source),"-o",str(executable)],check=True)
    subprocess.run([executable],check=True)
