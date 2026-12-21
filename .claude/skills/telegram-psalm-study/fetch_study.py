#!/usr/bin/env python3
"""Fetch a day's study from the public Telegram channel and check it against the KJV.

    python3 .claude/skills/telegram-psalm-study/fetch_study.py list [--before N]
    python3 .claude/skills/telegram-psalm-study/fetch_study.py get 18181 18182 18183 --chapter "Psalms 75" --out DIR

`list` prints the channel's recent posts (number, date, first words) so you can pick the study's posts.
`get` writes, to DIR:
  study.md     the posts joined, in the app's Markdown (**bold**, *italic*), stray spaces trimmed
  scripture.md the whole chapter from the KJV, in the refile.json "scripture" layout
  check.txt    every quoted passage (**Ref** line, then *verse* line) compared to the KJV, and leftover
               formatting slips (unclosed ** or *, *** runs)
Run it from the repo root (it imports tools/find_corrections.py for the KJV text).
"""
import argparse, html, os, re, sys, urllib.request

CHANNEL = 'HouseOfWews2'
sys.path.insert(0, 'tools')


def page(before=None):
    url = f'https://t.me/s/{CHANNEL}' + (f'?before={before}' if before else '')
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode('utf-8')


def posts(src):
    """{number: (date, text)}; text is the post's own words, not the quoted reply above it."""
    out = {}
    for m in re.finditer(rf'data-post="{CHANNEL}/(\d+)".*?(?=data-post="|\Z)', src, re.S):
        blk = m.group(0)
        i = blk.find('js-message_text')
        if i < 0:
            continue
        seg = blk[i:]
        seg = seg[:seg.find('tgme_widget_message_footer')] if 'tgme_widget_message_footer' in seg else seg
        t = seg.split('>', 1)[1].replace('<br/>', '\n')
        t = re.sub(r'<b>(.*?)</b>', r'**\1**', t, flags=re.S)
        t = re.sub(r'<i>(.*?)</i>', r'*\1*', t, flags=re.S)
        t = html.unescape(re.sub(r'<[^>]+>', '', t))
        t = re.sub(r'\n<div class="\s*$', '', t).strip()
        t = re.sub(r'\s*<div class="\s*$', '', t)
        d = re.search(r'datetime="([^"]+)"', blk)
        out[int(m.group(1))] = (d.group(1)[:10] if d else '', t)
    return out


def tidy(t):
    t = re.sub(r'[ \t]+\n', '\n', t)
    t = re.sub(r'\n[ \t]+', '\n', t)
    return re.sub(r'\n{3,}', '\n\n', t).strip()


def check(text, kjv):
    import find_corrections as fc  # noqa
    names = sorted({b for b, _, _ in kjv}, key=len, reverse=True)
    alias = {'Psalm': 'Psalms', 'Song of Songs': 'Song of Solomon'}
    lines, notes = text.split('\n'), []
    for i, ln in enumerate(lines):
        m = re.fullmatch(r'\*\*(.+?)\*\*\s*', ln.strip())
        if not m or i + 1 >= len(lines):
            continue
        ref = m.group(1)
        r = re.fullmatch(r'(.+?) (\d+):(\d+)(?:[–-](\d+))?', ref)
        if not r:
            continue
        book = alias.get(r.group(1), r.group(1))
        if book not in names:
            notes.append(f'?? unknown book: {ref}'); continue
        ch, a = int(r.group(2)), int(r.group(3)); b = int(r.group(4) or a)
        want = ' '.join(kjv.get((book, ch, v), '<missing>') for v in range(a, b + 1))
        got = lines[i + 1].strip().strip('*').strip()
        norm = lambda s: re.sub(r'\s+', ' ', s.replace('’', "'")).strip()
        if norm(got) == norm(want):
            notes.append(f'OK  {ref}')
        else:
            k = next((j for j, (x, y) in enumerate(zip(norm(got), norm(want))) if x != y), min(len(norm(got)), len(norm(want))))
            notes.append(f'DIFF {ref} at char {k}\n  post: …{norm(got)[max(0,k-40):k+40]}\n  KJV : …{norm(want)[max(0,k-40):k+40]}')
    for i, ln in enumerate(lines):
        if '***' in ln or ln.count('**') % 2 or (ln.replace('**', '').count('*') % 2):
            notes.append(f'FORMAT line {i+1}: {ln[:90]}')
    return notes


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    l = sub.add_parser('list'); l.add_argument('--before', type=int)
    g = sub.add_parser('get'); g.add_argument('nums', type=int, nargs='+')
    g.add_argument('--chapter', required=True, help='e.g. "Psalms 75"'); g.add_argument('--out', required=True)
    a = ap.parse_args()
    if a.cmd == 'list':
        for n, (d, t) in sorted(posts(page(a.before)).items()):
            print(n, d, t[:110].replace('\n', ' | '))
        return
    found = posts(page(max(a.nums) + 10))
    missing = [n for n in a.nums if n not in found]
    if missing:
        sys.exit(f'posts not on the page: {missing} (try list --before)')
    import find_corrections as fc
    kjv = fc.load_kjv()
    text = tidy('\n\n'.join(found[n][1] for n in a.nums))
    book, ch = a.chapter.rsplit(' ', 1); ch = int(ch)
    head = 'Psalm' if book == 'Psalms' else book
    vs = [kjv[(book, ch, v)] for v in range(1, 200) if (book, ch, v) in kjv]
    scr = f'**{head} {ch}**\n*{vs[0]}*' + ''.join(f'\n\n*{v} {t}*' for v, t in enumerate(vs[1:], 2))
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, 'study.md'), 'w').write(text + '\n')
    open(os.path.join(a.out, 'scripture.md'), 'w').write(scr + '\n')
    notes = check(text, kjv)
    open(os.path.join(a.out, 'check.txt'), 'w').write('\n'.join(notes) + '\n')
    print('dates:', sorted({found[n][0] for n in a.nums}))
    print('\n'.join(notes))


if __name__ == '__main__':
    main()
