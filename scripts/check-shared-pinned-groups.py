#!/usr/bin/env python3
"""Check shared pins and recently closed windows in disposable Lune profiles."""

import argparse
import importlib.util
import json
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
from contextlib import closing, contextmanager

import websocket

from browser_test_profiles import temporary_profile
from older_tabs_session_fixture import commands

spec = importlib.util.spec_from_file_location(
    'native_tabs', Path(__file__).with_name('check-native-tab-cycling.py'))
native_tabs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native_tabs)

TITLE = '🌙 Reading list'
PREF = 'helium.browser.persistent_pins'
FLAGS = ['--no-first-run', '--no-default-browser-check', '--use-mock-keychain',
         '--disable-background-networking', '--disable-sync',
         '--custom-update-server-url=http://127.0.0.1:9/']


def write_pages(root):
    labels = {'a': 'Article A', 'b': 'Article B', 'notes': 'Reading notes',
              'pin': 'Pinned reference', 'one': 'Window One', 'two': 'Window Two'}
    for slug, title in labels.items():
        other = 'a' if slug == 'b' else 'b'
        page = root / (slug + '.html')
        page.write_text(f'<!doctype html><meta charset="utf-8"><title>{title}</title>'
                        f'<main style="font:20px system-ui;max-width:34em;margin:12vh auto">'
                        f'<h1>{title}</h1><p>Lune 159 local review profile</p>'
                        f'<p><a href="{other}.html">Open Article {other.upper()} in this tab</a></p></main>')
    return {k: (root / (k + '.html')).as_uri() for k in labels}


class WindowTest:
    def __init__(self, cdp, controller, settings):
        self.cdp, self.controller, self.settings = cdp, controller, settings

    def js(self, script):
        return self.cdp.evaluate(self.controller, script)

    def pref(self):
        return self.cdp.evaluate(self.settings, f'''new Promise(done =>
          chrome.settingsPrivate.getPref("{PREF}", p => done(p.value)))''')

    def legacy_pref(self):
        return self.cdp.evaluate(self.settings, f'''new Promise(done =>
          chrome.settingsPrivate.getPref("{PREF}", p => done(p?.value ?? false)))''')

    def enable(self):
        assert self.pref() is False
        toggle = """(() => {
          function locate(root) {
            const toggle = root.querySelector('#persistentPins');
            if (toggle) return toggle;
            for (const node of root.querySelectorAll('*')) {
              const found = node.shadowRoot && locate(node.shadowRoot);
              if (found) return found;
            }
          }
          const toggle = locate(document);
          if (!toggle?.pref || toggle.disabled ||
              toggle.hasAttribute('effectively-disabled_')) return false;
          if (toggle.pref.key !== 'helium.browser.persistent_pins' ||
              toggle.label !== 'Keep pinned tabs across windows and sessions' ||
              toggle.subLabel !== 'Pinned tabs show up in every window and stay pinned when closed. When disabled, each window keeps its own pinned tabs.' ||
              toggle.checked) throw Error('Unexpected persistent pins control');
          toggle.click();
          return true;
        })()"""
        native_tabs.wait_for(lambda: self.cdp.evaluate(self.settings, toggle),
                             'persistent pins control in Appearance and Behavior')
        native_tabs.wait_for(self.pref, 'sharing enabled')

    def groups(self):
        return self.js('chrome.tabGroups.query({})')

    def tabs(self):
        return self.js('chrome.tabs.query({})')

    def copies(self, title, count):
        def read():
            groups = [g for g in self.groups() if g['title'] == title]
            return (groups,) if len(groups) == count else None
        try:
            return native_tabs.wait_for(read, f'{count} copies of {title}')[0]
        except RuntimeError as error:
            existing = [(g['windowId'], g['title']) for g in self.groups()]
            windows = [w['id'] for w in self.js('chrome.windows.getAll()')]
            raise AssertionError(f'Expected {count} copies of {title}, got {existing} '
                                 f'in windows {windows}') from error

    def tab(self, window, url):
        return native_tabs.wait_for(lambda: next((t for t in self.tabs()
            if t['windowId'] == window and (t.get('pendingUrl') == url or t.get('url') == url)), None),
            f'{url} in window {window}')

    def create(self, window, url, pinned=False):
        return self.js('chrome.tabs.create(' + json.dumps(dict(windowId=window, url=url,
                       active=False, pinned=pinned)) + ')')['id']


@contextmanager
def launch(binary, profile, ext, controller_url, log):
    # Tab and group creation may hide or discard a tab hosting test controls.
    # Run tab API calls in an attached extension worker throughout the session.
    manifest_path = ext / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    worker_url = controller_url.rsplit('/', 1)[0] + '/controller.js'
    manifest['background'] = {'service_worker': 'controller.js'}
    manifest_path.write_text(json.dumps(manifest))
    (ext / 'controller.js').write_text(
        'chrome.runtime.onMessage.addListener((message, sender, reply) => reply(true));')
    active = profile / 'DevToolsActivePort'
    active.unlink(missing_ok=True)
    args = [str(binary), *FLAGS, f'--user-data-dir={profile}', '--remote-debugging-port=0',
            f'--load-extension={ext}', f'--disable-extensions-except={ext}']
    with native_tabs.browser_process(args, log) as process:
        def ready():
            if process.poll() is not None:
                raise RuntimeError(f'Preview exited with {process.returncode}. See {log}')
            if active.exists() and len(lines := active.read_text().splitlines()) == 2:
                return lines
        port, path = native_tabs.wait_for(ready, 'preview browser', 120)
        with closing(websocket.create_connection(
                f'ws://127.0.0.1:{port}{path}', suppress_origin=True, timeout=20)) as socket:
            cdp = native_tabs.DevTools(socket)
            owned_targets = []
            def page(url):
                # Restored background pages can be deferred until activated.
                # Open live test controls and remove them before saving session.
                target = cdp.send('Target.createTarget', {'url': url})['targetId']
                owned_targets.append(target)
                return cdp.attach(target)
            fixture_page = page(controller_url)
            settings = page('chrome://settings/appearance')
            native_tabs.wait_for(lambda: cdp.evaluate(fixture_page, '!!window.chrome?.tabs'), 'fixture controls')
            assert cdp.evaluate(fixture_page, 'chrome.runtime.sendMessage({wake: true})')
            worker = native_tabs.wait_for(lambda: next((t['targetId'] for t in
                cdp.send('Target.getTargets')['targetInfos'] if t['type'] == 'service_worker'
                and t['url'] == worker_url), None), 'fixture extension worker')
            control = cdp.attach(worker)
            native_tabs.wait_for(lambda: cdp.evaluate(settings, '!!window.chrome?.settingsPrivate'),
                                 'appearance settings')
            yield WindowTest(cdp, control, settings)
            for session in (control, fixture_page, settings):
                cdp.send('Target.detachFromTarget', {'sessionId': session})
            for target in owned_targets:
                cdp.send('Target.closeTarget', {'targetId': target})
            native_tabs.wait_for(lambda: not any(
                t['targetId'] in owned_targets for t in cdp.send('Target.getTargets')['targetInfos']),
                'test controls to close')
            socket.send(json.dumps({'id': cdp.sequence + 1, 'method': 'Browser.close'}))
        code = process.wait(timeout=30)
        if code:
            raise RuntimeError(f'Browser quit with status {code}. See {log}')


def legacy_pin(profile, rows=(), pin_group=True):
    # Generate a genuine 159 session first, then set Lune's documented trailing
    # is_pinned field on just our fixture group, as an older Lune profile would.
    sessions = sorted((profile / 'Default/Sessions').glob('Session_*'))
    records = []
    changed = 0
    splits = {}
    for kind, payload in commands(sessions[-1]):
        if kind == 36:
            splits[struct.unpack_from('<i', payload)[0]] = payload[4:]
        if kind == 27 and TITLE.encode('utf-16le') in payload:
            assert payload[-4:] == bytes(4)
            payload = payload[:-4] + struct.pack('<I', int(pin_group))
            changed += 1
        records.append(struct.pack('<HB', len(payload) + 1, kind) + payload)
    # Chromium's extension API can create pairs only. Extend the saved
    # pair to the remaining adjacent fixture tabs before restoring it.
    for row in rows:
        split = splits[row[0]]
        assert split == splits[row[1]] and any(split)
        for tab in row[2:]:
            records.append(struct.pack('<HBi', len(split) + 5, 36, tab) + split)
    assert changed, 'Missing fixture group in saved Chromium session'
    sessions[-1].write_bytes(b'SNSS' + struct.pack('<I', 3) + b''.join(records))


def initial(test, urls):
    assert test.legacy_pref() is False
    first = test.js('chrome.windows.getCurrent()')['id']
    test.create(first, urls['one'])
    members = [test.create(first, urls[key]) for key in ('a', 'notes')]
    group = test.js(f'chrome.tabs.group({{tabIds: {members}, createProperties: {{windowId:{first}}}}})')
    test.js('chrome.tabGroups.update(' + str(group) + ', ' +
            json.dumps(dict(title=TITLE, color='purple', collapsed=False)) + ')')
    test.js(f'chrome.tabs.createSplit({members})')
    test.create(first, urls['pin'], pinned=True)
    test.js('chrome.windows.create(' + json.dumps(dict(url=urls['two'])) + ')')
    test.copies(TITLE, 1)
    for key in ('a', 'notes', 'pin'):
        test.tab(first, urls[key])


def exercise(test, urls, report):
    assert test.pref() is False
    source = test.copies(TITLE, 1)[0]
    original = source['windowId']
    other = next(t['windowId'] for t in test.tabs() if t.get('url') == urls['two'])
    assert original != other
    report.append('Legacy pinned group and pin stayed in their original window with sharing off')
    test.enable()
    groups = test.copies(TITLE, 2)
    assert len(set(g['id'] for g in groups)) == 2
    original_tab = test.tab(original, urls['a'])['id']
    remote_tab = test.tab(other, urls['a'])['id']
    assert test.tab(other, urls['pin'])['pinned']
    for win in (original, other):
        split = test.tab(win, urls['a'])['splitViewId']
        assert split != -1 and test.tab(win, urls['notes'])['splitViewId'] == split
    report.append('Enabling from Settings adopted an existing pinned tab, group and split pair')
    test.js(f'chrome.tabs.update({original_tab}, ' + json.dumps(dict(url=urls['b'])) + ')')
    test.tab(original, urls['b'])
    assert test.tab(other, urls['a'])['id'] == remote_tab
    third = test.js('chrome.windows.create(' + json.dumps(dict(url=urls['one'])) + ')')['id']
    test.copies(TITLE, 3)
    assert test.tab(third, urls['a'])
    assert test.tab(third, urls['a'])['splitViewId'] == test.tab(third, urls['notes'])['splitViewId'] != -1
    report.append('Navigation to B kept A and the split pair in a newly opened window')
    name = '📚 Revised reading'
    test.js(f'chrome.tabGroups.update({source["id"]}, ' +
            json.dumps(dict(title=name, color='green', collapsed=True)) + ')')
    groups = test.copies(name, 3)
    assert all(g['color'] == 'green' and g['collapsed'] == (g['windowId'] == original) for g in groups)
    assert test.tab(other, urls['a'])['id'] == remote_tab
    report.append('Title, emoji and color propagated while collapse and live tab identity stayed local')
    local_group = next(g['id'] for g in groups if g['windowId'] == original)
    extra = test.create(original, urls['two'] + '?extra')
    test.js(f'chrome.tabs.group({{groupId: {local_group}, tabIds: [{extra}]}})')
    for win in (other, third):
        assert test.tab(win, urls['two'] + '?extra')['groupId'] in [g['id'] for g in groups]
    test.js(f'chrome.tabs.remove({extra})')
    report.append('Adding a tab to the live group propagated to both other windows')
    for win in (original, other):
        assert test.tab(win, urls['notes'])['groupId'] != -1
    test.js(f'chrome.tabs.remove({test.tab(original, urls["notes"])["id"]})')
    native_tabs.wait_for(lambda: all(t.get('url') != urls['notes'] for t in test.tabs()),
                         'member removed in every window')
    test.js(f'chrome.windows.remove({third})')
    test.copies(name, 2)
    report.append('Closing one member propagated while closing a window retained the group')
    return name


def reopen_rows(test, urls, count, report):
    def order(window):
        local = sorted((t for t in test.tabs() if t['windowId'] == window),
                       key=lambda t: t['index'])
        return [t.get('pendingUrl') or t['url'] for t in local]

    def verify(window, names):
        ids = set()
        for name in names:
            tabs = [test.tab(window, urls[name] + f'?{i}') for i in range(count)]
            assert len({t['splitViewId'] for t in tabs}) == 1, tabs
            ids.add(tabs[0]['splitViewId'])
        assert len(ids) == len(names) and -1 not in ids, ids

    source = test.copies(TITLE, 1)[0]['windowId']
    # Keep the test controls alive in the other window.
    other = next(w['id'] for w in test.js('chrome.windows.getAll()') if w['id'] != source)
    for tab in test.tabs():
        if tab['windowId'] == source and not (tab.get('pendingUrl') or tab['url']).startswith('file:'):
            test.js(f'chrome.tabs.move({tab["id"]}, {{windowId:{other},index:-1}})')
    selected = urls['pin'] + '?1'
    test.js(f'chrome.tabs.update({test.tab(source, selected)["id"]}, {{active:true}})')
    test.js('chrome.sessions.getRecentlyClosed({})')
    for names in (('pin', 'notes'), ('pin',)):
        if len(names) == 1:
            remove = [t['id'] for t in test.tabs() if t['windowId'] == source and
                      not (t.get('pendingUrl') or t['url']).startswith(urls['pin'] + '?')]
            test.js(f'chrome.tabs.remove({remove})')
        original = order(source)
        verify(source, names)
        test.js(f'chrome.windows.remove({source})')
        closed = native_tabs.wait_for(lambda: next((e['window'] for e in
            test.js('chrome.sessions.getRecentlyClosed({})') if 'window' in e), None),
            'recently closed fixture window')
        restored = test.js('chrome.sessions.restore(' + json.dumps(closed['sessionId']) + ')')
        source = restored['window']['id']
        verify(source, names)
        assert order(source) == original, (order(source), original)
        assert test.tab(source, selected)['active']
        case = 'ordinary and grouped rows' if len(names) == 2 else 'a single row'
        report.append(f'Reopened {case} with {count} panes, preserving order and selection')


def shared_rows(binary, profile, ext, control, urls, logdir, report, count, reopen):
    rows = []
    if reopen:
        manifest = ext / 'manifest.json'
        data = json.loads(manifest.read_text())
        data['permissions'].append('sessions')
        manifest.write_text(json.dumps(data))
    with launch(binary, profile, ext, control, logdir/'create.log') as test:
        window = test.js('chrome.windows.getCurrent()')['id']
        if reopen:
            window = test.js('chrome.windows.create(' + json.dumps(dict(url=urls['one'])) + ')')['id']
        for pinned in (True, False):
            ids = [test.create(window, urls['pin' if pinned else 'notes'] + f'?{i}', pinned and not reopen)
                   for i in range(count)]
            ids.sort(key=lambda tab: test.js(f'chrome.tabs.get({tab})')['index'])
            if not pinned:
                group = test.js(f'chrome.tabs.group({{tabIds:{ids}}})')
                test.js(f'chrome.tabGroups.update({group}, {{title:{json.dumps(TITLE)}}})')
            test.js(f'chrome.tabs.createSplit({ids[:2]})')
            rows.append(ids)
    legacy_pin(profile, rows, pin_group=not reopen)

    def copies(test, windows, pinned, order, joined=True):
        def read():
            result = {}
            for tab in test.tabs():
                if (tab['pinned'] if pinned else tab['groupId'] != -1):
                    result.setdefault(tab['windowId'], []).append(tab)
            if len(result) != windows:
                return
            for tabs in result.values():
                tabs.sort(key=lambda t: t['index'])
                ids = {t['splitViewId'] for t in tabs}
                if len(ids) != 1 or (-1 in ids) == joined:
                    return
                if [(t.get('pendingUrl') or t['url']) for t in tabs] != order:
                    return
            return result
        return native_tabs.wait_for(read, f'{windows} copies, pinned={pinned}, joined={joined}, {order}')

    orders = {}
    with launch(binary, profile, ext, control, logdir/'share.log') as test:
        if reopen:
            reopen_rows(test, urls, count, report)
            return
        for pinned in (True, False):
            tabs = sorted((t for t in test.tabs() if
                           (t['pinned'] if pinned else t['groupId'] != -1)), key=lambda t: t['index'])
            assert len(tabs) == count
            orders[pinned] = [t.get('pendingUrl') or t['url'] for t in tabs]
            copies(test, 1, pinned, orders[pinned])
        test.enable()
        test.js('chrome.windows.create(' + json.dumps(dict(url=urls['two'])) + ')')
        for pinned, order in orders.items():
            before = copies(test, 2, pinned, order)
            first = next(iter(before.values()))
            test.js(f'chrome.tabs.move({first[0]["id"]}, {{index:{first[-1]["index"]}}})')
            order.append(order.pop(0))
            after = copies(test, 2, pinned, order)
            for win, tabs in before.items():
                assert [t['id'] for t in after[win]] == [t['id'] for t in tabs[1:] + tabs[:1]]
                assert after[win][0]['splitViewId'] == tabs[0]['splitViewId']
            report.append(f'{count} panes shared and reordered in place, grid={pinned}')
    with launch(binary, profile, ext, control, logdir/'restart.log') as test:
        for pinned, order in orders.items():
            tabs = next(iter(copies(test, 2, pinned, order).values()))
            test.js(f'chrome.tabs.unsplit({tabs[0]["splitViewId"]})')
            copies(test, 2, pinned, order, joined=False)
            report.append(f'{count} panes restored and separated, grid={pinned}')


def run(binary, root, review, logdir, report, previous_binary=None, panes=None, reopen=False):
    profile = root / 'profile'
    (profile / 'Default').mkdir(parents=True)
    (profile / 'Default/Preferences').write_text(json.dumps({'helium': {
        'completed_onboarding': True, 'services': {'enabled': False, 'browser_updates': False}}}))
    ext, control = native_tabs.install_fixture(profile)
    urls = write_pages(root)
    if panes:
        return shared_rows(binary, profile, ext, control, urls, logdir, report, panes, reopen)
    seed_binary = previous_binary or binary
    with launch(seed_binary, profile, ext, control, logdir/'01-create.log') as test:
        original_version = test.cdp.send('Browser.getVersion')['product']
        initial(test, urls)
    legacy_pin(profile)
    if previous_binary:
        with launch(previous_binary, profile, ext, control, logdir/'01-legacy-restore.log') as test:
            assert test.legacy_pref() is False
            assert len(test.copies(TITLE, 1)) == 1 and len(test.js('chrome.windows.getAll()')) == 2
        report.append(f'{original_version} created and restored the two-window split session')
    with launch(binary, profile, ext, control, logdir/'02-restore.log') as test:
        version = test.cdp.send('Browser.getVersion')['product']
        if previous_binary:
            assert original_version != version, (original_version, version)
        report.append(f'{version} reopened the saved session')
        if review:
            assert test.pref() is False and len(test.copies(TITLE, 1)) == 1
            targets = test.cdp.send('Target.getTargets')['targetInfos']
            for t in targets:
                if t['url'] == 'chrome://newtab/':
                    test.cdp.send('Target.closeTarget', {'targetId':t['targetId']})
        else:
            name = exercise(test, urls, report)
    if review:
        launcher = root/'Open Lune Review.command'
        launcher.write_text('#!/bin/zsh\nexec ' +
            shlex.join([str(binary), *FLAGS, f'--user-data-dir={profile}'])+'\n')
        launcher.chmod(0o700)
        return launcher
    with launch(binary, profile, ext, control, logdir/'03-restart.log') as test:
        assert test.pref()
        groups = test.copies(name, 2)
        members = [t for t in test.tabs() if t['groupId'] in [g['id'] for g in groups]]
        assert len(members) == 2
        test.js(f'chrome.tabs.remove({members[0]["id"]})')
        test.copies(name, 0)
        report.extend(['Quit and restart preserved two group copies with one member each',
                       'Closing the last member removed the group from both windows'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--reopen', action='store_true',
                        help='Check Recently Closed instead of persistent pins')
    parser.add_argument('--panes', type=int, choices=(2, 3, 4),
                        help='Test side-by-side rows of this size')
    parser.add_argument('--review', action='store_true')
    parser.add_argument('--previous-output', type=Path,
                        help='Disposable previous release output used to create the migration session')
    args = parser.parse_args()
    if args.reopen and not args.panes:
        parser.error('--reopen requires --panes')
    if args.panes and (args.review or args.previous_output):
        parser.error('--panes runs only on the current headless build')
    if not args.review:
        # The native multi-tab close sheet is exercised separately. Headless
        # still creates normal browser windows and uses the same tab model.
        FLAGS.append('--headless=new')

    def preview_binary(output):
        path = (output/'Lune.app/Contents/MacOS/Lune').resolve(strict=True)
        if path.is_relative_to('/Applications') or path.is_relative_to(Path.home()/'Applications'):
            parser.error('Select a disposable build output')
        return path

    binary = preview_binary(args.output)
    previous_binary = preview_binary(args.previous_output) if args.previous_output else None
    args.evidence.mkdir(parents=True, exist_ok=True)
    cases = []
    result = {'passed': False, 'cases': cases, 'binary': str(binary),
              'mode': 'headed' if args.review else 'headless'}
    try:
        if args.review:
            root = Path(tempfile.mkdtemp(dir='/private/tmp', prefix='lune-159-review-'))
            print(run(binary, root, True, args.evidence, cases, previous_binary), flush=True)
            result['review_directory'] = str(root)
        else:
            with temporary_profile('lune-159-group-check-') as tmp:
                run(binary, Path(tmp), False, args.evidence, cases, previous_binary, args.panes, args.reopen)
        result['passed'] = True
    finally:
        (args.evidence/'result.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
