#!/usr/bin/env python3
"""
Rebuild privacy.html from the app's own Privacy screen.

The App Store listing points at this page and the app shows the same text on
its Privacy screen. Two hand-maintained copies drift - this page still said
"Virgil has no user accounts" months after accounts shipped - so the app is
the single source and this file is generated from it.

    python3 _generate.py            # rewrite privacy.html
"""
import html as H, io, os, re, sys

APP = os.path.expanduser('~/Desktop/Projects/Virgil/app/legal/privacy.tsx')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'privacy.html')

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Virgil - Privacy Policy</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; max-width: 800px; margin: 0 auto; padding: 40px 20px; background: #121212; color: #b3b3b3; line-height: 1.6; }
    h1 { color: #1db954; font-size: 28px; margin-bottom: 8px; }
    h2 { color: #ffffff; font-size: 16px; margin-top: 32px; margin-bottom: 8px; }
    p, li { font-size: 14px; color: #b3b3b3; }
    ul { padding-left: 20px; }
    .date { color: #535353; font-size: 12px; margin-bottom: 32px; }
    a { color: #1db954; }
  </style>
</head>
<body>
  <h1>Virgil: Prediction Markets</h1>
  <h1>Privacy Policy</h1>
  <p class="date">Last updated: {date}</p>
  <p style="font-size:13px;margin-bottom:24px;"><a href="privacy.html">Privacy Policy</a> &nbsp;&middot;&nbsp; <a href="terms.html">Terms of Use</a> &nbsp;&middot;&nbsp; <a href="support.html">Support</a></p>
"""

def esc(t):
    t = H.escape(t, quote=False)
    # bare emails and addresses become links, as on the old page
    return re.sub(r'([\w.+-]+@[\w.-]+\.\w+)', r'<a href="mailto:\1">\1</a>', t)

def render(body):
    """A bullet run becomes a <ul>; everything else is a paragraph."""
    out, bullets = [], []
    def flush():
        if bullets:
            out.append('  <ul>')
            for b in bullets:
                # "Label — rest" renders the label bold, matching the old page
                m = re.match(r'^([^—]{2,60})—\s*(.*)$', b, re.S)
                out.append(f'    <li><strong>{esc(m.group(1).strip())}</strong> &mdash; {esc(m.group(2).strip())}</li>'
                           if m else f'    <li>{esc(b)}</li>')
            out.append('  </ul>')
            bullets.clear()
    for block in body.split('\n'):
        block = block.strip()
        if not block:
            continue
        if block.startswith('•'):
            bullets.append(block.lstrip('•').strip())
        elif block.startswith('–') or block.startswith('-'):
            bullets.append(block.lstrip('–-').strip())
        else:
            flush()
            out.append(f'  <p>{esc(block)}</p>')
    flush()
    return '\n'.join(out)

def main():
    src = io.open(APP, encoding='utf-8').read()
    date = re.search(r'Last updated: ([^<]+?)</Text>', src)
    if not date:
        sys.exit('could not read the "Last updated" date from the app screen')
    sections = re.findall(r'<Section title="([^"]+)">\s*\{`(.*?)`\}\s*</Section>', src, re.S)
    if not sections:
        sys.exit('no <Section> blocks found - did the Privacy screen change shape?')

    parts = [HEAD.replace('{date}', date.group(1).strip())]
    for title, body in sections:
        # the screen stores literal \n escapes inside a template literal
        body = body.replace('\\n', '\n')
        parts.append(f'\n  <h2>{H.escape(title)}</h2>\n{render(body)}\n')
    parts.append('\n</body>\n</html>\n')
    io.open(OUT, 'w', encoding='utf-8').write(''.join(parts))
    print(f'wrote {OUT} from {len(sections)} sections')

if __name__ == '__main__':
    main()
