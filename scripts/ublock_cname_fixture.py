"""Loopback HTTPS and DNS-over-HTTPS fixture for bundled uBlock.

Only the DNS answer changes between the two enabled runs. No system DNS,
keychain or browser trust settings are modified. The third-party name is
answer data only. All addresses point to the local server.
"""
import base64
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ssl
import struct
import subprocess
import tempfile
import threading


HOSTS = ('shop.example.test', 'allowed.example.test', 'metrics.example.test')


def encode_name(name):
    return b''.join(bytes([len(label)]) + label.encode('ascii')
                    for label in name.split('.')) + b'\0'


def answer(name, kind, data):
    return encode_name(name) + struct.pack('!HHIH', kind, 1, 30, len(data)) + data


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, data, content_type):
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        host = self.headers.get('Host', '').split(':')[0]
        if host not in HOSTS:
            return self.send_error(404)
        if self.path == '/probe.js':
            self.server.requests.append(host)
            self.respond(b'window.test=true;', 'application/javascript')
        else:
            self.respond(b'<!doctype html><body>Control</body>', 'text/html')

    def do_POST(self):
        if self.path != '/dns-query':
            return self.send_error(404)
        # Chromium sends one uncompressed question. Drop EDNS padding and
        # return one A record, optionally preceded by a CNAME.
        packet = self.rfile.read(min(4096, int(self.headers.get('Content-Length', 0))))
        i, labels = 12, []
        while i < len(packet) and 0 < packet[i] <= 63:
            labels.append(packet[i+1:i+1+packet[i]])
            i += 1 + packet[i]
        if i + 5 > len(packet) or packet[i] != 0:
            return self.send_error(400)
        name = b'.'.join(labels).decode('ascii', errors='replace').lower()
        kind = int.from_bytes(packet[i+1:i+3], 'big')
        records = []
        flags = 0x8180 if name in HOSTS else 0x8183
        if name in HOSTS and kind == 1:
            self.server.lookups.add(name)
            if self.server.alias and name == 'metrics.example.test':
                target = 'ad.doubleclick.net'
                records.append(answer(name, 5, encode_name(target)))
                name = target
            records.append(answer(name, 1, bytes([127, 0, 0, 1])))
        header = packet[:2] + struct.pack('!HHHHH', flags, 1, len(records), 0, 0)
        self.respond(header + packet[12:i+5] + b''.join(records), 'application/dns-message')


def openssl(*args, data=None):
    return subprocess.check_output(['/usr/bin/openssl', *args], input=data)


class AliasServer(ThreadingHTTPServer):
    def __init__(self):
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
            cert, key = tmp + '/cert', tmp + '/key'
            openssl('req', '-new', '-newkey', 'rsa:2048', '-nodes', '-x509',
                    '-days', '1', '-subj', '/CN=127.0.0.1', '-keyout', key, '-out', cert)
            pub = openssl('x509', '-in', cert, '-pubkey', '-noout')
            der = openssl('pkey', '-pubin', '-outform', 'DER', data=pub)
            self.spki = base64.b64encode(hashlib.sha256(der).digest()).decode()
            context.load_cert_chain(cert, key)
        super().__init__(('127.0.0.1', 0), Handler)
        self.socket = context.wrap_socket(self.socket, server_side=True)
        self.requests = []
        self.lookups = set()
        self.alias = False
        threading.Thread(target=self.serve_forever, daemon=True).start()
