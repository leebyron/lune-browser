#!/usr/bin/env python3
"""Localize internal URLs after product names and their translation IDs have settled."""
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).parent / 'helium-chromium' / 'utils'))
import name_substitution as names
import name_substitution_utils as util

# GRIT stores escaped anchor markup and the visible address as message text.
url = re.compile(r"""(\bhref\s*=\s*["'])?\bhelium://""")
util.REPLACEMENT_REGEXES = [
    (url, lambda match: match[1] + 'chrome://' if match[1] else 'lune://'),
]

_replace_grit_tree = util.replace_grit_tree
_replace_xtb_translation = util.replace_xtb_translation


def replace_grit_tree(text):
    if 'helium://' not in text:
        return text, {}
    result, fingerprints = _replace_grit_tree(text)
    if not fingerprints and text.count('helium://') != result.count('helium://'):
        # Edits confined to placeholder bodies keep the same message ID. The
        # upstream writer still needs a nonempty map to save the changed file.
        fingerprints['placeholder-only'] = 'placeholder-only'
    return result, fingerprints


def replace_xtb_translation(message, fingerprints):
    if _replace_xtb_translation(message, fingerprints):
        return True
    old_id = message.get('id')
    if old_id in fingerprints:
        # A translation may describe the page without spelling out its URL.
        message.set('id', fingerprints[old_id])
        return True
    return False


util.replace_grit_tree = replace_grit_tree
util.replace_xtb_translation = replace_xtb_translation

if __name__ == '__main__':
    names.do_substitution(Path(sys.argv[1]), None, min(os.cpu_count() or 1, 8), False)
