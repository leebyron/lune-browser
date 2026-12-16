#!/usr/bin/env python3
"""Check local site storage, service workers and discarded tabs across a Lune upgrade."""
import argparse
import importlib.util
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from browser_test_profiles import temporary_profile

spec = importlib.util.spec_from_file_location(
    'groups', Path(__file__).with_name('check-shared-pinned-groups.py'))
groups = importlib.util.module_from_spec(spec)
spec.loader.exec_module(groups)
wait = groups.native_tabs.wait_for


class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/worker.js':
            data = b"self.addEventListener('activate', e => e.waitUntil(clients.claim()))"
            mime = 'text/javascript'
        elif self.path == '/account':
            data = b'<!doctype html><title>Fixture account</title>'
            mime = 'text/html'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)


def exercise(test, url, seed):
    cdp = test.cdp
    version = cdp.send('Browser.getVersion')['product']
    if seed:
        test.js('chrome.tabs.create({active:true,url:' + json.dumps(url) + '})')
    def loaded():
        return next((t for t in test.tabs() if t.get('url') == url and
                     t['status'] == 'complete' and not t['discarded']), None)

    tab = wait(loaded, 'selected account tab at startup', 30)
    if not tab['active']:
        # The launch helper opens its controls in front of the restored tab.
        test.js(f"chrome.tabs.update({tab['id']}, {{active:true}})")

    def page():
        target = wait(lambda: next((t['targetId'] for t in
            cdp.send('Target.getTargets')['targetInfos']
            if t['type'] == 'page' and t['url'] == url), None), 'account page')
        return cdp.attach(target)

    session = page()
    if seed:
        cdp.evaluate(session, """(async () => {
          document.cookie = 'account=fixture; Max-Age=3600; SameSite=Strict; Path=/';
          localStorage.account = 'fixture';
          await (await caches.open('fixture')).put('/cached', new Response('persisted'));
          await navigator.serviceWorker.register('/worker.js');
          await navigator.serviceWorker.ready;
        })()""")
    wait(lambda: cdp.evaluate(session, '!!navigator.serviceWorker.controller'), 'worker control')
    result = cdp.evaluate(session, """(async () => [
      document.cookie, localStorage.account,
      await (await caches.match('/cached')).text(),
      (await navigator.serviceWorker.getRegistration())?.active?.state
    ])()""")
    if result != ['account=fixture', 'fixture', 'persisted', 'activated']:
        raise RuntimeError(result)
    cdp.send('Target.detachFromTarget', {'sessionId': session})
    if not seed:
        other = test.js("chrome.tabs.create({active:true,url:'about:blank'})")
        ident = tab['id']
        ident = test.js(f'chrome.tabs.discard({ident})')['id']
        wait(lambda: test.js(f'chrome.tabs.get({ident})')['discarded'], 'discard')
        test.js(f'chrome.tabs.update({ident}, {{active:true}})')
        wait(loaded, 'discarded tab reload')
        session = page()
        if not cdp.evaluate(session, "document.wasDiscarded && localStorage.account === 'fixture'"):
            raise RuntimeError('Expected a reloaded discarded account tab')
        test.js(f"chrome.tabs.remove({other['id']})")
    return version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--baseline-version', required=True)
    parser.add_argument('--candidate-version', required=True)
    parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    args.report.parent.mkdir(parents=True, exist_ok=True)
    versions = {}
    with temporary_profile() as root, ThreadingHTTPServer(('127.0.0.1', 0), Site) as server:
        profile = Path(root)
        (profile / 'Default').mkdir()
        (profile / 'Default/Preferences').write_text(json.dumps({'helium': {
            'completed_onboarding': True, 'services': {'enabled': False, 'browser_updates': False}}}))
        ext, controller = groups.native_tabs.install_fixture(profile)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for label, binary in [('baseline', args.baseline), ('candidate', args.candidate)]:
                with groups.launch(binary.resolve(), profile, ext, controller,
                                   args.report.with_suffix('.' + label + '.log')) as test:
                    versions[label] = exercise(test, f'http://127.0.0.1:{server.server_port}/account',
                                               label == 'baseline')
        finally:
            server.shutdown()
    if versions != {'baseline': 'Chrome/' + args.baseline_version,
                    'candidate': 'Chrome/' + args.candidate_version}:
        raise RuntimeError(f'Browser version mismatch: {versions}')
    args.report.write_text(json.dumps(versions, indent=2) + '\n')


if __name__ == '__main__':
    main()
