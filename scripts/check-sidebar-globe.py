"""Exercise production globe cache decisions with counted rendering and a test LRU."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
parser.add_argument("--arch", required=True, choices=("arm64", "x86_64"))
args = parser.parse_args()
views = args.source / "chrome/browser/ui/views"
src = (views / "helium/native_frame_materials.cc").read_text()
start = src.index("gfx::ImageSkia NativeSidebarFallbackGlobe(")
function = src[start:src.index("\n}", start) + 2]
assert "NativeSidebarFallbackGlobe(color)" in (views / "tabs/tab/tab_icon.cc").read_text()
assert "NativeSidebarFallbackGlobe(SK_ColorBLACK)" in (
    views / "helium/native_frame_materials_mac.mm"
).read_text()

fixture = r"""
#include <cassert>
#include <cstdint>
#include <list>
#include <string_view>
#include <utility>
using SkColor = uint32_t;
namespace base {
template<class K, class V> struct LRUCache {
  std::list<std::pair<K,V>> entries;
  size_t capacity;
  explicit LRUCache(size_t n) : capacity(n) {}
  auto end() { return entries.end(); }
  auto Get(K key) {
    for (auto i = entries.begin(); i != end(); ++i) {
      if (i->first == key) {
        entries.splice(entries.begin(), entries, i);
        return i;
      }
    }
    return end();
  }
  void Put(K key, V value) {
    entries.emplace_front(key, value);
    if (entries.size() > capacity) entries.pop_back();
  }
};
template<class T> struct NoDestructor {
  T value;
  explicit NoDestructor(size_t n) : value(n) {}
  T* operator->() { return &value; }
};
}
namespace gfx {
constexpr int kFaviconSize = 16;
struct Size { int width, height; };
struct Rect {
  Size s;
  explicit Rect(Size size) : s(size) {}
  void ClampToCenteredSize(Size size) { s = size; }
};
struct ImageSkia {
  SkColor tint = 0;
  int pixels = 0;
  bool isNull() const { return !pixels; }
  Size size() const { return {pixels, pixels}; }
};
bool fail_crop = false;
namespace ImageSkiaOperations {
ImageSkia ExtractSubset(ImageSkia image, Rect slot) {
  assert(slot.s.width == 16 && slot.s.height == 16);
  return fail_crop ? ImageSkia{} : ImageSkia{image.tint, 16};
}
}
}
int calls = 0;
bool fail_symbol = false;
gfx::ImageSkia NativeToolbarSymbolForName(std::string_view name, int size,
                                          SkColor color, int points, int artwork) {
  ++calls;
  assert(name == "globe" && size == 20 && points == 14 && artwork == 14);
  return fail_symbol ? gfx::ImageSkia{} : gfx::ImageSkia{color, size};
}
""" + function + r"""
int main() {
  auto check = [](SkColor tint, int expected) {
    auto icon = NativeSidebarFallbackGlobe(tint);
    assert(icon.tint == tint && icon.pixels == 16 && calls == expected);
  };
  constexpr SkColor black = 0xff000000, white = 0xffffffff;
  for (int i = 0; i < 200; ++i) check(black, 1);
  check(white, 2);
  check(0x80ffffff, 3);
  check(0xff123456, 4);
  check(black, 4);
  check(0xffabcdef, 5);
  check(black, 5);
  check(white, 6);
  fail_symbol = true;
  assert(NativeSidebarFallbackGlobe(1).isNull());
  fail_symbol = false;
  check(1, 8);
  gfx::fail_crop = true;
  assert(NativeSidebarFallbackGlobe(2).isNull());
  gfx::fail_crop = false;
  check(2, 10);
}
"""
with tempfile.TemporaryDirectory(prefix="lune-globe-") as tmp:
    binary = Path(tmp) / "globe"
    subprocess.run(
        ["xcrun", "clang++", "-arch", args.arch, "-std=c++20", "-x", "c++",
         "-", "-o", binary], input=fixture, text=True, check=True,
    )
    subprocess.run([binary], check=True)
print("PASS", args.arch, "sidebar globe reuse, tint, alpha, eviction, geometry, retries")
