#!/usr/bin/env python3
"""Smoke-test the built app via its matching ChromeDriver and an isolated profile.

Only loopback and internal pages are loaded. This is not signing, Gatekeeper, or update testing.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import socket
import struct
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, ProxyHandler
from browser_test_profiles import temporary_profile


class Page(BaseHTTPRequestHandler):
    toolbar_inset_fixture = None

    def do_GET(self):
        if self.path == '/no-update.xml':
            data = b'<?xml version="1.0"?><rss version="2.0"><channel><title>Lune smoke updates</title></channel></rss>'
            self.send_response(200)
            self.send_header('Content-Type', 'application/rss+xml')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.toolbar_inset_fixture and self.path.split('?', 1)[0] == '/toolbar-inset':
            data = self.toolbar_inset_fixture
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        write = "localStorage.setItem('lune-smoke', 'persisted');" if self.path == '/write' else ''
        data = ("<!doctype html><title>Lune build smoke</title><body><h1>Lune</h1><script>"
                + write + "document.body.dataset.runtime = 'ok';</script></body>").encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def artwork_hash(data):
    """Ignore PNG EXIF stripped by packaging; retain every image/color chunk."""
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        chunks = [data[:8]]
        offset = 8
        while offset < len(data):
            length = struct.unpack('>I', data[offset:offset + 4])[0]
            end = offset + length + 12
            if end > len(data):
                raise ValueError('Truncated PNG chunk')
            if data[offset + 4:offset + 8] != b'eXIf':
                chunks.append(data[offset:end])
            offset = end
        data = b''.join(chunks)
    return hashlib.sha256(data).hexdigest()


def check_ui(request, path, internal_icons=False, icon_hashes=None):
    """Exercise packaged WebUI and registered defaults in the temporary profile."""
    expected = {
        'helium.browser.layout': 2,
        'helium.browser.vertical_right_aligned': False,
        'helium.browser.vertical_address_bar_in_sidebar': True,
        'helium.browser.zen_mode': True,
        'helium.browser.zen_mode_sidebar_pinned': True,
        'helium.browser.zen_mode_top_chrome_pinned': False,
        'helium.browser.ui_density': 0,
        'helium.browser.rounded_frame_thickness': 4,
        'helium.browser.centered_location_bar': True,
        'helium.browser.minimal_location_bar': True,
        'helium.browser.show_avatar_button': False,
        'helium.browser.mru_tab_cycling': True,
        'helium.browser.bracket_tab_cycling_mru': False,
        'helium.browser.visual_tab_switcher': True,
        'helium.browser.vertical_pinned_tabs_per_row': 4,
        'helium.command_bar.enabled': True,
        'helium.link_peek.hover_enabled': True,
        'helium.link_peek.popover_size': 50,
        'helium.link_peek.page_scale': 50,
        'vertical_tabs.expand_on_hover': True,
    }

    def js(script, asynchronous=False, args=None):
        return request('POST', path + '/execute/' + ('async' if asynchronous else 'sync'),
                       {'script': script, 'args': args or []})

    def wait_for(script):
        for _ in range(60):
            result = js(script)
            if result:
                return result
            time.sleep(0.5)
        diagnostic = js('''return {url: location.href, title: document.title,
            body: document.body?.innerText.slice(0, 2000),
            chromeKeys: Object.keys(window.chrome || {})};''')
        raise RuntimeError('Packaged WebUI did not reach the expected state: '
                           + script + '\n' + json.dumps(diagnostic))

    icons = {}

    def check_icon(name, selector):
        result = js('''
            const selector = arguments[0], done = arguments[arguments.length - 1];
            const find = root => {
              const own = root.querySelector(selector);
              if (own) return own;
              for (const element of root.querySelectorAll('*')) {
                if (element.shadowRoot) {
                  const found = find(element.shadowRoot); if (found) return found;
                }
              }
            };
            const element = find(document);
            if (!element) { done({error: 'Missing image: ' + selector}); return; }
            const image = new Image();
            image.crossOrigin = 'anonymous';
            image.onerror = () => done({error: 'Could not load ' + image.src});
            image.onload = () => done({src: image.src,
                width: image.naturalWidth, height: image.naturalHeight});
            image.src = element.currentSrc || element.src;
        ''', True, [selector])
        if result.get('error'):
            raise RuntimeError(f'{name} image did not load: {result}')
        # Canvas readback intentionally adds fingerprinting noise. Read the
        # resource already loaded by this page through DevTools instead. This
        # also respects WebUI CSP, which forbids fetch() to chrome://theme.
        tree = request('POST', path + '/goog/cdp/execute',
                       {'cmd': 'Page.getResourceTree', 'params': {}})
        resource = request('POST', path + '/goog/cdp/execute', {
            'cmd': 'Page.getResourceContent',
            'params': {'frameId': tree['frameTree']['frame']['id'], 'url': result['src']}})
        data = (base64.b64decode(resource['content']) if resource['base64Encoded']
                else resource['content'].encode())
        result['artwork_sha256'] = artwork_hash(data)
        if (result.get('error') or not icon_hashes or
                result.get('artwork_sha256') != icon_hashes[name].get(str(result.get('width'))) or not result.get('width')):
            raise RuntimeError(f'{name} does not contain the Pelagic Signal Lune artwork: {result}')
        icons[name] = result

    # WebDriver navigation bypasses the omnibox's lune:// alias fixup.
    request('POST', path + '/url', {'url': 'chrome://settings/help'})
    wait_for('return !!window.chrome?.settingsPrivate;')
    prefs = js('''
        const keys = arguments[0], done = arguments[arguments.length - 1];
        Promise.all(keys.map(key => new Promise(resolve => {
          chrome.settingsPrivate.getPref(key, pref => resolve([key, pref?.value]));
        }))).then(entries => done(Object.fromEntries(entries)));
    ''', True, [list(expected)])
    if prefs != expected:
        raise RuntimeError(f'Fresh-profile defaults differ: expected {expected}, got {prefs}')
    # Width and collapsed state are not exposed through settingsPrivate.
    for key, value in {'vertical_tabs.uncollapsed_width': 216,
                       'vertical_tabs.collapsed_state': False}.items():
        request('POST', path + '/url', {'url': 'chrome://prefs-internals/' + key})
        actual = json.loads(js('return document.body.innerText;'))
        if actual != value:
            raise RuntimeError(f'Fresh-profile {key}: expected {value}, got {actual}')
        prefs[key] = actual
    request('POST', path + '/url', {'url': 'chrome://settings/help'})
    wait_for('return !!window.chrome?.settingsPrivate;')
    # Navigation past the services page records consent. Disable services first,
    # only in this disposable profile, so the test cannot opt into remote services.
    disabled = js('''
        const done = arguments[arguments.length - 1];
        chrome.settingsPrivate.setPref('helium.services.enabled', false, '', done);
    ''', True)
    if disabled is not True:
        raise RuntimeError('Could not disable services in the temporary test profile.')
    credit_script = '''
        const find = root => {
          const own = root.querySelector('#upstream-credit');
          if (own) return {
            text: own.textContent.trim(),
            copyright: own.previousElementSibling?.textContent.trim(),
            links: [...own.querySelectorAll('a')].map(link => [link.textContent, link.href]),
          };
          for (const element of root.querySelectorAll('*')) {
            if (element.shadowRoot) { const result = find(element.shadowRoot); if (result) return result; }
          }
          return null;
        };
        return find(document);
    '''
    about = wait_for(credit_script)
    if internal_icons:
        check_icon('about', '#productLogo')
    request('POST', path + '/url', {'url': 'chrome://setup/'})
    onboarding = wait_for("return document.querySelector('.upstream-credit')?.textContent.trim();")
    if (about['text'] != ('Lune is made possible by the Chromium, ungoogled-chromium, '
                          'and Helium open source projects and other open source software.')
            or not re.fullmatch(r'Copyright \d{4} The Lune Authors\. All rights reserved\.',
                                about.get('copyright') or '')
            or about['links'] != [['Chromium', 'https://www.chromium.org/'],
                                  ['ungoogled-chromium',
                                   'https://github.com/ungoogled-software/ungoogled-chromium'],
                                  ['Helium', 'https://helium.computer/'],
                                  ['open source software', 'chrome://credits/']]):
        raise RuntimeError(f'About attribution is incorrect: {about}')
    if onboarding != ('Built on Helium browser and ungoogled-chromium '
                      'with thanks to their authors and contributors.'):
        raise RuntimeError(f'Onboarding attribution is incorrect: {onboarding}')
    if js('return document.title;') != 'Welcome to Lune':
        raise RuntimeError('Incorrect setup tab title')
    wait_for('return !!document.querySelector("#welcome-page:not([inert])");')
    if internal_icons:
        icons['welcome'] = js("return !!document.querySelector('#welcome-page svg');")
        if not icons['welcome']:
            raise RuntimeError('Missing welcome logo')
    js('document.querySelector(".welcome-actions .primary").click();')
    wait_for('return !!document.querySelector("#search-engines-page.visible");')
    engines = wait_for('''
        const cards = [...document.querySelectorAll('#search-engines-page button[aria-pressed]')];
        return cards.length ? cards.map(card => ({
          name: [...(card.querySelector('.engine-name')?.childNodes || [])]
            .filter(node => node.nodeType === Node.TEXT_NODE)
            .map(node => node.textContent).join('').trim(),
          text: card.textContent.trim(), selected: card.getAttribute('aria-pressed')
        })) : null;
    ''')
    if ([engine['name'] for engine in engines[:3]] != ['Startpage', 'Kagi', 'DuckDuckGo']
            or engines[0]['selected'] != 'true'
            or 'paid subscription after the trial' not in engines[1]['text']):
        raise RuntimeError(f'Packaged search recommendations are incorrect: {engines}')
    js('document.querySelector("#setup-buttons button:last-child").click();')
    wait_for('return !!document.querySelector("#privacy-page.visible");')
    privacy_choices = js("""return [...document.querySelectorAll('#privacy-page input')]
        .map(input => [input.id, input.checked]);""")
    expected_privacy_choices = ['ublock.enabled',
                                'clean_tracking_links', 'noise.enabled',
                                'global_privacy_control', 'enable_do_not_track',
                                'block_page_preloading']
    assert privacy_choices == [[key + '-toggle', key != 'block_page_preloading']
                               for key in expected_privacy_choices]
    js('document.querySelector("#setup-buttons button:last-child").click();')
    wait_for('return !!document.querySelector("#services-page.visible");')
    service_disclosure = js('return document.querySelector("#services-page").innerText;')
    assert 'Support website push notifications' in service_disclosure
    service_links = js("""return [...document.querySelectorAll('#services-page .services-intro a')]
        .map(link => [link.textContent.trim(), link.href]);""")
    if service_links:
        assert service_links == [
            ['Helium Services', 'https://github.com/imputnet/helium-services'],
            ['does not collect', 'https://helium.computer/privacy'],
        ], service_links
        assert 'Lune uses Helium Services. Helium does not collect any personal information.' in service_disclosure
    elif 'Enable Chrome extensions proxied through Helium' not in service_disclosure:
        raise RuntimeError('Missing Helium provider disclosure: ' + service_disclosure)
    if ('Update browser automatically' not in service_disclosure or
            'GitHub' not in service_disclosure or
            'Lune services' in service_disclosure):
        raise RuntimeError('Incorrect onboarding provider disclosure: ' + service_disclosure)
    if js("return !!document.querySelector('#services-page .header-icon svg');"):
        raise RuntimeError('Services should not have a heading icon')
    js('document.querySelector("#setup-buttons button:last-child").click();')
    wait_for('return !!document.querySelector("#data-import-page.visible");')
    return {'defaults': prefs, 'about_credit': about, 'onboarding_credit': onboarding,
            'search_engines': engines, 'internal_icons': icons,
            'services_provider_disclosure': service_disclosure, 'native_controls_tested': False}



FIND = '''
const find = (selector, root = document) => {
  const found = root.querySelector(selector);
  if (found) return found;
  for (const element of root.querySelectorAll('*')) {
    if (element.shadowRoot) {
      const nested = find(selector, element.shadowRoot);
      if (nested) return nested;
    }
  }
  return null;
};
'''

def check_settings(request, path):
    """Verify preference controls and flag filtering after a Chromium port."""
    result = {}
    def js(code, args=None, asynchronous=False):
        return request('POST', path + '/execute/' + ('async' if asynchronous else 'sync'),
                       {'script': FIND + code, 'args': args or []})
    def wait(code):
        for _ in range(60):
            value = js(code)
            if value:
                return value
            time.sleep(0.5)
        raise RuntimeError('Settings runtime check timed out: ' + code)
    def pref(key):
        return js('const done = arguments[arguments.length-1]; chrome.settingsPrivate.getPref(arguments[0], p => done(p.value));', [key], True)
    def set_pref(key, value):
        if js('const done = arguments[arguments.length-1]; chrome.settingsPrivate.setPref(arguments[0], arguments[1], "", done);', [key, value], True) is not True:
            raise RuntimeError('Failed to set test preference ' + key)

    # Shared Settings rules must not flatten Lune's nested suggestion rows.
    request('POST', path + '/url', {'url': 'chrome://settings/search'})
    insets = wait('''
        const rows = ['History', 'Bookmarks'].map(
            kind => find('#localSuggestions' + kind + 'Toggle'));
        if (!rows.every(el => el?.getClientRects().length)) return null;
        return rows.map(el => getComputedStyle(el).paddingInlineStart);
    ''')
    assert insets == ['40px', '40px'], insets
    result['local_suggestion_insets'] = insets
    for unavailable in ('containers', 'privateSync'):
        request('POST', path + '/url', {'url': 'chrome://settings/' + unavailable})
        wait('return location.pathname === "/" && !!find("settings-ui");')
    result['dormant_routes_redirected'] = True

    request('POST', path + '/url', {'url': 'chrome://settings/appearance'})
    minimal = 'find("#minimalLocationBar")'
    wait(f'return {minimal}?.checked === true && {minimal}.getClientRects().length > 0;')
    assert js(f'return {minimal}.pref.key;') == 'helium.browser.minimal_location_bar'
    js(f'{minimal}.click();')
    wait(f'return {minimal}?.checked === false;')
    assert pref('helium.browser.minimal_location_bar') is False
    set_pref('helium.browser.minimal_location_bar', True)
    wait(f'return {minimal}?.checked === true;')
    result['minimal_location_bar'] = {'default_on': True, 'opt_out': True}

    sidebar = 'find("#sidebarToolbar")'
    toolbar = 'find("#showToolbar")'
    key = 'helium.browser.sidebar_toolbar'
    wait(f'return {sidebar}?.pref?.key === "{key}" && {sidebar}.getClientRects().length > 0;')
    assert pref(key) is False and js(f'return {sidebar}.checked;') is False
    wait(f'return {toolbar}?.getSelectedValue() && {toolbar}.getClientRects().length > 0;')
    assert js(f'return {sidebar}.getBoundingClientRect().bottom <= {toolbar}.getBoundingClientRect().top;')
    mode = js(f'return {toolbar}.getSelectedValue();')
    js(f'{sidebar}.click();')
    wait(f'return {sidebar}?.checked === true && !{toolbar}?.getClientRects().length;')
    assert pref(key) is True
    js(f'{sidebar}.click();')
    wait(f'return {sidebar}?.checked === false && {toolbar}?.getClientRects().length > 0;')
    assert pref(key) is False
    assert js(f'return {toolbar}.getSelectedValue();') == mode
    result['sidebar_toolbar'] = {'default_off': True, 'opt_in': True, 'restored': True,
                                 'show_toolbar_hidden_when_enabled': True, 'restored_mode': mode}

    hover = """find('settings-toggle-button[pref-key="helium.link_peek.hover_enabled"]')"""
    wait(f'return {hover}?.checked === true;')
    assert js("""return !find('[pref-key="helium.link_peek.enabled"]');""")
    assert js(f'return {hover}.label;') == 'Preview links on hover'
    assert js(f'return {hover}.subLabel;') == (
        'Hover over links that open in a new tab. Hold Shift for other links.')
    js(f'{hover}.click();')
    wait(f'return {hover}?.checked === false;')
    assert pref('helium.link_peek.hover_enabled') is False
    set_pref('helium.link_peek.hover_enabled', True)
    wait(f'return {hover}?.checked === true;')
    result['hover_link_peek'] = {'default_on': True, 'opt_out': True, 'legacy_toggle_absent': True}

    request('POST', path + '/url', {'url': 'chrome://settings/privacy/noise'})
    wait('return find("#noiseToggle")?.pref !== undefined;')
    before = pref('helium.noise.enabled')
    js('find("#noiseToggle").click();')
    wait('return find("#noiseToggle")?.checked === ' + str(not before).lower() + ';')
    assert pref('helium.noise.enabled') == (not before), 'Noise toggle did not persist'
    set_pref('helium.noise.enabled', before)
    wait('return find("#noiseToggle")?.checked === ' + str(before).lower() + ';')

    request('POST', path + '/url', {'url': 'chrome://settings/privacy/services'})
    wait('return find("#heliumOriginOverride") !== null;')
    provider = js("return find('#servicesToggleButton')?.subLabel;")
    assert provider and 'anonymous web services' in provider and 'browser updates' not in provider.lower(), provider
    assert js("return find('#heliumOriginOverride')?.placeholder;") == 'https://services.helium.imput.net'
    result['service_provider'] = {'host': 'Helium', 'browser_updates': 'Lune', 'disclosure': provider.strip()}
    assert pref('helium.services.enabled') is False, 'Test must keep remote services disabled'
    set_pref('helium.services.user_consented', False)
    wait('return find("#onboarding-notice")?.getClientRects().length > 0;')
    set_pref('helium.services.user_consented', True)
    wait('return find("#servicesToggleButton")?.pref?.value === false;')
    wait('return find("#servicesCollapse")?.opened === false;')
    wait('const updates=find("#servicesUpdatesToggleButton"); return updates && updates.disabled && updates.getClientRects().length === 0;')
    assert js('return find("settings-helium-services-page").shadowRoot.querySelector("#updatesToggleButton") === null;')
    controls = js('''return ["servicesToggleButton", "extProxyToggleButton", "bangToggleButton", "servicesUpdatesToggleButton", "filterlistToggleButton", "connectivityCheckToggleButton", "webPushToggleButton"].map(id => {
      const el = find("#" + id); return {id, key: el?.pref?.key, checked: el?.checked};
    });''')
    assert js('return find("#webPushToggleButton").label;') == 'Support website push notifications'
    assert all(control.get('key', '').startswith('helium.services.') for control in controls), controls
    origin = pref('helium.services.origin_override')
    js('const input = find("#heliumOriginOverride"); input.value="https://smoke.invalid/a"; input.dispatchEvent(new Event("change", {bubbles:true, composed:true}));')
    wait('return find("#heliumOriginOverride")?.value === "https://smoke.invalid";')
    assert pref('helium.services.origin_override') == 'https://smoke.invalid', 'Origin did not persist'
    set_pref('helium.services.origin_override', origin)
    wait('return find("#heliumOriginOverride")?.value === ' + json.dumps(origin) + ';')
    request('POST', path + '/url', {'url': 'chrome://settings/privacy'})
    wait('const updates=find("#updatesToggleButton"); return updates?.getClientRects().length > 0 && !updates.disabled;')
    assert js('return find("#updatesToggleButton").pref.key;') == 'helium.services.browser_updates'
    services_entry = js('const row=find("#heliumServicesLinkRow"); return {icon:row.startIcon, description:row.subLabel};')
    assert services_entry == {'icon': 'helium-services:logo',
        'description': 'Manage what Helium services are allowed in your browser'}, services_entry
    privacy_rows = js('const page=find("settings-privacy-page"); return [...page.shadowRoot.querySelectorAll("cr-link-row, settings-toggle-button")].filter(el=>el.getClientRects().length).map(el=>el.id);')
    assert privacy_rows[-2:] == ['updatesToggleButton', 'blockPreloading'], privacy_rows
    assert js('return find("#blockPreloading").subLabel;') == (
        'Sites see fewer requests before you visit, but pages may load more slowly.')
    wait('const el=find("#blockPreloading"); return !el.controlDisabled() && !el.checked && el.pref.value === 0;')
    for expected in (2, 0):
        js('find("#blockPreloading").click();')
        wait('return find("#blockPreloading")?.pref?.value === ' + str(expected) + ';')
        assert pref('net.network_prediction_options') == expected
    result['settings_port'] = {'noise_toggle_persisted_and_observed': True, 'consent_observed': True,
        'services_remained_disabled': True, 'service_controls': controls,
        'browser_update_control_on_privacy_root': True, 'services_entry': services_entry,
        'origin_normalized_persisted_and_observed': True}
    request('POST', path + '/url', {'url': 'chrome://flags/'})
    flag_names = wait("const d=document.querySelector('flags-app')?.data; return d?.supportedFeatures?.length ? [...d.supportedFeatures,...d.unsupportedFeatures].map(f=>f.internal_name) : null;")
    excluded = {'webui-omnibox-popup', 'webui-toolbar', 'vertical-tabs-expand-on-hover'}
    assert not (excluded & set(flag_names)), 'Excluded flags leaked into runtime list'
    result['flags_initialization'] = {'feature_count': len(flag_names), 'sample_exclusions_verified': sorted(excluded)}
    return result


def check_appearance(request, path):
    """Switch the real browser preference and inspect packaged color tokens."""
    def js(script, args=None):
        return request('POST', path + '/execute/sync', {'script': script, 'args': args or []})

    results = {}
    for mode, value, ground, text in (
            ('light', 1, '#e7ede3ff', '#234550ff'),
            ('dark', 2, '#10354fff', '#dde7eaff')):
        request('POST', path + '/url', {'url': 'chrome://settings/appearance'})
        for _ in range(60):
            if js(FIND + 'return !!find("settings-appearance-page")?.colorSchemeModeBrowserProxy_;'):
                break
            time.sleep(.25)
        else:
            raise RuntimeError('Appearance settings did not load')
        js(FIND + 'find("settings-appearance-page").colorSchemeModeBrowserProxy_.handler.setColorSchemeMode(arguments[0]);', [value])
        for _ in range(60):
            colors = js('''const s = getComputedStyle(document.documentElement);
                return {ground:s.getPropertyValue('--color-sys-base').trim(),
                        text:s.getPropertyValue('--color-sys-on-surface').trim(),
                        dark:matchMedia('(prefers-color-scheme:dark)').matches};''')
            if colors['ground'] == ground and colors['text'] == text:
                break
            time.sleep(.25)
        else:
            raise RuntimeError(f'{mode} browser palette mismatch: {colors}')
        request('POST', path + '/url', {'url': 'chrome://setup/'})
        for _ in range(60):
            onboarding = js('''const s=getComputedStyle(document.documentElement);
                return {ground:s.getPropertyValue('--bg-gradient-start').trim(),
                        text:s.getPropertyValue('--primary').trim(),
                        dark:matchMedia('(prefers-color-scheme:dark)').matches};''')
            if onboarding['ground']:
                break
            time.sleep(.25)
        expected_ground = '#10354F' if mode == 'dark' else '#E7EDE3'
        expected_text = '#DDE7EA' if mode == 'dark' else '#234550'
        if (onboarding['ground'].upper() != expected_ground
                or onboarding['text'].upper() != expected_text
                or onboarding['dark'] != (mode == 'dark')):
            raise RuntimeError(f'{mode} onboarding palette mismatch: {onboarding}')
        results[mode] = {'settings': colors, 'onboarding': onboarding}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build_output', type=Path)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--ui', action='store_true', help='Verify packaged UI strings and new-profile defaults.')
    parser.add_argument('--settings', action='store_true',
                        help='Verify settings bindings and flag filtering; requires --ui.')
    parser.add_argument('--services', action='store_true',
                        help='Opt into live Helium services only in the disposable test profile; requires --settings.')
    parser.add_argument('--headed', action='store_true', help='Show the isolated browser window.')
    parser.add_argument('--toolbar-inset', action='store_true',
                        help='Exercise live toolbar modes, page zoom, viewport geometry and input.')
    parser.add_argument('--device-scale-factor', type=int, choices=(1, 2),
                        help='Force the display scale for the toolbar inset check.')
    parser.add_argument('--appearance', action='store_true',
                        help='Verify light/dark browser and onboarding palettes; requires --ui.')
    parser.add_argument('--internal-icons', action='store_true',
                        help='Require complete Lune branding, including packaged WebUI and helper icons.')
    parser.add_argument('--arch', choices=('arm64', 'x86_64'), default='arm64',
                        help='Expected app architecture.')
    parser.add_argument('--platform-commit',
                        help='Reviewed macOS component commit supplying expected artwork; defaults to the lock.')
    parser.add_argument('--chromium-version',
                        help='Expected Chromium version; defaults to the current build lock.')
    args = parser.parse_args()
    if args.services and not args.settings:
        parser.error('--services requires --settings')
    if (args.internal_icons or args.settings or args.appearance) and not args.ui:
        parser.error('--internal-icons, --settings and --appearance require --ui')
    if args.device_scale_factor and not args.toolbar_inset:
        parser.error('--device-scale-factor requires --toolbar-inset')
    root = Path(__file__).resolve().parents[1]
    lock = json.loads((root / 'manifests/browser.lock.json').read_text())
    expected_version = args.chromium_version or lock['chromium_version']
    output = args.build_output.resolve()
    app = output / 'Lune.app'
    with (app / 'Contents/Info.plist').open('rb') as f:
        info = plistlib.load(f)
    if info['CFBundleIdentifier'] != 'computer.lune.browser':
        raise RuntimeError('Unexpected bundle identity.')
    binary = app / 'Contents/MacOS' / info['CFBundleExecutable']
    architecture = subprocess.check_output(['/usr/bin/lipo', '-archs', binary], text=True).strip()
    if architecture != args.arch:
        raise RuntimeError(f'Expected {args.arch} app, got {architecture}.')
    driver = output / 'chromedriver'
    version = subprocess.check_output([driver, '--version'], text=True).strip()
    if not version.startswith(f'ChromeDriver {expected_version} '):
        raise RuntimeError(f'Expected Chromium {expected_version} driver, got {version}.')
    handler = Page
    if args.toolbar_inset:
        from toolbar_inset_check import check_toolbar_inset

        class ToolbarInsetPage(Page):
            toolbar_inset_fixture = (root / 'scripts/fixtures/toolbar-inset.html').read_bytes()

        handler = ToolbarInsetPage
    server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}'
    opener = build_opener(ProxyHandler({}))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    log = args.report.with_suffix('.chromedriver.log')

    def request(method, path, body=None):
        req = Request(base + path, method=method,
                      data=None if body is None else json.dumps(body).encode(),
                      headers={'Content-Type': 'application/json'})
        try:
            with opener.open(req, timeout=60) as response:
                value = json.load(response)['value']
        except HTTPError as error:
            raise RuntimeError(error.read().decode('utf-8', errors='replace')) from error
        if isinstance(value, dict) and 'error' in value:
            raise RuntimeError(value)
        return value

    report = {'bundle_id': info['CFBundleIdentifier'], 'architecture': architecture,
              'test_host_architecture': platform.machine(),
              'chromium_version': expected_version,
              'executable_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
              'framework_sha256': hashlib.sha256((app / 'Contents/Frameworks/Lune Framework.framework/Lune Framework').read_bytes()).hexdigest(),
              'driver_version': version, 'app_version': info['CFBundleShortVersionString'],
              'checks': [], 'mode': 'headed' if args.headed else 'headless', 'release_validated': False}
    icon_hashes = {}
    if args.ui:
        component = args.platform_commit or lock['components']['macos']['commit']
        component = subprocess.check_output(['git', 'rev-parse', component + '^{commit}'],
                                            cwd=root, text=True).strip()
        report['artwork_component_commit'] = component
        expected_icon = subprocess.check_output(['git', 'show', component + ':resources/assets/app.icns'], cwd=root)
        actual_icon = (app / 'Contents/Resources/app.icns').read_bytes()
        if actual_icon != expected_icon or 'CFBundleIconName' in info:
            raise RuntimeError('App icon does not match the pinned Lune artwork or is overridden by an asset catalog.')
        report['icon_sha256'] = hashlib.sha256(actual_icon).hexdigest()
        if args.appearance:
            report['appearance_icons'] = {}
            for mode in ('light', 'dark'):
                name = f'app-{mode}.icns'
                expected = subprocess.check_output(['git', 'show', component + ':resources/assets/' + name], cwd=root)
                actual = (app / 'Contents/Resources' / name).read_bytes()
                if expected != actual:
                    raise RuntimeError(f'Packaged {mode} icon differs from the input')
                report['appearance_icons'][mode] = hashlib.sha256(actual).hexdigest()
        if args.internal_icons:
            assets = {'about': {32: 'product_logo_32.png', 64: 'product_logo_64.png'},
                      'welcome': {1024: 'product_logo.svg'}}
            for name, sizes in assets.items():
                icon_hashes[name] = {}
                for size, asset in sizes.items():
                    data = subprocess.check_output(['git', 'show', component + ':resources/lune/' + asset], cwd=root)
                    icon_hashes[name][str(size)] = artwork_hash(data)
            catalogs = list(app.rglob('Assets.car'))
            if catalogs:
                raise RuntimeError(f'Unexpected icon catalogs in Lune bundle: {catalogs}')
            report['icon_bundles'] = []
            for plist in app.rglob('Info.plist'):
                bundle_info = plistlib.loads(plist.read_bytes())
                if 'CFBundleIconName' in bundle_info:
                    raise RuntimeError(f'Asset catalog overrides Lune icon: {plist}')
                if bundle_info.get('CFBundleIconFile') == 'app.icns':
                    if (plist.parent / 'Resources/app.icns').read_bytes() != expected_icon:
                        raise RuntimeError(f'Helper icon differs from Lune: {plist}')
                    report['icon_bundles'].append(str(plist.relative_to(app)))
    try:
        with temporary_profile(prefix='lune-smoke-profile-') as profile, log.open('w') as logfile:
            env = {key: os.environ[key] for key in
                   ('HOME', 'USER', 'LOGNAME', 'PATH', 'TMPDIR', 'LC_ALL', 'DEVELOPER_DIR')
                   if key in os.environ}
            process = subprocess.Popen([driver, f'--port={port}', '--allowed-ips=127.0.0.1'],
                                       stdout=logfile, stderr=subprocess.STDOUT, env=env)
            session = None
            try:
                for _ in range(60):
                    if process.poll() is not None:
                        raise RuntimeError(f'ChromeDriver exited; see {log}')
                    try:
                        if request('GET', '/status').get('ready'):
                            break
                    except (URLError, ConnectionError):
                        pass
                    time.sleep(0.5)
                else:
                    raise RuntimeError('ChromeDriver did not become ready.')
                for phase in ('write', 'read'):
                    created = request('POST', '/session', {'capabilities': {'alwaysMatch': {
                        **({'goog:loggingPrefs': {'performance': 'ALL'}} if args.services else {}),
                        'goog:chromeOptions': {'binary': str(binary), 'args': [
                            *([] if args.headed else ['--headless=new']),
                            *(['--window-size=1100,800'] if args.toolbar_inset else []),
                            *([f'--force-device-scale-factor={args.device_scale_factor}']
                              if args.device_scale_factor else []),
                            '--no-first-run', '--no-default-browser-check',
                            # Sparkle uses native networking outside Chromium's
                            # host-resolver rules. Never update a smoke-test app.
                            f'--custom-update-server-url=http://127.0.0.1:{server.server_port}/no-update.xml',
                            *(['--host-resolver-rules=MAP pagead2.googlesyndication.com 127.0.0.1'] if args.services else [
                              '--disable-background-networking',
                              '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1']),
                            f'--user-data-dir={profile}']}}}})
                    session = created['sessionId']
                    path = '/session/' + session
                    actual_version = created['capabilities'].get('browserVersion')
                    if actual_version != expected_version:
                        raise RuntimeError(f'Expected Chromium {expected_version} browser, got {actual_version}.')
                    request('POST', path + '/url', {'url': f'http://127.0.0.1:{server.server_port}/{phase}'})
                    # A first-run component can open New Tab during startup.
                    # Require our fixture to become the active page before reading it.
                    for attempt in range(30):
                        if request('GET', path + '/title') == 'Lune build smoke':
                            break
                        time.sleep(0.5)
                        if attempt % 4 == 3:
                            request('POST', path + '/url', {'url': f'http://127.0.0.1:{server.server_port}/{phase}'})
                    title = request('GET', path + '/title')
                    result = request('POST', path + '/execute/sync', {
                        'script': "return {runtime:document.body.dataset.runtime,stored:localStorage.getItem('lune-smoke')};", 'args': []})
                    if title != 'Lune build smoke' or result != {'runtime': 'ok', 'stored': 'persisted'}:
                        raise RuntimeError(f'Browser smoke failed in {phase}: {title!r}, {result!r}')
                    report['checks'].append({'phase': phase, 'title': title, **result})
                    if args.ui and phase == 'write':
                        report['ui'] = check_ui(request, path, args.internal_icons, icon_hashes)
                        if args.settings:
                            report['ui'].update(check_settings(request, path))
                        if args.appearance:
                            report['appearance'] = check_appearance(request, path)
                        if args.services:
                            from release.check_services import check_services
                            report['services'] = check_services(request, path, f'http://127.0.0.1:{server.server_port}/write')
                    if args.toolbar_inset:
                        check_toolbar_inset(
                            request, path, f'http://127.0.0.1:{server.server_port}/toolbar-inset',
                            FIND, report.setdefault('toolbar_inset', {}),
                            phase, args.device_scale_factor)
                    request('DELETE', path)
                    session = None
                if hashlib.sha256((app / 'Contents/Frameworks/Lune Framework.framework/Lune Framework').read_bytes()).hexdigest() != report['framework_sha256']:
                    raise RuntimeError('App framework changed during smoke testing.')
                report['update_feed_isolated'] = True
                report['framework_unchanged'] = True
                report['passed'] = True
            finally:
                if session:
                    try:
                        request('DELETE', '/session/' + session)
                    except Exception:
                        pass
                process.terminate()
                try:
                    process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
    except Exception as error:
        report.update(passed=False, error=str(error))
        args.report.write_text(json.dumps(report, indent=2) + '\n')
        raise
    finally:
        server.shutdown()
        server.server_close()
    args.report.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
