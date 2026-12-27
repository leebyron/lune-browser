"""Prevent silent DNS uncloaking loss when either upstream moves."""
import unittest

from scripts.check_ublock_dns import check

CALL = "browser.dns.resolve(hn, [ 'canonical_name' ], details.url, details.requestId)"
API = """static Promise<DNSRecord> resolve(
    DOMString hostname, optional sequence<ResolveFlag> flags,
    optional DOMString requestUrl, optional DOMString requestId);"""
HANDLER = 'params->request_url; params->request_id; GetBlockedRequestInfo('


class UBlockDNSTests(unittest.TestCase):
    def test_compatible(self):
        self.assertEqual(check(CALL, API, HANDLER), 4)

    def test_skew_and_joint_downgrade(self):
        old_call = CALL.replace(', details.requestId', '')
        old_api = API.replace(', optional DOMString requestId', '')
        for call, api in [(CALL, old_api), (old_call, API), (old_call, old_api)]:
            with self.subTest(call=call, api=api), self.assertRaises(ValueError):
                check(call, api, HANDLER)

    def test_missing_request_binding(self):
        for token in ('params->request_url', 'params->request_id', 'GetBlockedRequestInfo('):
            with self.subTest(token=token), self.assertRaises(ValueError):
                check(CALL, API, HANDLER.replace(token, ''))

    def test_call_changed(self):
        for call in ('', CALL + CALL, CALL.replace('details.url', 'null'),
                     CALL.replace('details.requestId', 'null')):
            with self.subTest(call=call), self.assertRaises(ValueError):
                check(call, API, HANDLER)
