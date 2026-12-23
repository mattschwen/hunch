"""Do the local servers keep the key?  tools/serve.py and tools/play.py serve the project folder, and
.env.local, with the gateway key in it, lies in that folder.

    python3 tools/check_serve.py          (part of make check)

Starts both servers on a folder made for this, with an .env.local that holds a made-up key, asks for
it in every way found so far, and exits 1 if one gives anything away.  It also asks for ordinary files,
which must still be served.  The real .env.local is not opened, and nothing leaves this machine.
"""
import http.client
import json
import os
import sys
import tempfile
import threading

FAKE = 'made-up-key-for-check-serve'
os.environ['AI_GATEWAY_API_KEY'] = FAKE      # (before serve is imported: with this set it does not open .env.local)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import play   # noqa: E402
import serve  # noqa: E402

serve.ENDPOINT = serve.ANSWER_URL = 'http://127.0.0.1:9/'      # nothing answers there: no request can leave

OPEN = ['/page.html', '/page.html?a=.env.local', '/docs/read.md', '/docs/', '/docs', '/_under/a.txt', '/docs/../page.html', '/a%20b.txt']
SHUT = ['/.env.local', '/%2eenv.local', '/%2Eenv%2Elocal', '/.env.local?a=1', '/.env.local#a', '/.env.local/', '/./.env.local', '//.env.local', '/docs/../.env.local',
        '/docs/%2e%2e/.env.local', '/%E2%80%8C.env.local', '/.git/config', '/.git/', '/.git', '/site/.vercel/project.json', '/.claude/notes/read.md', '/docs/.hidden',
        '/to-the-key.txt', '/to-outside.txt', '/to-a-hidden-folder/config', '/../outside.txt', '/%2e%2e/outside.txt']
AWAY = ['example.com', 'example.com:%d', 'localhost.example.com:%d', '127.0.0.1.example.com:%d', '']      # a name of someone else's, or none


def folder(top):
    """A project folder with something to serve and something to hide, and a file beside it."""
    root = os.path.join(top, 'project')
    for name, text in [('page.html', 'open'), ('a b.txt', 'open'), ('docs/read.md', 'open'), ('_under/a.txt', 'open'), ('../outside.txt', FAKE), ('docs/.hidden', FAKE),
                       ('.env.local', 'AI_GATEWAY_API_KEY=' + FAKE), ('.git/config', FAKE), ('site/.vercel/project.json', FAKE), ('.claude/notes/read.md', FAKE)]:
        path = os.path.normpath(os.path.join(root, name))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as fh:
            fh.write(text)
    for name, to in [('to-the-key.txt', '.env.local'), ('to-outside.txt', '../outside.txt'), ('to-a-hidden-folder', '.git')]:
        os.symlink(to, os.path.join(root, name))
    return root


def main():
    wrong, asked = [], 0
    with tempfile.TemporaryDirectory() as top:
        serve.ROOT = folder(top)
        for name, handler in (('serve.py', serve.Handler), ('play.py', play.Handler)):
            server = serve.ThreadingHTTPServer(('127.0.0.1', 0), handler)
            port = server.server_address[1]
            threading.Thread(target=server.serve_forever, daemon=True).start()

            def ask(method, path, want, host='127.0.0.1:%d' % port, origin=None, data=None):
                """One request, as it is written here (no client tidies the path)."""
                nonlocal asked
                asked += 1
                raw = json.dumps(data).encode() if data else b''
                line = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
                line.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
                for k, v in (('Host', host), ('Origin', origin), ('Content-Type', 'application/json' if data else None), ('Content-Length', str(len(raw)) if data else None)):
                    if v:
                        line.putheader(k, v)
                line.endheaders(raw)
                got = line.getresponse()
                body = got.read().decode('utf-8', 'replace')
                line.close()
                if got.status not in want or FAKE in body or FAKE in str(got.getheaders()):
                    wrong.append('%s: %s %s, host "%s"%s: %d%s' % (name, method, path, host, ', from ' + origin if origin else '', got.status, ', AND THE KEY' if FAKE in body else ''))
                return body

            here = 'http://127.0.0.1:%d' % port
            for method in ('GET', 'HEAD'):
                for path in OPEN:
                    ask(method, path, (200, 301))
                for path in SHUT:
                    ask(method, path, (404,))
                for host in AWAY:
                    for path in ('/', '/page.html', '/.env.local', '/tone'):
                        ask(method, path, (403,), host % port if '%d' in host else host)
            ask('GET', '/page.html', (200,), 'localhost:%d' % port)
            ask('GET', '/', (200,))
            if json.loads(ask('GET', '/tone', (200,))).get('ready') is not True:
                wrong.append(name + ': /tone does not say that the bridge is ready')
            # the bridge: its own pages may ask, and no other (a question the font answers itself goes nowhere)
            known = {'text': 'who are you?'}
            ask('POST', '/answer', (200,), origin=here, data=known)
            ask('POST', '/answer', (403,), origin='https://example.com', data=known)
            for host in AWAY:
                ask('POST', '/answer', (403,), host % port if '%d' in host else host, data=known)
            server.shutdown()
            server.server_close()
    for w in wrong:
        print('FAIL ' + w)
    print('%d requests to the two local servers: %s' % (asked, '%d wrong' % len(wrong) if wrong else 'the key and every hidden file stay in, the rest is served'))
    return 1 if wrong else 0


if __name__ == '__main__':
    sys.exit(main())
