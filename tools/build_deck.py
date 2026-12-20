#!/usr/bin/env python3
"""Build a lesson slide deck from a plain-text source, in the style of the Genesis decks.

    python3 tools/build_deck.py lessons/src/genesis-7-the-flood.deck     # one deck
    python3 tools/build_deck.py                                          # every deck in lessons/src

The look, the KJV verse pop-ups and the slide controls live in tools/deck/template.html, so every
deck is the same and a fix there reaches all of them on the next build. Every passage and pop-up
is filled in from the King James text (tools/find_corrections.load_kjv), never typed by hand.

Source format, one element per line (blank lines are ignored, # starts a comment):

  title: Genesis 7 – The Flood                 page title
  description: A study in Genesis 7 …          one sentence for search engines and link previews
  output: lessons/genesis/genesis-7-the-flood.html

  === Into the ark                             a section: shown in the bar and the contents
  --- Come thou and all thy house              a slide (add " [title]" for a centered title slide)

  overline: A study in Genesis 7               small capitals above the heading (title slides)
  heading: The Flood                           the big heading on a title slide (default: the slide title)
  sub: …                                       subtitle
  lead: …                                      opening paragraph, larger
  p: …                                         paragraph
  center: …                                    centered paragraph
  note: …                                      small centered note
  scripture: Genesis 7:1-5 | mark: thee have I seen righteous; Noah only remained alive
                                               KJV passage with verse numbers; "mark" highlights words
  big: Romans 6:23 | mark: …                   a short KJV passage, large
  quote: words | Cite                          a quotation that is not the KJV text itself
  - …                                          bullet points (consecutive lines make one list)
  panel: Title | text                          a card; consecutive panels sit side by side
  panel-warn: Title | text                     the red-edged card (error, judgment)
  callout: …                                   a boxed note ("callout-honest:" for the plain box)
  stat: 40 | days and nights of rain           big number with a label; consecutive stats make a row
  step: 1209 | The Albigensian Crusade …       a dated entry; consecutive steps make a vertical timeline
  tile: 930 | Adam dies                        a short boxed entry; consecutive tiles sit side by side
  point: Title | text                          numbered summary points (closing slides)
  refs: John 3:16; Romans 10:13                a row of verse buttons
  kicker: John 3                               small line above a slide's heading
  fig:/lit:/rev: Title | John 3:3; John 3:4 | words   verse cards (gold, red, double-edged); refs and words optional
  parallel: John 3:15 · caption | John 3:16 · caption   then row: left | right lines, for two passages side by side
  xr: John 3:16 | the words                      a list of references with a line each
  group: Never | never thirst | John 4:14; 6:35  a heading, a line and a row of verse buttons
  take: …                                        a closing italic line
  table: Head A | Head B   then tr: a | b lines  a table (cells may hold [[verse]] buttons and **bold**)
  image: lessons/x/pic.png | alt text | caption  a picture, saved next to the deck (use the same file name)
  spot: 27 | 46.8 | 30.2 | 2.4 | Abomination of Desolation | Daniel 9:27; Matthew 24:15
  keyside: yes                                   (after the spots) the key sits beside a tall picture on a wide screen
                                               a numbered dot on the picture above (x, y and size in % of its width/
                                               height/width) that opens its verses; a key of the dots follows the picture
  highlight: believ                              (meta, top of the file) stems highlighted in every quoted verse
  context: Psalm 51                              (meta) the Chapter panel: C or the Chapter button opens, at the right, the
                                               whole chapter of the passage on the slide (from its scripture:, big:, fig:,
                                               xr: … references, else its [[verse]] buttons, else the slide before), with
                                               the slide's verses lit. The chapters named here are the deck's own: they
                                               are always a tab, and are shown on the title slides. "context: yes" names none.
  rail: 63 BC | 63 BC | Pompey takes Jerusalem   (meta, one line per date, in order) a timeline across the foot of every
                                               slide: a short label under the dot | the full date | its title
  at: 63 BC                                    (on a slide) lights that date on the rail (its short label); later slides
                                               keep it until the next at:
  say: melito | Melito of Sardis | Eusebius, Church History 4.26 (trans. McGiffert)     [| poem]
  > words of the quotation, one or more lines …   a quotation that opens like a verse pop-up, from [[say:melito|label]]
  >                                             a line of only ">" starts a new paragraph; "> ## heading" a heading;
                                               with "| poem" every line keeps its own line
  read: obadiah-holmes | Obadiah Holmes        a row of links to other lessons in the app (consecutive lines make one row);
                                               read: app:doctrine-salvation~123 | title links to a teaching or study

Inline, in any text:  [[John 3:16]] or [[John 3:16|label]] is a tap-to-read verse, [[lesson:daniel-merrill|label]]
links to a lesson in the app, [[app:doctrine-salvation~123|label]] or [[app:Romans-4|Romans 4]] to any page of it, {Lord} is
LORD in small capitals, **bold**, *italic*.
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import find_corrections as fc  # noqa: E402

KJV = fc.load_kjv()
BOOK_NAMES = sorted({b for b, _, _ in KJV}, key=len, reverse=True)
SHORT = {'Gen': 'Genesis', 'Ex': 'Exodus', 'Exod': 'Exodus', 'Lev': 'Leviticus', 'Num': 'Numbers', 'Deut': 'Deuteronomy',
         'Josh': 'Joshua', 'Judg': 'Judges', '1 Sam': '1 Samuel', '2 Sam': '2 Samuel', '1 Kgs': '1 Kings', '2 Kgs': '2 Kings',
         'Ps': 'Psalms', 'Psalm': 'Psalms', 'Prov': 'Proverbs', 'Eccl': 'Ecclesiastes', 'Isa': 'Isaiah', 'Jer': 'Jeremiah',
         'Ezek': 'Ezekiel', 'Dan': 'Daniel', 'Hos': 'Hosea', 'Zech': 'Zechariah', 'Mal': 'Malachi', 'Matt': 'Matthew',
         'Rom': 'Romans', '1 Cor': '1 Corinthians', '2 Cor': '2 Corinthians', 'Gal': 'Galatians', 'Eph': 'Ephesians',
         'Phil': 'Philippians', 'Col': 'Colossians', '1 Thess': '1 Thessalonians', '2 Thess': '2 Thessalonians',
         '1 Tim': '1 Timothy', '2 Tim': '2 Timothy', 'Heb': 'Hebrews', 'Jas': 'James', '1 Pet': '1 Peter', '2 Pet': '2 Peter',
         'Rev': 'Revelation'}


def parse_ref(ref):
    """'Rom 10:9-10' -> ('Romans', 10, 9, 10). Jude may be written 'Jude 3'."""
    ref = ref.strip().replace('–', '-')
    m = re.match(r'^(.*?\S)\s+(\d+)(?::(\d+)(?:-(\d+))?)?$', ref)
    if not m:
        raise SystemExit(f'Not a reference: {ref!r}')
    book = SHORT.get(m.group(1), m.group(1))
    if book not in BOOK_NAMES:
        raise SystemExit(f'Unknown book in {ref!r}')
    if m.group(3) is None:                      # Jude 3, Obadiah 4 …
        ch, a = 1, int(m.group(2)); b = a
    else:
        ch, a = int(m.group(2)), int(m.group(3)); b = int(m.group(4) or a)
    for v in range(a, b + 1):
        if (book, ch, v) not in KJV:
            raise SystemExit(f'No such verse: {book} {ch}:{v} (in {ref!r})')
    return book, ch, a, b


def key_of(ref):
    book, ch, a, b = parse_ref(ref)
    return f'{book} {ch}:{a}' + (f'-{b}' if b > a else '')


def label_of(ref):
    book, ch, a, b = parse_ref(ref)
    book = 'Psalm' if book == 'Psalms' else book
    cv = f'{a}' + (f'-{b}' if b > a else '') if book in ('Jude', 'Obadiah', 'Philemon', '2 John', '3 John') \
        else f'{ch}:{a}' + (f'-{b}' if b > a else '')
    return f'{book} {cv}'


def verses(ref):
    book, ch, a, b = parse_ref(ref)
    return [(v, KJV[(book, ch, v)]) for v in range(a, b + 1)]


def bars(s, maxsplit=-1):
    """Split a line on "|", but not on the "|" inside a [[verse|label]] or [[lesson:id|label]] link."""
    out, depth, cur, n = [], 0, [], 0
    i = 0
    while i < len(s):
        if s.startswith('[[', i):
            depth += 1; cur.append('[['); i += 2; continue
        if s.startswith(']]', i) and depth:
            depth -= 1; cur.append(']]'); i += 2; continue
        c = s[i]
        if c == '|' and not depth and (maxsplit < 0 or n < maxsplit):
            out.append(''.join(cur)); cur = []; n += 1
        else:
            cur.append(c)
        i += 1
    out.append(''.join(cur))
    return out


def bar_part(s):
    """Like bar_part(s), but a link's own "|" does not count."""
    b = bars(s, 1)
    return (b[0], '|', b[1]) if len(b) > 1 else (b[0], '', '')


def chapter_of(text):
    """'Psalm 51' or 'John 3' -> ('Psalms', 51); the chapter a deck's "context:" line names."""
    m = re.match(r'^(.*?\S)\s+(\d+)$', text.strip())
    book = m and SHORT.get(m.group(1), m.group(1))
    if not m or book not in BOOK_NAMES or (book, int(m.group(2)), 1) not in KJV:
        raise SystemExit(f'Not a chapter: {text!r}')
    return book, int(m.group(2))


def chapter_text(book, ch):
    out, v = [], 1
    while (book, ch, v) in KJV:
        out.append([v, KJV[(book, ch, v)]]); v += 1
    return out


VERSE_REF = re.compile(r'\[\[(?!lesson:|say:|app:)([^\]|]+)(?:\|[^\]]+)?\]\]')


def slide_context(items):
    """The references a slide teaches from: its passages and verse cards first, else its verse buttons."""
    main, loose = [], []
    for k, v in items:
        if k in ('scripture', 'big'):
            main += [r for r in bars(v)[0].split(';') if r.strip()]
        elif k in ('fig', 'lit', 'rev'):
            r = (bars(v) + ['', ''])[1]
            main += [x for x in r.split(';') if x.strip()]
        elif k == 'xr':
            main.append(bar_part(v)[0])
        elif k == 'group':
            main += [x for x in (bars(v) + ['', ''])[2].split(';') if x.strip()]
        elif k == 'parallel':
            for cell in bars(v):
                main.append(cell.partition('·')[0])
        loose += VERSE_REF.findall(v)
    keys = []
    for r in main or loose:
        try:
            k = key_of(r)
        except SystemExit:
            continue
        if k not in keys:
            keys.append(k)
    return keys


USED = {}
SAYS, SAID = {}, set()   # quotations that open as pop-ups (say:), and those the slides use
POINTS = {}   # point: numbers given so far on a slide and its ", continued" slides
RAIL = []   # the timeline across the foot of the deck (rail:), [short, full date, title] per date


def say_html(q):
    """A quotation's words as HTML: paragraphs, ## headings, and poem lines kept line by line."""
    out, para = [], []
    def flush():
        if para:
            out.append('<p>' + ('<br>' if q['poem'] else ' ').join(fmt(esc(x)) for x in para) + '</p>')
            para.clear()
    for x in q['lines']:
        if not x.strip():
            flush()
        elif x.startswith('## '):
            flush(); out.append(f'<h4>{fmt(esc(x[3:].strip()))}</h4>')
        else:
            para.append(x.strip())
    flush()
    return ''.join(out) + f'<p class="say-cite">{fmt(esc(q["cite"]))}</p>'
UP = ''   # path from the deck's folder back to the repo root, set per deck, for links into the app



def esc(s):
    return html.escape(s, quote=False)


def inline(s):
    """Escape, then **bold**, *italic*, {Lord}, and [[verse]] buttons. Bold and italic may run across a link."""
    links, last, out = [], 0, []
    for m in re.finditer(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', s):
        out.append(s[last:m.start()]); out.append(f'\x00{len(links)}\x00'); links.append(m); last = m.end()
    out.append(s[last:])
    text = fmt(esc(''.join(out)))
    def link_html(m):
        if m.group(1).startswith('lesson:'):
            return lesson_link(m.group(1)[7:].strip(), m.group(2))
        if m.group(1).startswith('say:'):
            q = m.group(1)[4:].strip()
            if q not in SAYS:
                raise SystemExit(f'No "say: {q}" is defined for [[{m.group(1)}]]')
            SAID.add(q)
            return f'<button class="ref say" data-q="{esc(q)}">{fmt(esc(m.group(2) or SAYS[q]["title"]))}</button>'
        if m.group(1).startswith('app:'):
            return lesson_link(m.group(1).strip(), m.group(2))
        k = key_of(m.group(1)); USED[k] = verses(m.group(1))
        return f'<button class="ref" data-v="{esc(k)}">{esc(m.group(2) or label_of(m.group(1)))}</button>'
    return re.sub('\x00(\\d+)\x00', lambda x: link_html(links[int(x.group(1))]), text)


def lesson_link(lid, label=None):
    # "app:doctrine-salvation~123" links to any page of the app (a teaching, a chapter study); otherwise a lesson id
    target = lid[4:].lstrip('#') if lid.startswith('app:') else 'lesson-' + lid
    return (f'<a class="ref lesson-link" href="{UP}studies/#{esc(target)}" target="_blank" rel="noopener">'
            f'{esc(label or lid)} ↗</a>')


def fmt(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    return s.replace('{Lord}', '<span class="lord">Lord</span>').replace('{God}', '<span class="lord">God</span>')


HIGHLIGHT = []   # word stems highlighted in every quoted verse (the deck's "highlight:" line)


def stems(t):
    """Wrap words that start with a highlighted stem, leaving tags alone."""
    if not HIGHLIGHT:
        return t
    pat = re.compile(r'(<[^>]+>)|\b((?:' + '|'.join(map(re.escape, HIGHLIGHT)) + r')\w*)', re.I)
    return pat.sub(lambda m: m.group(1) or f'<mark class="w">{m.group(2)}</mark>', t)


def kjv_html(text, marks):
    t = esc(text)
    for m in marks:
        if esc(m) in t:
            t = t.replace(esc(m), f'<mark>{esc(m)}</mark>', 1)
    t = stems(t)
    return re.sub(r'\bLORD\b', '<span class="lord">Lord</span>', re.sub(r'\bGOD\b', '<span class="lord">God</span>', t))


def passage(arg, big):
    """A KJV block: the verse text with no verse numbers, then the reference. Several references
    separated by ";" make one block each."""
    ref, _, rest = bar_part(arg)
    marks = [x.strip() for x in rest.split(':', 1)[1].split(';')] if rest.strip().startswith('mark') else []
    refs = [r.strip() for r in ref.split(';') if r.strip()]
    alltext = ' '.join(t for r in refs for _, t in verses(r))
    missing = [m for m in marks if m not in alltext]
    if missing:
        raise SystemExit(f'{ref}: marked words not in the verse: {missing}')
    cls = 'big-verse' if big else 'scripture'
    style = '' if big else ' style="font-style:italic"'
    out = []
    for r in refs:
        text = ' '.join(kjv_html(t, [m for m in marks if m in ' '.join(x for _, x in verses(r))]) for _, t in verses(r))
        out.append(f'<blockquote class="{cls}"{style}>{text}<cite>{esc(label_of(r))}</cite></blockquote>')
    return ''.join(out)


def verse_block(refs, big=False):
    return passage(refs, big)


def build(src):
    meta, sections, slide = {}, None, None
    slides = []
    say = None
    for raw in open(src, encoding='utf-8'):
        line = raw.rstrip('\n')
        if say is not None and (line == '>' or line.startswith('> ')):
            say['lines'].append(line[2:]); continue
        say = None
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        if line.startswith('say:'):
            bits = [x.strip() for x in bars(line[4:])]
            say = {'title': bits[1], 'cite': bits[2] if len(bits) > 2 else '', 'poem': 'poem' in bits[3:], 'lines': []}
            SAYS[bits[0]] = say; continue
        if line.startswith('=== '):
            sections = line[4:].strip(); continue
        if line.startswith('--- '):
            t = line[4:].strip(); kind = 'title' if t.endswith('[title]') else 'page'
            slide = {'section': sections or '', 'title': t.replace('[title]', '').strip(), 'kind': kind, 'items': []}
            slides.append(slide); continue
        if slide is None and line.startswith('rail:'):
            RAIL.append([x.strip() for x in bars(line[5:])][:3]); continue
        if slide is None:
            k, _, v = line.partition(':'); meta[k.strip()] = v.strip(); continue
        if line.startswith('- '):
            slide['items'].append(('-', line[2:].strip())); continue
        k, _, v = line.partition(':')
        slide['items'].append((k.strip(), v.strip()))

    global UP, HIGHLIGHT
    HIGHLIGHT = [w.strip() for w in meta.get('highlight', '').split(';') if w.strip()]
    UP = '../' * len(os.path.dirname(meta['output']).split('/'))
    body = []
    ctx_on = bool(meta.get('context'))
    home = [] if meta.get('context', '').lower() in ('', 'yes', 'on') else \
        [chapter_of(c) for c in meta['context'].split(';') if c.strip()]
    chapters, last_ctx = {}, []
    rail_at, rail_keys = None, [r[0] for r in RAIL]
    for b, c in home:
        chapters[f'{b} {c}'] = chapter_text(b, c)
    for i, s in enumerate(slides, 1):
        title_page = s['kind'] == 'title'
        ctx_attr = ''
        if ctx_on:
            ctx = [] if title_page and home else slide_context(s['items'])
            if not ctx:
                ctx = last_ctx if not (title_page and home) else []
            last_ctx = ctx
            for k in ctx:
                b, c, _, _ = parse_ref(k)
                chapters.setdefault(f'{b} {c}', chapter_text(b, c))
            ctx_attr = f' data-ctx="{html.escape("|".join(ctx))}"'
        for k, v in s['items']:
            if k == 'at':
                if v not in rail_keys:
                    raise SystemExit(f'{src}: slide "{s["title"]}": at: {v} is not one of the rail: dates')
                rail_at = rail_keys.index(v)
        if rail_at is not None:
            ctx_attr += f' data-at="{rail_at}"'
        parts, j, items = [], 0, s['items']
        heading = next((v for k, v in items if k == 'heading'), s['title'])
        if title_page:
            ov = next((v for k, v in items if k == 'overline'), None)
            if ov: parts.append(f'<div class="overline">{inline(ov)}</div>')
            parts.append(f'<h1>{inline(heading)}</h1>')
        else:
            kick = next((v for k, v in items if k == 'kicker'), None)
            if kick: parts.append(f'<div class="kicker">{inline(kick)}</div>')
            parts.append(f'<h2>{inline(heading)}</h2>')
        while j < len(items):
            k, v = items[j]
            group = [v]
            same = lambda a, b: a == b or {a, b} <= {'panel', 'panel-warn'} or {a, b} <= {'fig', 'lit', 'rev'}   # cards of both kinds share a row
            kinds = [k]
            while j + 1 < len(items) and same(items[j + 1][0], k) and k in ('-', 'panel', 'panel-warn', 'stat', 'step', 'tile', 'point', 'read', 'fig', 'lit', 'rev', 'row', 'xr', 'group'):
                j += 1; group.append(items[j][1]); kinds.append(items[j][0])
            if k in ('overline', 'heading', 'kicker', 'at'):
                pass
            elif k == 'sub':
                parts.append(f'<p class="sub">{inline(v)}</p>')
            elif k == 'lead': parts.append(f'<p class="lead">{inline(v)}</p>')
            elif k == 'p': parts.append(f'<p>{inline(v)}</p>')
            elif k == 'center': parts.append(f'<p class="center">{inline(v)}</p>')
            elif k == 'note': parts.append(f'<p class="sub center">{inline(v)}</p>')
            elif k == 'hint': parts.append(f'<p class="hint">{inline(v)}</p>')
            elif k == 'scripture': parts.append(passage(v, False))
            elif k == 'big': parts.append(passage(v, True))
            elif k == 'quote':
                text, _, cite = bar_part(v)
                parts.append(f'<blockquote>{inline(text.strip())}<cite>{inline(cite.strip())}</cite></blockquote>')
            elif k == '-':
                parts.append('<ul class="marks">' + ''.join(f'<li>{inline(x)}</li>' for x in group) + '</ul>')
            elif k in ('panel', 'panel-warn'):
                cards = []
                for kind, x in zip(kinds, group):
                    cls = 'panel cain' if kind == 'panel-warn' else 'panel believers'
                    h, _, t = bar_part(x)
                    cards.append(f'<div class="{cls}"><h3>{inline(h.strip())}</h3><p>{inline(t.strip())}</p></div>')
                wrap = 'cols-3' if len(cards) == 3 else 'cols'
                for n in range(0, len(cards), 3 if len(cards) == 3 else 2):
                    parts.append(f'<div class="{wrap}">' + ''.join(cards[n:n + (3 if len(cards) == 3 else 2)]) + '</div>')
            elif k in ('callout', 'callout-honest'):
                parts.append(f'<div class="callout{" honest" if k == "callout-honest" else ""}"><p>{inline(v)}</p></div>')
            elif k == 'stat':
                parts.append('<div class="dims">' + ''.join(
                    f'<div><span class="n">{inline(a.strip())}</span><span class="lbl">{inline(b.strip())}</span></div>'
                    for a, _, b in (bar_part(x) for x in group)) + '</div>')
            elif k == 'step':
                parts.append('<div class="steps">' + ''.join(
                    f'<div class="st"><span class="when">{inline(a.strip())}</span><div>{inline(b.strip())}</div></div>'
                    for a, _, b in (bar_part(x) for x in group)) + '</div>')
            elif k == 'tile':
                parts.append('<div class="timeline">' + ''.join(
                    f'<div><span class="n">{inline(a.strip())}</span><span class="lbl">{inline(b.strip())}</span></div>'
                    for a, _, b in (bar_part(x) for x in group)) + '</div>')
            elif k == 'point':   # on a ", continued" slide the numbers carry on from the slide before
                base = re.sub(r'(, continued)+$', '', s['title'])
                before = POINTS.get(base, 0) if s['title'] != base else 0
                POINTS[base] = before + len(group)
                start = f' style="counter-reset:step {before}"' if before else ''
                parts.append(f'<div style="text-align:left;max-width:640px;margin:0 auto"><ol class="order"{start}>' + ''.join(
                    f'<li><strong>{inline(a.strip())}</strong>{inline(b.strip())}</li>'
                    for a, _, b in (bar_part(x) for x in group)) + '</ol></div>')
            elif k in ('fig', 'lit', 'rev'):   # fig: Title | John 3:3; John 3:4 | words   (a verse card; refs and words optional)
                cards = []
                for kind, x in zip(kinds, group):
                    h, r, t = (bars(x) + ['', ''])[:3]
                    inner = (verse_block(r.strip()) if r.strip() else '') + (f'<p>{inline(t.strip())}</p>' if t.strip() else '')
                    cards.append(f'<div class="vp {kind}"><h3>{inline(h.strip())}</h3>{inner}</div>')
                parts.append('<div class="vps">' + ''.join(cards) + '</div>')
            elif k == 'parallel':   # parallel: John 3:15 · caption | John 3:16 · caption, then row: left | right lines
                heads = []
                for cell in bars(v):
                    r, _, cap = cell.partition('·')
                    try: head = inline(f'[[{r.strip()}]]')
                    except SystemExit: head = esc(r.strip())
                    heads.append(f'<div class="h">{head}' + (f'<small>{inline(cap.strip())}</small>' if cap.strip() else '') + '</div>')
                j2 = j + 1; rows = []
                while j2 < len(items) and items[j2][0] == 'row':
                    rows.append(items[j2][1]); j2 += 1
                cells = []
                for rw in rows:
                    l, _, r_ = bar_part(rw)
                    l, r_ = l.strip(), r_.strip()
                    same_ = l.lower().rstrip('.,;:') == r_.lower().rstrip('.,;:')
                    for c in (l, r_):
                        cls = ' class="same"' if same_ else (' class="add"' if c.startswith('(') else '')
                        cells.append(f'<div{cls}>{stems(inline(c))}</div>')
                parts.append('<div class="par">' + ''.join(heads) + ''.join(cells) + '</div>')
                j = j2 - 1
            elif k == 'row':
                pass
            elif k == 'table':   # table: Head A | Head B | Head C, then tr: a | b | c lines
                j2 = j + 1; trs = []
                while j2 < len(items) and items[j2][0] == 'tr':
                    trs.append(items[j2][1]); j2 += 1
                th = ''.join(f'<th>{inline(c.strip())}</th>' for c in bars(v))
                tb = ''.join('<tr>' + ''.join(f'<td>{stems(inline(c.strip()))}</td>' for c in bars(r)) + '</tr>' for r in trs)
                parts.append(f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
                j = j2 - 1
            elif k == 'tr':
                pass
            elif k == 'image':   # image: lessons/bible/pic.jpg | alt text | caption (optional); the file sits next to the deck
                src_, alt, cap = (bars(v) + ['', ''])[:3]
                parts.append(f'<figure class="pic"><img src="{esc(os.path.basename(src_.strip()))}" alt="{html.escape(alt.strip())}" loading="lazy">'
                             + (f'<figcaption>{inline(cap.strip())}</figcaption>' if cap.strip() else '') + '</figure>')
            elif k == 'spot':   # spot: n | x% | y% | size% | label | refs     a tappable numbered dot on the last picture
                n_, x_, y_, d_, lab_, refs_ = [t.strip() for t in bars(v, 5)]
                keys = []
                for r in refs_.split(';'):
                    kk = key_of(r.strip()); USED[kk] = verses(r.strip()); keys.append(kk)
                at = max(n for n, x in enumerate(parts) if x.startswith(('<figure class="pic">', '<div class="chartwrap')))
                fig = parts[at]
                if '<!--spots-->' not in fig:
                    fig = re.sub(r'(<img [^>]*>)', r'<span class="pw">\1<!--spots--></span>', fig, count=1)
                    fig = '<div class="chartwrap">' + fig + '<div class="spotkey"><!--keys--></div></div>'
                title_ = f'{n_}. {lab_}'
                btn = (f'<button class="ref spot" data-v="{esc("|".join(keys))}" data-label="{html.escape(title_)}" '
                       f'style="left:{x_}%;top:{y_}%;width:{d_}%" aria-label="{html.escape(title_)}">{esc(n_)}</button>')
                key = (f'<button class="ref" data-v="{esc("|".join(keys))}" data-label="{html.escape(title_)}">'
                       f'<b>{esc(n_)}</b> {inline(lab_)}</button>')
                fig = fig.replace('<!--spots-->', btn + '<!--spots-->', 1).replace('<!--keys-->', key + '<!--keys-->', 1)
                parts[at] = fig
            elif k == 'keyside':   # keyside: yes     the key of dots beside a tall picture on a wide screen
                at = max(n for n, x in enumerate(parts) if x.startswith('<div class="chartwrap'))
                parts[at] = parts[at].replace('<div class="chartwrap">', '<div class="chartwrap side">', 1)
            elif k == 'xr':   # xr: John 6:28-29 | the words      a list of references with a line each
                parts.append('<ul class="xr">' + ''.join(
                    f'<li>{inline("[[" + a.strip() + "]]")}<span>{inline(b.strip())}</span></li>'
                    for a, _, b in (bar_part(x) for x in group)) + '</ul>')
            elif k == 'group':   # group: Never | never thirst, never hunger | John 4:14; John 6:35
                parts.append(''.join(
                    f'<div class="grp"><h3>{inline(a.strip())}</h3><span>{inline(b.strip())}</span><div class="chips">'
                    + ''.join(inline(f'[[{r.strip()}]]') for r in c.split(';') if r.strip()) + '</div></div>'
                    for a, b, c in ((bars(x) + ['', ''])[:3] for x in group)))
            elif k == 'take':
                parts.append(f'<p class="take">{inline(v)}</p>')
            elif k == 'read':   # a row of links to other lessons: read: lesson-id | label
                parts.append('<div class="refs center">' + ''.join(
                    lesson_link(a.strip(), b.strip()) for a, _, b in (bar_part(x) for x in group)) + '</div>')
            elif k == 'refs':
                parts.append('<div class="refs center">' + ''.join(
                    inline(f'[[{r.strip()}]]') for r in v.split(';') if r.strip()) + '</div>')
            else:
                raise SystemExit(f'{src}: slide "{s["title"]}": unknown line "{k}:"')
            j += 1
        for n, x in enumerate(parts):   # a picture with many dots (a whole chart) keeps the dots but not the long key
            if '<div class="spotkey">' in x and x.count('class="ref spot"') > 12:
                parts[n] = re.sub(r'<div class="spotkey">.*?<!--keys--></div>', '', x, flags=re.S)
        if title_page:   # the ornament goes after the heading block, before the body text
            at = next((n for n, x in enumerate(parts) if x.startswith(('<p class="hint"', '<p class="center"', '<p>', '<div style'))), len(parts))
            parts.insert(at, '<span class="fleuron">✦ ✦ ✦</span>')
        page = ('page title-page' + (' later' if i > 1 else '')) if title_page else 'page'
        h1 = next((re.sub(r'<[^>]+>', '', x) for x in parts if x.startswith('<h1')), '')
        if title_page and (len(h1) > 36 or any(x.startswith('<figure class="pic">') for x in parts)):
            page += ' long'   # a long title, or one sharing the slide with a picture, takes a smaller size so it fits
        body.append(f'<!-- {i} -->\n<section class="slide" data-section="{html.escape(s["section"])}" '
                    f'data-title="{html.escape(s["title"])}"{ctx_attr}>\n  <div class="{page}">\n    '
                    + '\n    '.join(parts) + '\n  </div>\n</section>\n')

    # Raw markup left in a slide means a line was split or formatted wrongly: stop rather than publish it.
    for n, b in enumerate(body, 1):
        shown = html.unescape(re.sub(r'<[^>]+>', ' ', b))
        for bad in ('[[', ']]', '**', '{Lord}', '{God}'):
            if bad in shown:
                at = shown.index(bad)
                raise SystemExit(f'{src}: slide {n} shows raw "{bad}": …{shown[max(0, at - 50):at + 30].strip()}…')
    tpl = open(os.path.join(ROOT, 'tools', 'deck', 'template.html'), encoding='utf-8').read()
    vmap = '{\n' + ',\n'.join(f'  {json.dumps(k)}:' + json.dumps([[n, t] for n, t in v], ensure_ascii=False)
                              for k, v in sorted(USED.items())) + '\n}'
    out = (tpl.replace('{{TITLE}}', html.escape(meta['title'], quote=False))
              .replace('{{DESCRIPTION}}', html.escape(meta.get('description', ''), quote=True))
              .replace('{{EXTRAS}}', os.path.relpath(os.path.join(ROOT, 'lessons', 'deck-extras.js'), os.path.dirname(os.path.join(ROOT, meta['output']))))
              .replace('{{SLIDES}}', '\n'.join(body)).replace('{{VERSES}}', vmap)
              .replace('{{CONTEXT}}', json.dumps({'home': [f'{b} {c}' for b, c in home], 'ch': chapters}, ensure_ascii=False)
                       if ctx_on else 'null')
              .replace('{{RAIL}}', json.dumps(RAIL, ensure_ascii=False) if RAIL else 'null')
              .replace('{{SAYINGS}}', json.dumps({q: {'t': SAYS[q]['title'], 'h': say_html(SAYS[q])} for q in sorted(SAID)},
                                                 ensure_ascii=False)))
    dest = os.path.join(ROOT, meta['output'])
    with open(dest, 'w', encoding='utf-8') as f:
        f.write(out)
    unused = sorted(set(SAYS) - SAID)
    print(f'{meta["output"]}: {len(slides)} slides, {len(USED)} verse pop-ups'
          + (f', {len(SAID)} quotation pop-ups' if SAID else '') + (f' (not used: {", ".join(unused)})' if unused else ''))
    USED.clear(); SAYS.clear(); SAID.clear(); RAIL.clear(); POINTS.clear()


if __name__ == '__main__':
    for src in sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, 'lessons', 'src', '*.deck'))):
        build(src)
