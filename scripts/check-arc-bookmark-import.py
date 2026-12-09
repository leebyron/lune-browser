#!/usr/bin/env python3
"""Check Arc bookmark import through packaged Setup and Settings."""

import argparse
import hashlib
import json
import os
from pathlib import Path

from browser_test_profiles import temporary_profile
from release.check_update import session


IMPORT_BOOKMARKS = """
const done = arguments[arguments.length - 1];
const response = cr.webUIResponse;
const listener = cr.webUIListenerCallback;
cr.webUIListenerCallback = (name, ...args) => {
  if (name === 'import-data-status-changed' && ['succeeded', 'failed'].includes(args[0])) {
    cr.webUIListenerCallback = listener;
    done(args[0]);
    return;
  }
  listener(name, ...args);
};
cr.webUIResponse = (id, ok, profiles) => {
  if (id !== 'arc-bookmark-check') {
    response(id, ok, profiles);
    return;
  }
  cr.webUIResponse = response;
  const arc = ok && profiles.find(profile => profile.name === 'Arc' && profile.favorites);
  if (!arc) {
    done('Arc fixture profile missing');
    return;
  }
  chrome.send('importData', [arc.index, {
    import_dialog_autofill_form_data: false,
    import_dialog_bookmarks: true,
    import_dialog_history: false,
    import_dialog_saved_passwords: false,
    import_dialog_search_engine: false,
    import_dialog_extensions: false,
    import_dialog_tabs: false,
  }]);
};
chrome.send('initializeImportDialog', ['arc-bookmark-check']);
"""


def container(*children):
    return {'childrenIds': children, 'data': {'itemContainer': {}}}


def tab(title):
    return {'data': {'tab': {'savedTitle': title,
                            'savedURL': f'https://example.test/{title.lower()}'}}}


def space(title, *container_ids):
    return {'title': title, 'profile': {'default': True}, 'containerIDs': container_ids}


def cases():
    main = {
        'items': [
            'favorites', container('weather'), 'weather', tab('Weather'),
            'studio', container('notes'), 'notes', {'title': 'Notes', 'childrenIds': ['plan']},
            'plan', tab('Plan'), 'travel', container('map'), 'map', tab('Map'),
            'today', container('article'), 'article', tab('Article'),
        ],
        'spaces': ['s1', space('Studio', 'pinned', 'studio', 'unpinned', 'today'),
                   's2', space('Travel', 'pinned', 'travel')],
        'topAppsContainerIDs': [{'default': True}, 'favorites'],
    }
    little = [
        {'littleBrowser': {'_0': 'window'}},
        {'items': ['stub', container()],
         'spaces': ['s0', space(None, 'unpinned', 'stub')],
         'topAppsContainerIDs': []},
    ]
    global_side = [{'global': {}}, main]
    return {
        'main-first': global_side + little,
        'little-arc-first': little + global_side,
        'legacy-first-pair': ['legacy', main, {'global': {}}],
        'malformed-global-first': [{'global': {}}, {'items': None}] + little + global_side,
    }


def fixture(home, containers):
    arc = home / 'Library/Application Support/Arc'
    user_data = arc / 'User Data'
    (user_data / 'Default').mkdir(parents=True)
    (user_data / 'Local State').write_text(json.dumps(
        {'profile': {'last_used': 'Default', 'info_cache': {'Default': {'name': 'Arc Fixture'}}}}))
    sidebar = arc / 'StorableSidebar.json'
    sidebar.write_text(json.dumps({'version': 1, 'sidebar': {'containers': containers}}))
    return sidebar


def bookmarks(node, path=()):
    if node['type'] == 'url':
        if node['url'].startswith('https://example.test/'):
            yield {'title': node['name'], 'url': node['url'], 'folders': list(path)}
        return
    for child in node['children']:
        yield from bookmarks(child, (*path, node['name']))


def check(app, driver, log, page, containers):
    with temporary_profile('lune-arc-bookmark-check-') as scratch:
        home = Path(scratch) / 'home'
        profile = Path(scratch) / 'profile'
        profile.mkdir()
        sidebar = fixture(home, containers)
        original = hashlib.sha256(sidebar.read_bytes()).digest()
        previous_home = os.environ.get('CFFIXED_USER_HOME')
        os.environ['CFFIXED_USER_HOME'] = str(home)
        try:
            with session(app, driver, profile, log, [
                '--lang=en-US', '--custom-update-server-url=http://127.0.0.1:1/',
            ]) as request:
                request('POST', '/url', {'url': page})
                status = request('POST', '/execute/async', {'args': [], 'script': IMPORT_BOOKMARKS})
        finally:
            if previous_home is None:
                del os.environ['CFFIXED_USER_HOME']
            else:
                os.environ['CFFIXED_USER_HOME'] = previous_home
        destination = profile / 'Default/Bookmarks'
        roots = json.loads(destination.read_text())['roots'] if destination.exists() else {}
        found = [item for root in roots.values() for item in bookmarks(root)]
        return {
            'status': status,
            'source_unchanged': hashlib.sha256(sidebar.read_bytes()).digest() == original,
            'bookmarks': sorted(found, key=lambda item: item['title']),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', required=True, type=Path)
    parser.add_argument('--driver', required=True, type=Path)
    parser.add_argument('--evidence', required=True, type=Path)
    args = parser.parse_args()
    args.evidence.mkdir(parents=True, exist_ok=True)
    expected = {
        'status': 'succeeded',
        'source_unchanged': True,
        'bookmarks': [
            {'title': 'Map', 'url': 'https://example.test/map',
             'folders': ['Bookmarks Bar', 'Imported from Arc', 'Travel']},
            {'title': 'Plan', 'url': 'https://example.test/plan',
             'folders': ['Bookmarks Bar', 'Imported from Arc', 'Studio', 'Notes']},
            {'title': 'Weather', 'url': 'https://example.test/weather', 'folders': ['Bookmarks Bar']},
        ],
    }
    results = {}
    failures = []
    for entry, page in (('setup', 'chrome://setup/'), ('settings', 'chrome://settings/importData')):
        results[entry] = {}
        for name, containers in cases().items():
            actual = check(args.app, args.driver, args.evidence / f'{entry}-{name}.log',
                           page, containers)
            results[entry][name] = actual
            if actual != expected:
                failures.append(f'{entry}/{name}')
    report = args.evidence / 'import-results.json'
    report.write_text(json.dumps(results, indent=2) + '\n')
    if failures:
        raise SystemExit(f'Arc bookmark import differed in {", ".join(failures)}. See {report}')
    print(f'Arc bookmark import passed in Setup and Settings. See {report}')


if __name__ == '__main__':
    main()
