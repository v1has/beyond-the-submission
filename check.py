"""Check the website: files, anchors, stylesheets, scripts, and every marked figure in the text. Addresses on other sites are only listed.

python -B -X utf8 check.py"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
SITE = HERE / 'site' if (HERE / 'site').is_dir() else HERE


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.dead = [], [], []
        self.feed(path.read_text('utf-8'))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and not a.get('href'):
            self.dead.append(self.getpos()[0])
        self.links += [a[k] for k in ('href', 'src') if a.get(k)]


def check(site=SITE):
    pages, wrong, other, n = {p: Page(p) for p in sorted(site.rglob('*.html'))}, [], set(), 0
    for p, x in pages.items():
        name = p.relative_to(site).as_posix()
        wrong += [(name, 'link without a target', f'line {i}') for i in x.dead]
        wrong += [(name, 'id used twice', i) for i in sorted({i for i in x.ids if x.ids.count(i) > 1})]
        for link in x.links:
            n += 1
            if link.startswith(('http:', 'https:')):
                other.add(link)
                continue
            path, _, anchor = link.partition('#')
            target = (p.parent / unquote(path.split('?')[0])).resolve() if path else p
            if not target.is_file() or not target.is_relative_to(site):
                wrong.append((name, 'missing file', link))
            elif anchor and target in pages and unquote(anchor) not in pages[target].ids:
                wrong.append((name, 'missing anchor', link))
    return len(pages), n, wrong, sorted(other)


def look(x, path):
    for key in path.split('.'):
        x = x[int(key)] if isinstance(x, list) else x[key]
    return x


def facts(site=SITE):
    """Each <x data-fact="path">text</x> must show the value recorded in the evidence.js beside its page. A measure is shown as `hits of n`."""
    wrong, n = [], 0
    for file in sorted(site.rglob('evidence.js')):
        data, page = json.loads(file.read_text('utf-8').removeprefix('window.EVIDENCE = ').rstrip().rstrip(';')), file.parent / 'index.html'
        for path, text in re.findall(r'data-fact="([^"]+)"[^>]*>([^<]+)<', page.read_text('utf-8')):
            v = look(data, path)
            want = f"{v['hits']} of {v['of']}" if isinstance(v, dict) else f'{v:,}' if isinstance(v, int) else f'{v:g}' if isinstance(v, float) else str(v)
            n += 1
            if text.strip() != want:
                wrong.append((page.relative_to(site).as_posix(), path, text, want))
    return n, wrong


if __name__ == '__main__':
    count, n, wrong, other = check()
    print(f'{count} pages, {n} links, {len(wrong)} wrong', *wrong, *(f'other site: {x}' for x in other), sep='\n')
    n, bad = facts()
    print(f'{n} marked figures, {len(bad)} wrong', *bad, sep='\n')
    sys.exit(1 if wrong or bad else 0)
