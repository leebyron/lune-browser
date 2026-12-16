#!/usr/bin/env python3
"""Run two-tab video PiP handoff and graphics checks in a disposable browser."""
import argparse
import importlib.util
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading

from browser_test_profiles import temporary_profile

spec = importlib.util.spec_from_file_location(
    'groups', Path(__file__).with_name('check-shared-pinned-groups.py'))
groups = importlib.util.module_from_spec(spec)
spec.loader.exec_module(groups)
wait = groups.native_tabs.wait_for


class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/sample.pdf':
            data, mime = self.server.pdf, 'application/pdf'
        else:
            data, mime = b"""<!doctype html><title>Playback</title>
              <video muted playsinline width="480" height="270"></video><script>
              const c = document.createElement('canvas');
              c.width=480; c.height=270;
              const pen=c.getContext('2d');
              const media=document.querySelector('video');
              setInterval(() => {
                pen.fillStyle='#288457'; pen.fillRect(0,0,480,270);
                pen.fillStyle='white'; pen.fillText(String(performance.now()), 32,50);
              }, 40);
              media.srcObject=c.captureStream(25);
              media.play();
              </script>""", 'text/html'
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def check(test, base):
    cdp = test.cdp

    def open_page(path):
        tid = cdp.send('Target.createTarget', {'url': base + path})['targetId']
        session = cdp.attach(tid)
        wait(lambda: cdp.evaluate(session, "document.readyState === 'complete' && location.href === "
                                   + json.dumps(base + path)), path)
        return tid, session

    def enter(path):
        tid, session = open_page(path)
        wait(lambda: cdp.evaluate(session, 'media.currentTime > 0.25 && !document.hidden'), path)
        result = cdp.send('Runtime.evaluate', dict(
            expression='media.requestPictureInPicture().then(w => w.width > 0 && w.height > 0)',
            awaitPromise=True, userGesture=True, returnByValue=True), session)
        if not result['result'].get('value'):
            raise RuntimeError(result)
        return tid, session

    first, a = enter('/first')
    second, b = enter('/second')
    wait(lambda: cdp.evaluate(a, '!document.pictureInPictureElement'), 'old PiP release')
    cdp.send('Target.closeTarget', {'targetId': first})
    wait(lambda: not any(t['targetId'] == first for t in
                         cdp.send('Target.getTargets')['targetInfos']), 'first tab close')
    start = cdp.evaluate(b, 'media.currentTime')
    wait(lambda: cdp.evaluate(b, f'media.currentTime > {start + 1} && '
                              'document.pictureInPictureElement === media'), 'second PiP playback')
    cdp.evaluate(b, 'document.exitPictureInPicture().then(() => true)')
    graphics = cdp.evaluate(b, """(async () => {
      const canvas=pen.measureText('Lune').width>0 && c.toDataURL().startsWith('data:image/png');
      const gl=document.createElement('canvas').getContext('webgl2');
      if (gl) { gl.clearColor(0,1,0,1); gl.clear(gl.COLOR_BUFFER_BIT); }
      const adapter=await navigator.gpu?.requestAdapter();
      if (adapter) {
        const device=await adapter.requestDevice();
        device.queue.submit([device.createCommandEncoder().finish()]);
        await device.queue.onSubmittedWorkDone();
        device.destroy();
      }
      return {canvas,webgl2:!!gl && gl.getError()===0,webgpu:!!adapter};
    })()""")
    _, pdf = open_page('/sample.pdf')
    wait(lambda: cdp.evaluate(pdf, 'document.contentType === "application/pdf"'), 'PDF response')
    wait(lambda: any(t['url'].startswith('chrome-extension://mhjfbmdgcfjbbpaeojofohoefgiehjai/')
                     for t in cdp.send('Target.getTargets')['targetInfos']), 'PDF viewer')
    return dict(version=cdp.send('Browser.getVersion')['product'], pip_handoff=True,
                pdf_embed=True, **graphics)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    with temporary_profile() as root, ThreadingHTTPServer(('127.0.0.1', 0), Site) as server:
        profile = Path(root)
        (profile / 'Default').mkdir()
        (profile / 'Default/Preferences').write_text(json.dumps({'helium': {
            'completed_onboarding': True, 'services': {'enabled': False, 'browser_updates': False}}}))
        ext, url = groups.native_tabs.install_fixture(profile)
        server.pdf = args.pdf.read_bytes()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with groups.launch(args.binary.resolve(), profile, ext, url,
                               args.report.with_suffix('.log')) as test:
                result = check(test, f'http://127.0.0.1:{server.server_port}')
        finally:
            server.shutdown()
    args.report.write_text(json.dumps(result, indent=2) + '\n')
    if not all(result.values()):
        raise RuntimeError(result)


if __name__ == '__main__':
    main()
