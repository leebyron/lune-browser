#!/usr/bin/env python3
"""Exercise the prepared sidebar grid's row distribution and reorder boundaries."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path)
parser.add_argument('--arch', choices=('arm64', 'x86_64'), default='arm64')
parser.add_argument('--unified', action='store_true',
                    help='Check moves across browser, launcher and extension slots')
args = parser.parse_args()
header = args.source / 'chrome/browser/ui/views/toolbar/sidebar_toolbar_grid.h'
grid = header.read_text()
grid = grid[grid.index('inline constexpr int kButtonSize'):grid.index('}  // namespace sidebar_toolbar')]

fixture = r'''
#include <algorithm>
#include <cassert>
#include <cstdio>

namespace gfx {
struct Point {
  int x_;
  int x() const { return x_; }
};
struct Rect {
  int x, y, width, height;
  Point CenterPoint() const { return {x + width / 2}; }
};
}
''' + grid + r'''
int main() {
  static_assert(kButtonSize == 32 && kEdgeInset == 10);
  for (int width = 32; width <= 500; ++width) {
    for (int count = 1; count <= 64; ++count) {
      Grid grid(width, count);
      int capacity = width / 32;
      assert(grid.rows == (count + capacity - 1) / capacity);
      assert(grid.First(grid.rows) == count);
      int index = 0;
      for (int row = 0; row < grid.rows; ++row) {
        int columns = grid.Columns(row);
        assert(columns > 0 && columns <= capacity);
        assert(grid.Columns(0) == (count + grid.rows - 1) / grid.rows);
        if (row + 1 < grid.rows)
          assert(columns == grid.Columns(0));
        else
          assert(columns <= grid.Columns(0));
        int right = 0;
        for (int col = 0; col < columns; ++col, ++index) {
          auto slot = grid.Slot(index);
          assert(slot.y == row * 32 && slot.x >= right);
          assert(slot.height == 32 && slot.width == 32);
          if (col == 0)
            assert(slot.x == 0);
          if (grid.rows == 1)
            assert(slot.x == col * 32);
          // Even a short row uses the first row's centerlines.
          assert(slot.x == grid.Slot(col).x);
          right = slot.x + 32;
          assert(right <= width);
          int x = slot.CenterPoint().x(), y = slot.y + 16;
          assert(grid.DropIndex(x, y, 0) == index);
          assert(grid.DropIndex(x, y, count - 1) == index);
        }
        if (grid.rows > 1 && columns > 1 && columns == grid.Columns(0))
          assert(right == width);
      }
      assert(index == count);
      assert(grid.DropIndex(-10, -10, count - 1) == 0);
      assert(grid.DropIndex(width + 10, grid.rows * 32 + 10, 0) == count - 1);
    }
  }
  Grid footer(220, 13);
  assert(footer.rows == 3 && footer.Columns(0) == 5 &&
         footer.Columns(1) == 5 && footer.Columns(2) == 3);
  Grid grid(192, 11);
  assert(grid.Columns(0) == 6 && grid.Columns(1) == 5);
  for (int delta = -2; delta <= 2; ++delta) {
    assert(grid.DropIndex(32 + delta, 16, 0) == 0);
    assert(grid.DropIndex(32 + delta, 16, 1) == 1);
    assert(grid.DropIndex(16, 32 + delta, 0) == 0);
    assert(grid.DropIndex(16, 32 + delta, 6) == 6);
  }
  assert(grid.DropIndex(36, 16, 0) == 1);
  assert(grid.DropIndex(16, 36, 0) == 6);
  // Follow a button through both edges, including the 10 pt outer padding.
  // On a short row the last populated column can be inset from the edge.
  for (int last : {268, 230}) {
    const int travel = (310 - last) + 42;
    for (int step = 0; step <= travel; ++step) {
      double progress = double(step) / travel;
      auto down = WrapSlot(300, last, 32, 0, 64, progress);
      auto up = WrapSlot(300, 0, 64, last, 32, 1 - progress);
      if (last + step == 310) {
        assert(down.x == -42 && up.x == 310);
      } else {
        assert(down.x == up.x && down.y == up.y);
        assert(down.y == (last + step < 310 ? 32 : 64));
        assert(down.x == last + step - (down.y == 64 ? 352 : 0));
      }
    }
  }
  puts("PASS balanced footer geometry, drop targets, stability and row motion");
}
'''
if args.unified:
    fixture = '#include "chrome/browser/ui/toolbar/unified_toolbar_order.h"\n' + fixture
    fixture = fixture.replace('int main() {', r'''
int main() {
  using Order = std::vector<std::string>;
  const Order items{"Home", "extension:A", "Downloads", "Launcher",
                    "extension:B", "Avatar"};
  for (size_t from = 0; from < items.size(); ++from) {
    for (size_t to = 0; to < items.size(); ++to) {
      auto order = items;
      auto expected = items;
      expected.erase(expected.begin() + from);
      expected.insert(expected.begin() + to, items[from]);
      assert(toolbar::MoveButton(order, items[from], items[to], to > from)
             == (from != to));
      assert(order == expected);
    }
  }
  auto order = items;
  assert(!toolbar::MoveButton(order, "extension:gone", "Home", false));
  assert(!toolbar::MoveButton(order, "Home", "menu", true));
  assert(order == items);
  assert(toolbar::MoveButton(order, "extension:B", "Home", false));
  // An invisible launcher or temporary action stays in the saved list.
  assert((order == Order{"extension:B", "Home", "extension:A",
                         "Downloads", "Launcher", "Avatar"}));
  puts("PASS unified ordering and stale drag rejection");
''')

with tempfile.TemporaryDirectory(prefix='sidebar-grid-') as tmp:
    path = Path(tmp) / 'grid.cc'
    path.write_text(fixture)
    exe = path.with_suffix('')
    subprocess.run(['xcrun', 'clang++', '-std=c++20', '-arch', args.arch, '-I', str(args.source),
                    str(path), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
