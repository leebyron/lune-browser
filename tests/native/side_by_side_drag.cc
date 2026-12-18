// Check the production container sort against a changing tab strip.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>

struct Pane {
  Pane* contents_view() { return this; }
  Pane* web_contents() { return this; }
};

struct Model {
  std::vector<Pane*> tabs;
  int GetIndexOfWebContents(Pane* pane) {
    return std::ranges::find(tabs, pane) - tabs.begin();
  }
};

int main() {
  int checks = 0;
  for (int count = 2; count <= 4; ++count) {
    std::array<Pane, 4> panes;
    std::array<Pane*, 4> order;
    for (int i = 0; i < 4; ++i) {
      order[i] = &panes[i];
    }
    const auto original = order;
    Model strip;
    auto* model = &strip;
    auto first = order.begin();
    auto sync = [&] {
      // PRODUCTION_PANE_SORT
    };
    for (int from = 0; from < count; ++from) {
      for (int to = 0; to < count; ++to) {
        strip.tabs.assign(original.begin(), original.end());
        strip.tabs.erase(strip.tabs.begin() + from);
        strip.tabs.insert(strip.tabs.begin() + to, original[from]);
        sync();
        assert(std::ranges::equal(order, strip.tabs));
        strip.tabs.assign(original.begin(), original.end());
        sync();
        assert(order == original);
        ++checks;
      }
    }
  }
  std::cout << checks << " pane orders and reversals passed\n";
}
