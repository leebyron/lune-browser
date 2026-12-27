"""Check the prepared uBlock call against Lune's prepared DNS extension API."""
import argparse
import re
from pathlib import Path


def check(script, schema, implementation):
    calls = re.findall(r'\bbrowser\.dns\.resolve\s*\(([^()]*)\)', script)
    if len(calls) != 1:
        raise ValueError('Review changed uBlock DNS call sites')
    args = [x.strip() for x in calls[0].split(',')]
    if args[:3] != ['hn', "[ 'canonical_name' ]", 'details.url'] or len(args) != 4:
        raise ValueError('Unrecognized DNS call or missing proxy URL')
    if args[3] != 'details.requestId':
        raise ValueError('Unexpected DNS request ID')
    signatures = re.findall(r'static\s+Promise<DNSRecord>\s+resolve\s*\(([^()]*)\)', schema)
    if len(signatures) != 1:
        raise ValueError('Review changed DNS API declaration')
    params = [' '.join(s.split()) for s in signatures[0].split(',')]
    expected = ['DOMString hostname', 'optional sequence<ResolveFlag> flags',
                'optional DOMString requestUrl', 'optional DOMString requestId']
    if params != expected:
        raise ValueError(f'uBlock sends {len(args)} arguments but browser declares {params}')
    if 'params->request_url' not in implementation:
        raise ValueError('Missing browser request URL handling')
    if not all(token in implementation for token in
               ('params->request_id', 'GetBlockedRequestInfo(')):
        raise ValueError('Missing browser request ID handling')
    return len(args)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    root = parser.parse_args().source
    count = check(*[(root / name).read_text() for name in (
        'third_party/ublock/js/vapi-background-ext.js',
        'extensions/common/api/dns.webidl',
        'extensions/browser/api/dns/dns_api.cc')])
    print(f'Compatible DNS call and declaration ({count} arguments)')
