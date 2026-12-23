"""Serve the specimen and bridge it to a fast outside model.

    python3 tools/serve.py [port]

The gateway key comes from the AI_GATEWAY_API_KEY environment variable, or from a
line AI_GATEWAY_API_KEY=... in .env.local in the project folder.

    GET  /...     files from the project folder, but none whose name, or whose folder's name, starts
                  with a dot: .env.local holds the key
    GET  /tone    {"ready": true|false, "model": "..."}
    POST /tone    {"text": "..."} -> {"mood", "confidence", "strength", "urgent", "ms"}
    POST /answer  {"text": "a question?"} -> {"known": true} when the font answers it itself,
                  otherwise {"reply": "...", "ms", "model"} from a larger language model

The font decides almost everything by itself.  This adds one outside opinion:
Jev (TypeSafe AI's System One decision model, reached through the Vercel AI
Gateway) reads the whole line and answers three typed questions in one call.
The page turns the answers into font settings.

The key is never sent to the page and only ever leaves this process in the
request to the gateway.  Only requests made to this machine by its own name are
answered: a website can point a name of its own at 127.0.0.1, and would then read
these files as its own.  tools/check_serve.py holds both.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections import OrderedDict
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ENDPOINT = os.environ.get('HUNCH_DECISIONS_URL', 'https://ai-gateway.vercel.sh/v1/decisions')
MODEL = os.environ.get('HUNCH_MODEL', 'typesafe-ai/jev')


def _local_env():
    """Values from .env.local in the project folder (kept on this machine, never published)."""
    out = {}
    try:
        for row in open(os.path.join(ROOT, '.env.local')):
            if '=' in row and not row.lstrip().startswith('#'):
                k, v = row.strip().split('=', 1)
                out[k.strip()] = v.strip().strip('"\'')
    except OSError:
        pass
    return out


KEY = os.environ.get('AI_GATEWAY_API_KEY') or _local_env().get('AI_GATEWAY_API_KEY', '')
ANSWER_URL = os.environ.get('HUNCH_CHAT_URL', 'https://ai-gateway.vercel.sh/v1/chat/completions')
ANSWER_MODEL = os.environ.get('HUNCH_ANSWER_MODEL', 'anthropic/claude-haiku-5.5')
ANSWER_RULES = (
    "You are the voice of a typeface called Hunch. People type a question and you reply in one short line. "
    "Rules: at most 9 words. Lowercase only. Plain ASCII letters, digits and . , ! ? ' - : only. No emoji, "
    "no quotation marks, no line breaks, no preamble. Be accurate, plain and a little dry. If you do not "
    "know or cannot answer, reply exactly: i don't know."
)
MAX_TEXT = 600
LOCAL = ('127.0.0.1', 'localhost')
OPEN_NAME = re.compile(r'[A-Za-z0-9_]')      # how the name of a file or folder that is served starts

QUESTIONS = [
    {
        'type': 'choice', 'name': 'mood',
        'instructions': 'The dominant feeling the writer of this text is expressing. '
                        'Judge the intent, not the literal words: sarcasm counts as what is meant.',
        'choices': [
            {'value': 'joy', 'description': 'happy, excited, delighted, loving, playful'},
            {'value': 'calm', 'description': 'peaceful, relaxed, gentle, reassuring'},
            {'value': 'anger', 'description': 'angry, annoyed, hostile, fed up, or bitterly sarcastic'},
            {'value': 'sadness', 'description': 'sad, sorry, lonely, disappointed, worn out'},
            {'value': 'fear', 'description': 'afraid, worried, nervous, anxious, unsure'},
            {'value': 'neutral', 'description': 'no particular feeling; plain information or a plain question'},
        ],
    },
    {
        'type': 'score', 'name': 'strength',
        'instructions': 'How strongly the feeling comes through in the text.',
        'levels': [
            {'label': 'none', 'description': 'flat, matter of fact'},
            {'label': 'mild', 'description': 'a hint of feeling'},
            {'label': 'clear', 'description': 'plainly emotional'},
            {'label': 'intense', 'description': 'overwhelming, shouting, or desperate'},
        ],
    },
    {
        'type': 'predicate', 'name': 'urgent',
        'instructions': 'The writer is in a hurry or the matter is time-critical.',
    },
    {
        'type': 'predicate', 'name': 'asks',
        'instructions': 'The text is a question that has a short factual answer, whether or not it ends in a question mark.',
    },
]

_cache = OrderedDict()
_answers = OrderedDict()

sys.path.insert(0, os.path.join(ROOT, 'src'))
try:                                   # the questions the font already answers on its own
    from answers import all_answers
    KNOWN = {q.lower() for q, _ in all_answers()}
except Exception:
    KNOWN = set()


SUM = re.compile(r"^\d{1,2} ?[-+x*/] ?\d{1,2} ?=$")


def tidy_reply(text):
    """Keep a model reply inside what the hairline voice can draw."""
    text = text.lower().replace('\u2019', "'").replace('\n', ' ')
    text = ''.join(ch for ch in text if ch in "abcdefghijklmnopqrstuvwxyz0123456789 .,!?'-:")
    text = ' '.join(text.split())
    if len(text) > 64:
        text = text[:64].rsplit(' ', 1)[0]
    return text


def answer(text):
    """Ask a larger model for a one-line reply to a question the font does not know."""
    key = ' '.join(text.lower().replace('\u2019', "'").split())
    if key in KNOWN or SUM.match(key):          # the font answers these itself
        return {'known': True}
    if key in _answers:
        _answers.move_to_end(key)
        return dict(_answers[key], cached=True)
    body = json.dumps({'model': ANSWER_MODEL, 'max_tokens': 60, 'temperature': 0.2, 'messages': [
        {'role': 'system', 'content': ANSWER_RULES}, {'role': 'user', 'content': text}]}).encode()
    req = urllib.request.Request(ANSWER_URL, data=body, method='POST', headers={
        'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json', 'User-Agent': 'hunch-specimen'})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=12) as resp:
        data = json.load(resp)
    out = {'reply': tidy_reply(data['choices'][0]['message']['content']),
           'ms': round((time.time() - t0) * 1000), 'model': ANSWER_MODEL}
    _answers[key] = out
    if len(_answers) > 300:
        _answers.popitem(last=False)
    return out


def ask(text):
    """One decision request. Returns a small dict the page can use directly."""
    if text in _cache:
        _cache.move_to_end(text)
        return dict(_cache[text], cached=True)
    body = json.dumps({'model': MODEL, 'input': text, 'questions': QUESTIONS}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, method='POST', headers={
        'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json', 'User-Agent': 'hunch-specimen'})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=6) as resp:
        data = json.load(resp)
    ms = round((time.time() - t0) * 1000)
    answers = {a.get('name'): a for a in data.get('answers', [])}
    mood, strength, urgent = answers.get('mood', {}), answers.get('strength', {}), answers.get('urgent', {})
    asks = answers.get('asks', {})
    out = {
        'mood': mood.get('choice', 'neutral'),
        'confidence': round(float(mood.get('confidence', 0)), 3),
        'strength': round(float(strength.get('score', 0)), 2),
        'urgent': round(float(urgent.get('probability', 0)), 3),
        'asks': round(float(asks.get('probability', 0)), 3),
        'ms': ms,
    }
    _cache[text] = out
    if len(_cache) > 300:
        _cache.popitem(last=False)
    return out


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, fmt, *args):       # never log what people type
        pass

    def _json(self, code, obj):
        raw = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(raw)

    def _host(self):
        return self.headers.get('Host', '').split(':')[0]

    def parse_request(self):                 # every method comes through here, in tools/play.py too
        if not super().parse_request():
            return False
        if self._host() not in LOCAL:
            self._json(403, {'error': 'local pages only'})
            return False
        return True

    def send_head(self):                     # a file, for GET and for HEAD
        # The file the path leads to in the end, links followed: "..", for one outside the folder,
        # does not start as a served name does either.
        real = os.path.relpath(os.path.realpath(self.translate_path(self.path)), os.path.realpath(ROOT))
        if real != os.curdir and not all(OPEN_NAME.match(name) for name in real.split(os.sep)):
            self.send_error(404, 'File not found')
            return None
        return super().send_head()

    def do_GET(self):
        if self.path.split('?')[0] == '/tone':
            return self._json(200, {'ready': bool(KEY), 'model': MODEL, 'answers': ANSWER_MODEL})
        return super().do_GET()

    def do_POST(self):
        if self.path not in ('/tone', '/answer'):
            return self._json(404, {'error': 'not found'})
        if not KEY:
            return self._json(503, {'error': 'no key: set AI_GATEWAY_API_KEY'})
        # Only this machine's own pages may spend the key: another website open in the
        # browser must not be able to reach this endpoint.
        host = self._host()
        origin = self.headers.get('Origin', '')
        origin_host = origin.split('//')[-1].split(':')[0] if origin else host
        if host not in LOCAL or origin_host not in LOCAL or 'application/json' not in self.headers.get('Content-Type', ''):
            return self._json(403, {'error': 'local pages only'})
        try:
            length = min(int(self.headers.get('Content-Length', 0)), 8192)
            text = str(json.loads(self.rfile.read(length) or b'{}').get('text', ''))[:MAX_TEXT].strip()
            if self.path == '/answer':
                return self._json(200, answer(text) if len(text) >= 3 else {'known': True})
            if len(text) < 2:
                return self._json(200, {'mood': 'neutral', 'confidence': 0, 'strength': 0, 'urgent': 0, 'asks': 0, 'ms': 0})
            return self._json(200, ask(text))
        except urllib.error.HTTPError as e:
            detail = ''
            try:
                detail = json.load(e).get('error', {}).get('message', '')
            except Exception:
                pass
            return self._json(502, {'error': 'gateway said %d %s' % (e.code, detail[:160])})
        except Exception as e:                # network down, timeout, bad reply
            return self._json(502, {'error': type(e).__name__})


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
    print('Hunch specimen: http://127.0.0.1:%d/specimen.html   model bridge: %s'
          % (port, 'on (%s)' % MODEL if KEY else 'off, no AI_GATEWAY_API_KEY in the environment or .env.local'))
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
