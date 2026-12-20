# Security

## Reporting a problem

Please do not open a public issue for a security problem. Use GitHub's private reporting instead:
on the repository page, open **Security**, then **Report a vulnerability**. We will reply as soon as
we can, agree a fix and a date with you, and credit you if you wish.

Only the latest release is supported.

## What is in scope

- **`dist/hunch.js`.** It reads what the font says and writes it into the page. Text that reaches the
  page from it is set as text or as an attribute, never as markup. A way to make it run script, or
  write markup, from typed or pasted text is a security bug.
- **The fonts.** A font file is parsed by the text engine of the browser or the system. If a Hunch
  font makes an engine crash or misbehave, report it here and, if you can, to the engine's makers
  (HarfBuzz, FreeType, CoreText, DirectWrite).
- **The local bridge, `tools/serve.py`.** It forwards a demo page's questions to outside models with
  the key from `.env.local`. It answers pages from this machine only. A way to reach it from
  elsewhere, or to make it reveal the key, is a security bug.
- **Secrets in the repository or the published pages.** If you find a key or a personal detail in
  any file, tell us privately.

## Keys

No key is needed to build, test or use Hunch. The optional outside models read `AI_GATEWAY_API_KEY`
from the environment or from `.env.local`, which git ignores (`site/.vercelignore` keeps it out of a
deployment too). Never commit a key or paste one into an issue or a pull request.
