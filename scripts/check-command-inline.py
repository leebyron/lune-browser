#!/usr/bin/env python3
"""Exercise the shared Cmd-T and Cmd-L completion methods with an AppKit field editor."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path)
parser.add_argument('--arch', choices=('arm64', 'x86_64'), required=True)
args = parser.parse_args()
source = (args.source / 'chrome/browser/ui/helium/helium_command_bar_view_mac.mm').read_text()
helpers = source[source.index('namespace {\n\nNSString* CompletionForItem'):source.index('@interface HeliumCommandPane')]
methods = source[source.index('- (void)controlTextDidChange:'):source.index('- (BOOL)control:(NSControl*)control')]
fixture = r'''
#import "chrome/browser/ui/views/helium/native_text_field_mac.h"
#include <cassert>
#include <string>
struct HeliumCommandBarItem {
  enum class Type { kSearch, kUrl, kSiteSearch, kSearchSuggestion, kBang,
                    kCommand, kTab, kHistory, kBookmark, kNavigationSuggestion };
  Type type;
  NSString* title;
  NSString* url_spec = @"";
  std::string site_keyword;
};
namespace base {
NSString* SysUTF8ToNSString(NSString* value) { return value; }
NSString* SysUTF8ToNSString(const std::string& value) { return @(value.c_str()); }
NSString* SysUTF16ToNSString(NSString* value) { return value; }
}
''' + helpers + r'''
@interface Pane : NSObject <NSTextFieldDelegate>
@property(strong) HeliumNativeTextField* input;
@property(copy) void (^onQuery)(NSString*);
@property BOOL tabSearch;
@end
@implementation Pane
''' + methods + r'''
@end
int main() {
 @autoreleasepool {
  [NSApplication sharedApplication];
  NSWindow* window = [[NSWindow alloc] initWithContentRect:NSMakeRect(0,0,500,60)
      styleMask:NSWindowStyleMaskTitled backing:NSBackingStoreBuffered defer:NO];
  Pane* pane = [Pane new];
  pane.input = [[HeliumNativeTextField alloc] initWithFrame:window.contentView.bounds];
  pane.input.font = [NSFont systemFontOfSize:18];
  pane.input.delegate = pane;
  [window.contentView addSubview:pane.input];
  [window makeFirstResponder:pane.input];
  NSTextView* editor = (NSTextView*)pane.input.currentEditor;
  assert(editor);
  using Type = HeliumCommandBarItem::Type;
  HeliumCommandBarItem tab{Type::kTab, @"Example", @"https://www.example.org/path"};
  HeliumCommandBarItem search{Type::kSearch, @"Ex", @"https://engine.test/?q=Ex"};
  HeliumCommandBarItem suggestion{Type::kSearchSuggestion, @"extra time"};
  __block NSString* query;
  __block int changes = 0;
  pane.onQuery = ^(NSString* text) { query = text; ++changes; };
  auto check = [&](NSString* text, NSUInteger start, NSUInteger length) {
    assert([editor.string isEqualToString:text]);
    assert(NSEqualRanges(editor.selectedRange, NSMakeRange(start, length)));
  };
  // Cmd-T, Down before typing. There is no existing text to inherit a font from.
  pane.input.completionQuery = @"";
  [pane updateCompletion:&tab navigating:YES];
  check(@"https://www.example.org/path", tab.url_spec.length, 0);
  assert(changes == 0);
  NSFont* previewFont = [editor.textStorage attribute:NSFontAttributeName
                                              atIndex:0 effectiveRange:nil];
  assert([previewFont isEqual:pane.input.font]);
  [pane updateCompletion:&search navigating:YES];
  check(@"", 0, 0);
  [editor insertText:@"Ex" replacementRange:editor.selectedRange];
  [pane updateCompletion:&tab navigating:NO];
  check(@"Example.org/path", 2, 14);
  [pane updateCompletion:&suggestion navigating:NO];
  check(@"Extra time", 2, 8);
  [pane updateCompletion:&search navigating:NO];
  check(@"Ex", 2, 0);
  [pane updateCompletion:&tab navigating:NO];
  assert(changes == 1 && [query isEqualToString:@"Ex"]);
  [editor insertText:@"t" replacementRange:editor.selectedRange];
  assert([query isEqualToString:@"Ext"]);
  [pane updateCompletion:&suggestion navigating:NO];
  check(@"Extra time", 3, 7);
  [editor deleteBackward:nil];
  [pane updateCompletion:&suggestion navigating:NO];
  check(@"Ext", 3, 0);
  [editor insertText:@"r" replacementRange:editor.selectedRange];
  [pane updateCompletion:&suggestion navigating:NO];
  check(@"Extra time", 4, 6);
  editor.selectedRange = NSMakeRange(5, 5);
  [pane updateCompletion:&tab navigating:NO];
  check(@"Extra time", 5, 5);
  [editor insertText:@"s" replacementRange:editor.selectedRange];
  assert([query isEqualToString:@"Extras"]);
  [editor selectAll:nil];
  [editor insertText:@"zebra" replacementRange:editor.selectedRange];
  tab.title = @"Zebra crossing";
  [pane updateCompletion:&tab navigating:NO];
  check(@"zebra", 5, 0);
  int edits = changes;
  for (auto type : {Type::kTab, Type::kHistory, Type::kBookmark,
                    Type::kNavigationSuggestion, Type::kUrl}) {
    HeliumCommandBarItem destination{type, tab.title, tab.url_spec};
    [pane updateCompletion:&destination navigating:YES];
    check(tab.url_spec, tab.url_spec.length, 0);
  }
  [pane updateCompletion:&suggestion navigating:YES];
  check(@"extra time", 10, 0);
  [pane updateCompletion:&search navigating:YES];
  check(@"zebra", 5, 0);
  assert(changes == edits && [pane.input.completionQuery isEqualToString:@"zebra"]);
  [pane updateCompletion:&tab navigating:YES];
  [editor insertText:@"s" replacementRange:editor.selectedRange];
  assert([query isEqualToString:@"https://www.example.org/paths"]);
  [editor selectAll:nil];
  [editor insertText:@"Ex" replacementRange:editor.selectedRange];
  [pane.input previewResult:@"another site" navigating:YES];
  check(@"another site", 12, 0);
  [pane.input previewResult:@"example.com" navigating:YES];
  check(@"Example.com", 2, 9);
  [pane.input previewResult:@"other" navigating:YES];
  check(@"other", 5, 0);
  [pane.input previewResult:nil navigating:NO];
  check(@"Ex", 2, 0);
  [editor selectAll:nil];
  [editor insertText:@"Ex" replacementRange:editor.selectedRange];
  pane.tabSearch = YES;
  [pane updateCompletion:&tab navigating:NO];
  check(@"Ex", 2, 0);
  pane.tabSearch = NO;
  [editor selectAll:nil];
  [editor insertText:@"!wi" replacementRange:editor.selectedRange];
  HeliumCommandBarItem bang{Type::kBang, @"Wikipedia", @"", "!wiki"};
  [pane updateCompletion:&bang navigating:NO];
  check(@"!wiki", 3, 2);
  [pane updateCompletion:nullptr navigating:NO];
  check(@"!wi", 3, 0);
  [editor selectAll:nil];
  [editor insertText:@"/op" replacementRange:editor.selectedRange];
  HeliumCommandBarItem command{Type::kCommand, @"Open File"};
  [pane updateCompletion:&command navigating:NO];
  check(@"/open File", 3, 7);
  [editor selectAll:nil];
  [editor insertText:@"🍎" replacementRange:editor.selectedRange];
  HeliumCommandBarItem unicode{Type::kSearchSuggestion, @"🍎 pie"};
  [pane updateCompletion:&unicode navigating:NO];
  check(@"🍎 pie", 2, 4);
  [editor setMarkedText:@"x" selectedRange:NSMakeRange(1, 0)
       replacementRange:editor.selectedRange];
  assert(editor.hasMarkedText);
  HeliumCommandBarItem ime{Type::kSearchSuggestion, @"🍎xyz"};
  [pane updateCompletion:&ime navigating:NO];
  check(@"🍎x", 3, 0);
  puts("PASS Cmd-T prefix, row changes, query isolation, typing, deletion, partial edit, substring and Tab Search");
 }
}
'''
with tempfile.TemporaryDirectory(prefix='command-inline-') as tmp:
    path = Path(tmp)
    (path / 'check.mm').write_text(fixture)
    subprocess.run(['xcrun', 'clang++', '-std=c++20', '-fobjc-arc', '-arch', args.arch,
                    '-framework', 'AppKit', '-I', str(args.source),
                    str(args.source / 'chrome/browser/ui/views/helium/native_text_field_mac.mm'), str(path / 'check.mm'), '-o', str(path / 'check')], check=True)
    subprocess.run(['/usr/bin/arch', '-' + args.arch, str(path / 'check')], check=True)
