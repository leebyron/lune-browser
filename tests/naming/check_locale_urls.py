#!/usr/bin/env python3
"""Compare rebuilt macOS locale packs with the pre-fix baseline."""
import argparse
from pathlib import Path
import re
import sys


MESSAGES = {
    'IDS_DEVICE_AUTO_REFRESH',
    'IDS_DEVICE_SELECT_TYPES',
    'IDS_ERRORPAGES_SUGGESTION_VIEW_POLICIES_BODY',
    'IDS_INCOGNITO_NAVIGATION_INSTRUCTIONS_STEP_1',
    'IDS_INTERNAL_DEBUG_PAGES_DISABLED_BODY',
    'IDS_LOCAL_TEST_POLICIES_ENABLED',
    'IDS_NEW_ISOLATED_TAB_ACTIVITY_MONITORING_CONTENT',
    'IDS_NEW_ISOLATED_TAB_EXTENSIONS_CONTENT',
    'IDS_PASSWORD_MANAGER_UI_MOVE_PASSWORDS_TO_ACCOUNT',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='prepared Chromium source')
    parser.add_argument('baseline', type=Path, help='pre-fix framework Resources directory')
    parser.add_argument('rebuilt', type=Path, help='rebuilt gen/repack/locales directory')
    args = parser.parse_args()
    sys.path.insert(0, str(args.source / 'tools/grit'))
    from grit.format.data_pack import ReadDataPack

    names = {}
    for line in (args.rebuilt / 'en.pak.info').read_text().splitlines():
        name, number, _ = line.split(',', 2)
        if name in MESSAGES:
            names[int(number)] = name
    if set(names.values()) != MESSAGES:
        raise ValueError('Expected all nine internal URL resources in the GRIT index')

    locales = {p.parent.stem: p for p in args.baseline.glob('*.lproj/locale.pak')}
    if not locales or set(locales) != {p.stem for p in args.rebuilt.glob('*.pak')}:
        raise ValueError('Baseline and rebuilt locale inventories differ')
    verified = 0
    for locale, old in locales.items():
        original = ReadDataPack(old).resources
        updated = ReadDataPack(args.rebuilt / (locale + '.pak')).resources
        if original.keys() != updated.keys():
            raise ValueError(f'{locale}: resource inventory changed')
        matched = set()
        for number, payload in original.items():
            expected = payload
            if b'helium://' in payload:
                matched.add(names[number])
                expected = re.sub(rb"""(href=["'])helium://""", rb'\1chrome://', payload)
                expected = expected.replace(b'helium://', b'lune://')
            if updated[number] != expected:
                raise ValueError(f'{locale}: unexpected payload for {names.get(number, number)}')

        expected_messages = set() if locale.endswith(('_FEMININE', '_MASCULINE', '_NEUTER')) else MESSAGES
        if matched != expected_messages:
            raise ValueError(f'{locale}: incomplete translation coverage: {matched}')
        verified += len(matched)
    print(f'{len(locales)} packs matched, {verified} localized URL strings verified.')


if __name__ == '__main__':
    main()
