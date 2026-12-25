#!/usr/bin/env python3
"""Checks what was written against the saved data and builds the report.

  report.py lead   DIR k3   what the first pages of class k3 show, counted, and the post its trial follows
  report.py apart  DIR k3   what is wrong with apart/k3.json; the agent that wrote it mends it
  report.py check  DIR      everything the files do not bear out; fix it, then build
  report.py build  DIR      report.html and posts.csv
  report.py images DIR      only when finished pieces were asked for: their pictures, each beside the post it follows

Reads user.json, classes.json, apart/*.json and report.json; for finished pieces also facts.json, material.json and gate.json.
references/report-format.md says what goes in each.

In any text these are filled in from the data, so they cannot be wrong:
  t12 on its own becomes a link that names the post and shows it
  {t12.plays} (X, Threads: likes) {t12.saves} {t12.followers} {t12.likes} {t12.comments} {t12.views} {t12.date}
  {k3.n} {k3.hits}     small accounts that posted class k3 in the last two months, and how many of them took off
  {@handle.usual} {@handle.followers} {@handle.posts}     what an ordinary post of an account gets

Needs Pillow; run it the same way as posts.py. The pictures need Chrome or Chromium; without
one, the user still gets them from the report's own download button.
"""
import base64, concurrent.futures as futures, csv, glob, io, json, math, os, re, statistics as st, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import posts as P

FLAG = {'advertised': '投过广告', 'brand deal': '品牌合作', 'likes far too low for its plays': '点赞太少，像投了流量', 'asks for a comment to get something': '评论领资料'}
DIFFERS = ('apart', 'maybe', 'against', 'maybe_not')  # what sets the hits apart from the flat posts, clearly or perhaps
PLATFORM = {'tiktok': 'TikTok', 'instagram': 'Instagram', 'x': 'X', 'threads': 'Threads', 'youtube': 'YouTube'}


def luck(a, n, c, m):
    """Fisher's exact test: a of n against c of m."""
    k, all_ = a + c, n + m
    ways = lambda i: math.comb(n, i) * math.comb(m, k - i) if 0 <= k - i <= m and i <= n else 0
    here = ways(a)
    return sum(ways(i) for i in range(k + 1) if ways(i) <= here) / max(math.comb(all_, k), 1)


class Book:
    def __init__(self, folder):
        P.clock(folder)
        self.dir, self.posts, self.me = folder, P.posts_of(folder), P.user(folder)
        self.report = P.load(os.path.join(folder, 'report.json'), {})
        self.facts = P.load(os.path.join(folder, 'facts.json'), [])
        self.zh, self.mode = str(self.me.get('lang', 'en')).startswith('zh'), self.me.get('mode', 'field')
        self.abroad = not str(self.me.get('market', 'English')).lower().startswith(('chinese', '中文') if self.zh else 'english')
        self.cap, self.have = P.settings(folder)['cap'], P.written(folder)
        self.classes = P.verdicts(folder)
        self.by = {v['id']: v for v in self.classes}
        self.deep = [v['id'] for v in P.chosen(folder)]
        self.taken = self.deep
        self.parts = {k: P.load(os.path.join(folder, 'apart', f'{k}.json')) for k in self.taken}

    def num(self, v):
        if v is None:
            return '?'
        if self.zh and v >= 1e4:
            return f'{v / 1e4:.0f} 万' if v >= 1e6 else f'{v / 1e4:.1f} 万'.replace('.0 ', ' ')
        return f'{round(v):,}'

    def viral(self, i):
        return P.viral(self.posts[i], self.cap)

    def sides(self, k):
        return [[p['id'] for p in side] for side in P.sides(self.posts, self.by[k], self.cap)]

    def held(self, t, among):
        """The posts a trait is seen on: those named, and those whose first page has its words."""
        ids = set(t.get('posts') or [])
        if t.get('words'):
            want = re.compile(re.sub(r'\s+', '', t['words']), re.I)
            ids |= {i for i in among if want.search(re.sub(r'\s+', '', P.cover_words(self.dir, self.posts[i], self.have)))}
        return ids - set(t.get('not') or [])

    def follow(self, k):
        """The one post a kind's trial follows, and the first its take-apart opens: the most typical hit this user could follow.
        Could follow: took off in the last two months (within the year when those have none), its account pushes no product, and it stands in every trait marked as the user's limit.
        It is taken from where the kind is judged (TikTok carousels, X ...): what is counted there is what the user is told to try. Another lane only when none there can be followed.
        Most typical: it has the most of the traits that half the hits or more have, those left out that the flat posts have more often. Fewest followers settle a tie; they are not what chooses."""
        up, on = self.sides(k)[0], self.by[k]['on']
        T = [(t, self.held(t, set(up))) for t, row in zip((self.parts.get(k) or {}).get('traits') or [], self.traits(k)) if row['limit'] or row['tells'] != 'turned' and not row['worse']]
        limit = [ids for t, ids in T if t.get('limit')]
        usual = [(t, ids) for t, ids in T if not t.get('limit') and 2 * len(ids & set(up)) >= len(up)]
        push = P.pushers(self.posts, P.sorted_posts(self.dir)[2])
        can = [i for i in up if P.account_of(self.posts[i]) not in push and all(i in ids for ids in limit)]
        here = [i for i in can if P.lane(self.posts[i]) == on]
        can = here or can
        now = [i for i in can if P.recent(self.posts[i])]
        L = now or can
        if not L:
            return None
        has = lambda i: sum(i in ids for _, ids in usual)
        i = min(L, key=lambda i: (-has(i), self.posts[i]['followers'], i))
        return {'post': i, 'of': len(usual), 'usual': [t['what'] for t, _ in usual], 'has': has(i), 'among': len(L), 'tied': sum(has(j) == has(i) for j in L), 'older': not now, 'limit': bool(limit), 'away': bool(on) and not here,
                'what': [str(t.get('what')) for t, ids in usual if i in ids], 'rank': [[j, has(j), self.posts[j]['followers']] for j in sorted(L, key=lambda j: (-has(j), self.posts[j]['followers']))[:6]]}

    def bench(self, k, i):
        """What the user sets their own try against, once it has settled: what the flat posts of this kind got where the followed post stands, and what that post got."""
        p, best = self.posts[i], {}
        for q in (self.posts[j] for j in self.by[k]['now']):
            if P.lane(q) == P.lane(p) and P.score(q) is not None and q['followers'] is not None and not q['flags'] and (P.account_of(q) not in best or P.reach(q) > P.reach(best[P.account_of(q)])):
                best[P.account_of(q)] = q
        flat = [P.score(q) for q in best.values() if not P.viral(q, self.cap)]
        return {'unit': 'likes' if p['platform'] in P.LIKES else 'plays', 'flat': len(flat), 'mid': st.median(flat) if len(flat) >= 5 else None, 'got': P.score(p)}

    def within(self, up, down, ids):
        """How much more often the hits have it than the flat posts, each platform set against itself; None when no platform has both."""
        gap = weight = 0
        for f in {P.lane(self.posts[i]) for i in up | down}:
            u, w = [[i in ids for i in side if P.lane(self.posts[i]) == f] for side in (up, down)]
            if u and w:
                here = len(u) * len(w) / (len(u) + len(w))
                gap, weight = gap + here * (sum(u) / len(u) - sum(w) / len(w)), weight + here
        return gap / weight if weight else None

    def there(self, k, *sides):
        """Of each side, the posts on the platform the kind is judged by."""
        return [{i for i in side if P.lane(self.posts[i]) == self.by[k]['on']} for side in sides]

    def turned(self, k, up, down, ids):
        """Over all the hits have it more often than the flat posts, but less often on the platform the kind is judged by, or the other way round."""
        here, gap = self.there(k, up, down), lambda u, w: len(u & ids) / len(u) - len(w & ids) / len(w)
        return min(map(len, here)) >= 3 and gap(up, down) * gap(*here) < 0

    def worse(self, k, up, down, ids):
        """On the platform the kind is judged by the flat posts have it more often, by the measure the table on the page goes by."""
        u, w = self.there(k, up, down)
        return min(len(u), len(w)) >= 3 and len(u & ids) / len(u) < len(w & ids) / len(w) and luck(len(u & ids), len(u), len(w & ids), len(w)) <= 0.2

    def traits(self, k):
        """What can be seen on the first pages of a class, and how many hits and flat posts have it. Posts of all platforms are counted together; what sets them apart only
        because the hits stand on another platform than the flat ones (a page to turn, among carousels, says nothing) is no difference: place. What is the other way round where the kind is judged is told nowhere: turned.
        The user's own limit is never left out."""
        up, down = map(set, self.sides(k))
        out = []
        for t in (self.parts.get(k) or {}).get('traits') or []:
            stray = sorted(set(t.get('posts') or []) - set(self.by[k]['posts']))
            ids = self.held(t, up | down)
            a, c = len(up & ids), len(down & ids)
            share, other = a / max(len(up), 1), c / max(len(down), 1)
            chance = luck(a, len(up), c, len(down))  # how often mere luck would set them this far apart
            tells = 'thin' if len(up) < 3 or len(down) < 3 else ('apart' if share > other else 'against') if chance <= 0.05 else ('maybe' if share > other else 'maybe_not') if chance <= 0.2 else 'common' if share >= 0.7 and other >= 0.6 else 'no'
            if tells in DIFFERS:
                gap = self.within(up, down, ids)
                if gap is None or (gap if share > other else -gap) < 0.1:
                    tells = 'place'
                elif not t.get('limit') and self.turned(k, up, down, ids):  # what the user will not do is kept whatever it does
                    tells = 'turned'
            worse = tells in ('against', 'maybe_not') or self.worse(k, up, down, ids)  # no reason to follow a post, and nothing to keep
            out.append({'what': str(t.get('what') or ''), 'hot': a, 'hots': len(up), 'flat': c, 'flats': len(down), 'tells': tells, 'worse': worse, 'stray': stray, 'limit': bool(t.get('limit'))})
        return out

    def told(self, k):
        """What of it stands on the page."""
        return [t for t in self.traits(k) if t['tells'] != 'turned']

    def usual(self, handle):
        L = [p for p in self.posts.values() if p['author'].lower() == handle.lower() and not p['pinned'] and P.score(p) is not None and P.age(p) and P.age(p) >= 2]
        L = sorted(L, key=lambda p: p['date'], reverse=True)[:20]
        return (st.median(P.score(p) for p in L) if L else None), L

    def fill(self, text, bad=None):
        def known(m):
            key, _, part = m.group(1).rpartition('.')
            if key.startswith('@'):
                mid, L = self.usual(key[1:])
                return {'usual': self.num(mid), 'posts': str(len(L)), 'followers': self.num(next((p['followers'] for p in L if p['followers'] is not None), None))}[part]
            if key in self.by:
                return str(self.by[key][part])
            p = self.posts[key]
            return p['date'][:10] if part == 'date' else self.num({'plays': P.score(p), 'views': p['plays']}[part] if part in ('plays', 'views') else p[part])

        def one(m):
            try:
                said = known(m)
            except Exception:
                said = m.group(0)
            if bad is not None and ('?' in said or said == m.group(0)):
                bad.append(m.group(0) + (' (not known: write the sentence without it)' if '?' in said else ''))
            return said
        return re.sub(r'(?<=[万亿]) (?=[\u4e00-\u9fff])', '', re.sub(r'\{((?:@[\w.\-]+|[a-z]\d+)\.\w+)\}', one, text))


def leaves(value, path=''):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from leaves(v, f'{path}.{k}' if path else k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from leaves(v, f'{path}[{i}]')
    elif isinstance(value, (str, int, float)) and not isinstance(value, bool):
        yield path, value


NUMBER = re.compile(r'(?<![\w/.\-=@#])([$€£¥]?)(\d[\d,]*(?:\.\d+)?)\s?(万|亿|k|K|m|M|%|倍|x\b)?(?![\w/=]*\.(?:com|io|ai|app)\b)')


def values(text):
    """Every number in a text as plain values: 1.4 万, 14K and 14,000 are one."""
    out = []
    for m in NUMBER.finditer(re.sub(r'https?://\S+|\b20[2-3]\d-\d\d-\d\d\b|\b20[2-3]\d\b', ' ', str(text))):
        v = float(m.group(2).replace(',', '')) if m.group(2).replace(',', '') else 0
        v *= {'万': 1e4, '亿': 1e8, 'k': 1e3, 'K': 1e3, 'm': 1e6, 'M': 1e6}.get(m.group(3) or '', 1)
        out.append((v, m.group(0).strip(), bool(m.group(1)) or m.group(3) in ('%', '倍', 'x')))
    return out


def near(v, known):
    return any(abs(v - k) <= max(abs(k) * 0.006, 0.051) for k in known)


READS = re.compile(r'(?:\.|^)(?:why|does|says|shows|what|seen|also|difference|comments_say|means|picture|caption_means|sound|yours|(?:keep|swap|unsure|judge|limits)\[\d+\]|title|name)$|typical\[\d\]\.caption$')  # what is written for the user, not what gets posted


def language(b, things, own=True):
    """What is wrong with the sentences the user reads: [(where, text)]. What only retells a post (own is False) may compare as the post does."""
    bad, things = [], [(w, t) for w, t in things if isinstance(t, str) and t.strip()]
    inner = [f'{w}: {m.group(0)}' for w, t in things for m in re.finditer(r'(?<![\w{@.])k\d+(?![\w.])', t)]
    if inner:
        bad.append(f"a kind called by its id, which the user never sees: say its name: {'; '.join(inner[:8])}")
    if b.zh:
        foreign = [w for w, t in things if len(t) > 24 and not re.search(r'[\u4e00-\u9fff]', t)]
        if foreign:
            bad.append(f"written in another language than the user's: {'; '.join(foreign[:8])}")
        gender = [f'{w}: {m.group(0)}' for w, t in things for m in re.finditer(r'.{0,6}(?<![其吉])[他她](?![人们]).{0,6}', t)]
        if gender:
            bad.append(f"he or she of somebody whose posts were read: say 作者, 这个号 or the handle: {'; '.join(gender[:8])}")
        counted = [w for w, t in things if re.search('中位|均值|分位|常态|样本|显著|转化率|钩子|赛道|人设', t)]
        if counted:
            bad.append(f"words the user would have to look up (中位数, 样本, 钩子): say it in everyday words: {'; '.join(counted[:8])}")
    else:
        counted = [w for w, t in things if re.search(r'\b(?:median|percentile|sample size|statistically|significant(?:ly)?|baseline|hook rate)\b', t, re.I)]
        if counted:
            bad.append(f"words the user would have to look up (median, sample): say it in everyday words: {'; '.join(counted[:8])}")
    rough = re.compile(r'(?<!另)一半|[一二三四五六七八九十两几数]倍|三分之|翻倍|翻了' if b.zh else r'\b(?:half (?:of|as|its|the)|twice|doubled?|tripled?|tenfold)\b')
    eye = [f'{w}: {m.group(0)}' for w, t in things if not re.search(r'\.(means|says)$|_means$', w) for m in rough.finditer(t)]
    if eye and own:
        bad.append(f"a comparison by eye; give both numbers: {'; '.join(eye[:8])}")
    return bad


def numbers(b, things, quoted=()):
    """Numbers in the user's sentences that no saved file has."""
    bad, wrong = [], []
    own = [v for p in b.posts.values() for v in (P.score(p), p['plays'], p['likes'], p['saves'], p['comments'], p['shares'], p['followers']) if v]
    facts = [v for f in b.facts for v, _, _ in values(f.get('fact', ''))]
    said = [v for p in b.posts.values() for v, _, _ in values(p['text'])] + [v for t in b.have.values() for v, _, _ in values(t)] + list(quoted)
    said += [v for f in glob.glob(os.path.join(b.dir, 'raw', 'comments-*.json')) + glob.glob(os.path.join(b.dir, 'raw', 'words-*.json')) for row in P.rows_of(f) for v, _, _ in values(str(P.first_of(row, 'text', 'transcript') or '')[:4000])]
    for where, t in things:
        b.fill(str(t), wrong)
        for v, shown, special in values(re.sub(r'\{[^{}]*\}', ' ', str(t))):
            if (v >= 100 or special) and not near(v, own) and not near(v, facts) and not near(v, said) and not (shown.endswith(('倍', 'x')) and v == 10):
                bad.append(f'{where}: {shown} is in no saved file; use a {{token}}, or add it to facts.json with its source')
    return [f"no such post, or not known: {', '.join(sorted(set(wrong))[:10])}"] * bool(wrong) + bad


TELLS = {'apart': 'clearly more among those that took off', 'maybe': 'somewhat more among those that took off; too few posts to be sure', 'against': 'clearly more among the flat ones', 'maybe_not': 'somewhat more among the flat ones; too few posts to be sure',
         'common': 'nearly all do it, on both sides', 'no': 'no difference to be seen', 'place': 'no difference: it is gone once each platform is looked at by itself', 'turned': 'on the platform where this kind is judged it is the other way round: the report leaves it out, so write nothing of it', 'thin': 'too few posts to tell'}


def shared(rows):
    """What half the hits or more do, most of them first: what is told of a kind when nothing sets its hits apart."""
    return sorted([t for t in rows if not t['limit'] and t['tells'] != 'turned' and t['hot'] and 2 * t['hot'] >= t['hots']], key=lambda t: -t['hot'])


def lead(folder, k):
    """What the script counts on the first pages of a class, and the post its trial follows: every count the agent writes comes from here."""
    b = Book(folder)
    if k not in b.by:
        sys.exit(f'{k}: no such class')
    rows = b.traits(k)
    if not rows:
        print(f'apart/{k}.json has no traits yet: write them first, then run this again.')
        return
    up, down = b.sides(k)
    print(f'{len(up)} posts that took off and {len(down)} that did not, one for each account. Take every count you write from these lines:')
    for t in rows:
        print(f"  {t['what']}: {t['hot']} of {t['hots']} that took off, {t['flat']} of {t['flats']} that did not: " + ("the user's limit, not compared" if t['limit'] else TELLS[t['tells']] + ('. The flat ones do it more often' + ('' if t['tells'] in ('against', 'maybe_not') else f' on {P.LANE[b.by[k]["on"]]}') + ': never in `keep`' if t['worse'] and t['tells'] != 'turned' else '')))
    if not any(t['tells'] in DIFFERS for t in rows if not t['limit']):
        half = shared(rows)
        if not any(t['hot'] and not t['limit'] for t in b.told(k)):
            print('\nNOTHING OF THIS CAN BE TOLD: none of the hits does it, or on the platform this kind is judged by it is the other way round. Name two or three other things seen on the first pages and run this again. When that brings nothing either, `difference` says in one sentence that nothing was found that holds, and gives no count.')
        else:
            print('\nNOTHING SETS THE HITS APART. The report then shows what they have in common: `difference` says ' + (f"what most of them do, with the counts ({'; '.join(str(t['hot']) + ' of ' + str(t['hots']) for t in half[:3])}), and does not say that this made them take off." if half else 'that they are made in different ways, and names two of them with their counts.'))
    f = b.follow(k)
    if not f:
        print('\nNO POST TO FOLLOW: no hit of this class is within what the user said without pushing a product. Take the hit with the fewest followers apart as the typical one, and leave `trial` out.')
        return
    p = b.posts[f['post']]
    lack, on = [t for t in f['usual'] if t not in f['what']], b.by[k]['on']
    print(f"\nFOLLOW {f['post']} (@{p['author']}, {p['followers']} followers, {P.form(p)}): it is the first typical post, and the post the trial follows. "
          + (f"No hit on {P.LANE[on]}, where this kind is judged, can be followed, so it is from another platform; `trial` is written for that one. " if f['away'] else f"It is on {P.LANE[on]}, where this kind is judged. " if on else '')
          + (f"Half the hits or more share {f['of']} of the things above; it has {f['has']}" + (f" (not: {'; '.join(lack)})" if lack else '') + '.' if f['of'] else 'No thing above is shared by half the hits.')
          + (f" {f['among']} hits could be followed" + (' (all older than two months)' if f['older'] else '') + (f", {f['tied']} have as much; of those it has the fewest followers." if f['tied'] > 1 else '.') if f['among'] > 1 else ' It is the only hit that can be followed.'))


def check_apart(b, k):
    """What is wrong with one class as it was taken apart."""
    x, v, bad = b.parts.get(k), b.by.get(k), []
    if not v:
        return [f'{k}: no such class']
    if not x:
        return [f'apart/{k}.json is missing, or is no JSON']
    (up, _), posts = b.sides(k), b.posts
    typical = x.get('typical') or []
    try:
        rows = b.traits(k)
    except re.error as error:
        return [f'traits: words is no regex: {error}']
    if sum(not t['limit'] for t in rows) < 3:
        bad.append('traits: three to six things seen at a glance on the first page, each with words or posts')
    if b.me.get('cannot') and not any(t['limit'] for t in rows):
        bad.append(f"traits: the user said what they cannot do ({b.me['cannot']}): one more trait with \"limit\": true, worded as what is done instead, and the posts that do it")
    for t in rows:
        if t['stray']:
            bad.append(f"trait {t['what'][:30]!r}: {' '.join(t['stray'][:8])} are not in this class")
        if not t['hot'] + t['flat'] and not t['limit']:
            bad.append(f"trait {t['what'][:30]!r}: no post has it")
    lead_ = b.follow(k)
    if not 1 <= len(typical) <= 2:
        bad.append('typical: one post, or two')
    if lead_ and typical and typical[0].get('post') != lead_['post']:
        bad.append(f"typical: the first one is {lead_['post']}, the post the trial follows (`report.py lead` says why)")
    for n, t in enumerate(typical):
        p, i = posts.get(t.get('post')), t.get('post')
        if not p or i not in up:
            bad.append(f'typical: {i} did not take off in this class: choose one of {" ".join(up[:12])}')
            continue
        pages, own_why = t.get('pages') or [], n > 0 or not lead_  # why the first one was chosen is said by the script
        if own_why and not t.get('why'):
            bad.append(f'{i}: why this one, in one sentence')
        clock = P.load(os.path.join(b.dir, 'raw', 'pictures', f'{i}-times.json'), {}).get('at') or []
        if len(pages) < (min(3, len(p['pictures'])) if p['kind'] == 'photos' and p['pictures'] else 3 if p['kind'] == 'video' and clock else 1):
            bad.append(f'{i}: pages from the first to the last')
        if any(not g.get('does') or not g.get('says') or p['kind'] != 'text' and not g.get('shows') for g in pages):
            bad.append(f'{i}: every page needs does, says and shows')
        if p['kind'] == 'photos' and p['pictures']:
            m, seen = len(p['pictures']), [g.get('page') for g in pages]
            if any(not isinstance(q, int) or not 1 <= q <= m for q in seen) or 1 not in seen or m not in seen:
                bad.append(f'{i}: page is the number of the page; it has {m}, and the first and the last are always among them')
        if p['kind'] == 'video':
            off = [g.get('at') for g in pages if clock and (not isinstance(g.get('at'), (int, float)) or min(abs(g['at'] - c) for c in clock) > 1)]
            if not clock and (len(pages) > 1 or pages and pages[0].get('at')):
                bad.append(f'{i}: this video could not be opened: one entry for its cover, and nothing about what comes after')
            if off:
                bad.append(f'{i}: at is the second this is seen; `open` took pictures at {clock}')
        if own_why and P.age(p) > 365 and p['date'][:4] not in str(t.get('why')):
            bad.append(f"{i} is from {p['date'][:7]}: say so in why")
    told = [t for t in b.told(k) if not t['limit']]
    if any(t['hot'] for t in told) and not any(t['tells'] in DIFFERS for t in told) and not {t['hot'] for t in shared(told) or told} & {v for v, _, _ in values(x.get('difference'))}:
        bad.append('difference: nothing sets the hits apart from the flat ones, so it says what most of the hits do, with the counts `report.py lead` prints')
    if not x.get('difference'):
        bad.append('difference is missing')
    under = {i: [(' '.join(str(r.get('text')).split()), r.get('likes') or 0) for r in P.comments_of(b.dir, posts[i])] for i in {*[t.get('post') for t in typical], *[c.get('post') for c in x.get('comments') or []]} if i in posts}
    for c in x.get('comments') or []:
        found = {i: [n for t, n in said if P.bare(t)[:200] == P.bare(c.get('text'))[:200]] for i, said in under.items()}
        hit, others = found.get(c.get('post')) or [], [i for i in found if found[i]]
        if not hit:
            bad.append(f"comments: {str(c.get('text'))[:60]!r} " + (f"stands under {others[0]}, not under {c.get('post')}" if others else f"is not word for word among those saved from under {c.get('post')}"))
        elif c.get('likes') not in hit:
            bad.append(f"comments: {str(c.get('text'))[:40]!r} has {hit[0]} likes, not {c.get('likes')}")
        if b.abroad and not c.get('means'):
            bad.append(f"comments: means is missing: {str(c.get('text'))[:40]!r}")
    if 'comments' not in x and any(under.get(t.get('post')) for t in typical):
        bad.append('comments: three to five, the most liked first; one or two when no more of those saved say anything, and [] when none does')
    needs = x.get('needs')
    if not isinstance(needs, dict) or not needs.get('seen') or not (needs.get('free') is True or needs.get('what')):
        bad.append('needs: {"what": what a hit of this kind takes that not everybody has, "seen": how many of the hits have it}, or {"free": true, "seen": ...} when public material is enough')
    trial = x.get('trial')
    if lead_ and (not isinstance(trial, dict) or not 2 <= len(trial.get('keep') or []) <= 3 or not 2 <= len(trial.get('swap') or []) <= 4 or not isinstance(trial.get('proven'), bool)):
        bad.append(f"trial: keep (two or three things {lead_['post']} does), swap (two to four things the user puts in of their own) and proven (true, or false when the swap changes what the hits turn on)")
    if trial and not lead_:
        bad.append('trial: no hit of this class can be followed within what the user said: leave trial out')
    if isinstance(trial, dict) and re.search(r'\[[^\]]{2,40}\](?!\()|\bTODO\b', ' '.join(str(t) for _, t in leaves(trial))):
        bad.append('trial: still has a blank to fill in')
    mine = [(w, t) for w, t in leaves(x) if READS.search(w)]
    bad += language(b, mine) + numbers(b, [(w, t) for w, t in mine if not re.search(r'means$|\.says$', w)])
    return bad


def check_finished(b):
    """The finished pieces of a product, or of a creator who has pictures: decks, films and texts."""
    r, folder, bad = b.report, b.dir, []
    makes = [x for k in ('decks', 'films', 'texts') for x in r.get(k) or []]
    ids = [x.get('id') for x in makes]
    if len(ids) != len(set(ids)):
        bad.append('two finished pieces share an id')
    if len(makes) > 3:
        bad.append(f'{len(makes)} finished pieces: keep the three that are right')
    if any(not re.fullmatch(r'\d{4}-\d\d-\d\d', str(x.get('day'))) for x in makes):
        bad.append('each finished piece needs its day (2026-01-31); the plan for the week is made from them')
    gate = {g.get('id'): g for g in P.load(os.path.join(folder, 'gate.json'), [])}
    for x in makes:
        i, words = x.get('id'), ' '.join(str(t) for _, t in leaves({k: v for k, v in x.items() if k in ('slides', 'text', 'caption', 'reply', 'record')}))
        if x.get('class') not in b.taken:
            bad.append(f'{i}: class names the class it is made after, one of {" ".join(b.taken)}')
        if x.get('after') not in b.posts:
            bad.append(f'{i}: after names the post it follows')
        bad += [f'{i}: {k} is missing' for k in ('name', 'where', 'because', 'made_of') if not x.get(k)]
        if x.get('needs'):
            bad.append(f"{i}: still needs something of the user: {str(x['needs'])[:80]}. Finish it, or take another subject")
        if re.search(r'\[[^\]]{2,40}\](?!\()|\bTODO\b|\bXX+\b|lorem', words):
            bad.append(f'{i}: still has a blank to fill in')
        if i not in gate:
            bad.append(f'{i}: not in gate.json: nobody who did not make it has looked at it')
        else:
            left = [str(s.get('what') if isinstance(s, dict) else s) for s in gate[i].get('seen') or [] if not isinstance(s, dict) or len(str(s.get('mended') or '')) < 6]
            if left:
                bad.append(f"{i}: {len(left)} things seen in gate.json are not mended: {'; '.join(left)[:220]}")
    have = {m.get('file'): m for m in P.load(os.path.join(folder, 'material.json'), [])}
    if b.mode == 'product' and len(have) < 3:
        bad.append(f"material.json lists {len(have)} things the product can show; look on the site, the store page and in the user's own posts")
    bad += [f'material.json: no such file {f}' for f in have if not os.path.exists(os.path.join(folder, str(f)))]
    people, faceless = [str(m.get('who')) for m in have.values() if m.get('who') and str(m['who']).lower() != 'nobody'], set()
    from PIL import Image
    for d in r.get('decks') or []:
        for n, page in enumerate(d.get('slides') or [], 1):
            where, used = f"{d.get('id')} page {n}", [str(f) for f in ((page.get('art') or {}).get('src'), page.get('back'), page.get('inset'), *(page.get('photos') or [])) if f]
            for f in used:
                if not os.path.exists(os.path.join(folder, f)):
                    bad.append(f'{where}: no such picture {f}')
                    continue
                if re.search(r'\.(png|jpe?g|webp|gif)$', f, re.I):
                    try:
                        Image.open(os.path.join(folder, f)).verify()
                    except Exception:
                        bad.append(f'{f} is not a picture: the download brought something else')
                if f not in have:
                    bad.append(f'{where}: {f} is not in material.json: what is on it, who (a name, or nobody), and where it is from')
                elif not have[f].get('who'):
                    faceless.add(f)
            shown = ' '.join(str(have[f].get('who')) for f in used if f in have).lower()
            words = ' '.join(str(t) for _, t in leaves({k: page.get(k) for k in ('value', 'head', 'sub')})).lower()
            wrong = [name for name in people if any(re.search(rf'\b{re.escape(w)}\b', words) for w in name.lower().split() if len(w) > 2) and name.lower() not in shown]
            if wrong and any(name.lower() in shown for name in people):
                bad.append(f"{where}: the words are about {', '.join(wrong)}, the picture shows {shown}")
            if len(str(page.get('head', ''))) > 90 or len(str(page.get('sub', ''))) > 150:
                bad.append(f'{where}: too many words on the page')
    if faceless:
        bad.append(f"material.json: who is missing (the name of the person in the picture as its source gives it, or nobody): {' '.join(sorted(faceless))}")
    for x in r.get('films') or []:
        if x.get('record') and not x.get('file'):
            if len(x['record']) < 3 or any(len(step) < 3 for step in x['record']):
                bad.append(f"{x.get('id')}: record needs every step: [seconds, what to open or tap or film, the words on it, their meaning]")
        elif not os.path.exists(os.path.join(folder, str(x.get('file')))):
            bad.append(f"{x.get('id')}: no film at {x.get('file')}: draw it, or give record, step by step, when only the user can film it")
        elif not x.get('drawn'):
            bad.append(f"{x.get('id')}: drawn is missing: what in this film was drawn and not taken from a real screen or photo, or 'nothing'. An app's screen is never drawn")
    if makes and all(x.get('record') and not x.get('file') for x in makes):
        bad.append('every piece has to be recorded by the user first: one at least goes out as it is')
    for x in r.get('texts') or []:
        bad += [f"{x.get('id')}: no such picture {f}" for f in x.get('pictures') or [] if not os.path.exists(os.path.join(folder, str(f)))]
        for k in ('text', 'reply'):
            long = len(re.sub(r'https?://\S+|\b[\w-]+\.(?:com|app|io|ai|co)\b\S*', 'x' * 23, str(x.get(k) or '')))
            if re.search(r'\bX\b', str(x.get('where'))) and long > 280:
                bad.append(f"{x.get('id')}: its {k} is {long} characters; a free account on X takes 280")
    facts = [v for f in b.facts for v, _, _ in values(f.get('fact', ''))]
    if any(not f.get('source') for f in b.facts):
        bad.append('facts.json: a fact has no source')
    bare = [str(f.get('fact'))[:60] for f in b.facts if not f.get('beside') and values(f.get('fact', ''))]
    if bare:
        bad.append(f'facts.json: {len(bare)} numbers without beside (what the page says next to them: a later figure, a fall, a hedge, or "nothing"): ' + '; '.join(bare[:5]))
    if b.mode == 'product':
        for w, t in leaves({k: r.get(k) or [] for k in ('decks', 'films', 'texts')}):
            if isinstance(t, str) and not re.search(r'\.(src|back|inset|logo|file|day|id|class|after|because|made_of\[?\d*\]?|bg|hot|paper|ink|accent|kind)$|pictures|photos|\.brand', w):
                bad += [f'{w}: {shown} is in no fact of facts.json' for v, shown, special in values(t) if (v >= 100 or special) and not near(v, facts)]
    return bad


def check(folder, quiet=False):
    b, r = Book(folder), P.load(os.path.join(folder, 'report.json'), {})
    bad, me = [], b.me
    bad += [f'user.json: {k} is missing' for k in ('lang', 'mode', 'field', 'market') if not me.get(k)]
    if not b.classes:
        sys.exit('classes.json has no classes yet')
    if not r:
        bad.append('report.json is missing')
    for k in b.taken:
        bad += [f'apart/{k}.json: {x}' for x in check_apart(b, k)]
    bad += [f'report.json: {k} is missing' for k in ('title', 'unsure') if r and not r.get(k)]
    if P.owned(folder) and not (r.get('own') or {}).get('says'):
        bad.append("report.json: own is missing: what came of the user's own posts (says, and all, best or flat with ids); when none could be read, says tells that, and never that there are none")
    if any(r.get(k) for k in ('decks', 'films', 'texts')):
        bad += check_finished(b)
    mine = [(w, t) for w, t in leaves({k: v for k, v in r.items() if k not in ('decks', 'films', 'texts')}) if READS.search(w)] + [(f"class {v['id']}.{k}", v[k]) for v in b.classes for k in ('name', 'says')]
    bad += language(b, mine) + numbers(b, [(w, t) for w, t in mine if not re.match(r'limits|link', w)])
    told = P.said_of(folder)
    mute = [i for v in b.classes for i in v['now'] + v['earlier'] if not told.get(i) and (v['tier'] in ('go', 'try', 'seen') or b.viral(i))]
    if len(mute) > 5:
        bad.append(f"raw/said-*.json: {len(mute)} posts the report shows have no line in the user's language: `posts.py apart` writes the briefs")
    bad += language(b, [(f'said {i}', t) for i, t in told.items()], own=False)
    ids = [i for k in ('best', 'flat', 'all') for i in (r.get('own') or {}).get(k) or [] if i not in b.posts]
    if ids:
        bad.append(f"own: no such post: {' '.join(ids)}")
    if not quiet:
        for x in bad:
            print('FIX  ' + x)
        print(f'{len(bad)} to fix.')
    return bad


def spreadsheet(b):
    """posts.csv: every post found or read."""
    into, aside, _ = P.sorted_posts(b.dir)
    kind = {i: b.by[k]['name'] for k, ids in into.items() for i in ids}
    why = {'other_language': '别的语言', 'off_topic': '和领域无关'} if b.zh else {'other_language': 'another language', 'off_topic': 'off the subject'}
    head = ['平台', '形式', '作者', '粉丝', '日期', '播放', '点赞', '评论', '转发', '收藏', '小号做火了', '小类', '标记', '搜索词', '链接', '全文', '第一页上的字', '编号'] if b.zh else ['platform', 'form', 'author', 'followers', 'date', 'plays', 'likes', 'comments', 'shares', 'saves', 'took off on a small account', 'class', 'marks', 'search', 'link', 'text', 'words on the first page', 'id']
    with open(os.path.join(b.dir, 'posts.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(head)
        for i, p in sorted(b.posts.items(), key=lambda x: (x[1]['platform'], -(P.score(x[1]) or 0))):
            w.writerow([PLATFORM[p['platform']], p['kind'], p['author'], p['followers'], (p['date'] or '')[:10], p['plays'], p['likes'], p['comments'], p['shares'], p['saves'], ('是' if b.zh else 'yes') if b.viral(i) else '', kind.get(i) or why.get(aside.get(i), ''),
                        '; '.join(FLAG[x] if b.zh else x for x in p['flags']), ' | '.join(p['terms']), p['url'], p['text'], P.first_page(p, b.have), i])


def beside(b, decks, made):
    """The post a piece follows on the first row, the piece on the second."""
    from PIL import Image
    folder = b.dir
    for piece in (b.report.get('decks') or []) + (b.report.get('films') or []):
        p = b.posts.get(piece.get('after'))
        pages = p and (sorted(glob.glob(os.path.join(folder, 'raw', 'pictures', f"{p['id']}-f*.jpg"))) or [f for f in (P.picture(folder, p, k) for k in range(1, len(p['pictures']) + 1)) if f])
        if not pages:
            continue
        mine = [m for m in made if os.path.basename(m).startswith(f"{piece['id']}-")]
        if piece.get('file'):
            sheet = os.path.join(folder, 'raw', 'sheets', 'film-' + os.path.splitext(os.path.basename(piece['file']))[0] + '.jpg')
            if os.path.exists(sheet):
                im = Image.open(sheet)
                w, h = (im.width - 10) // 4, (im.height - 10) // 2
                for k in range(8):
                    path = os.path.join(folder, 'raw', 'sheets', f'.moment-{k}.jpg')
                    im.crop((10 + k % 4 * w, 44 + k // 4 * h, k % 4 * w + w, k // 4 * h + h)).convert('RGB').save(path)
                    mine.append(path)
        n = max(min(len(pages), 8), min(len(mine), 8), 1)
        tiles = [(f"{p['id']}  {P.score(p):,}" if k == 0 else str(k + 1), pages[k] if k < len(pages) else None) for k in range(n)] + [(f"{piece['id']} (yours)" if k == 0 else str(k + 1), mine[k] if k < len(mine) else None) for k in range(n)]
        P.board(tiles, os.path.join(folder, 'raw', 'sheets', f"beside-{piece['id']}.jpg"), n, 300, 460)
    for f in glob.glob(os.path.join(folder, 'raw', 'sheets', '.moment-*.jpg')):
        os.remove(f)


def shrink(path, width, quality=72):
    from PIL import Image
    im = Image.open(path)
    keep = im.mode in ('RGBA', 'LA', 'P') and width > 700
    im = im.convert('RGBA' if keep else 'RGB')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)))
    out = io.BytesIO()
    im.save(out, 'PNG' if keep else 'JPEG', **({} if keep else {'quality': quality}))
    return f"data:image/{'png' if keep else 'jpeg'};base64," + base64.b64encode(out.getvalue()).decode()


def asset(name, mode='r'):
    path = os.path.join(HERE, '..', 'assets', name)
    return open(path, 'rb').read() if mode == 'rb' else open(path, encoding='utf-8').read()


def font():
    return 'data:font/woff2;base64,' + base64.b64encode(asset('inter.woff2', 'rb')).decode()


def deck_images(folder, decks):
    img = {}
    for d in decks:
        for src in [(d.get('brand') or {}).get('logo')] + [x for s in d['slides'] for x in ((s.get('art') or {}).get('src'), s.get('back'), s.get('inset'), *(s.get('photos') or []))]:
            if src and src not in img and os.path.exists(os.path.join(folder, src)):
                img[src] = shrink(os.path.join(folder, src), 1300, 84)
    return img


def browser():
    found = P.tool('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'msedge')
    places = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
              r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
    places += sorted(glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium-*/*/*.app/Contents/MacOS/*')) + glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium-*/*/chrome')), reverse=True)
    return found or next((p for p in places if os.path.exists(p)), None)


def filled(b, value):
    if isinstance(value, dict):
        return {k: filled(b, v) for k, v in value.items()}
    if isinstance(value, list):
        return [filled(b, v) for v in value]
    return b.fill(value) if isinstance(value, str) else value


def images(folder):
    b, chrome = Book(folder), browser()
    decks = filled(b, b.report.get('decks', []))
    if not chrome:
        print('No Chrome or Chromium here: the pictures are drawn in report.html, with a download button.')
        return []
    out, made = os.path.join(folder, 'images'), []
    os.makedirs(out, exist_ok=True)
    for old in glob.glob(os.path.join(out, '*.png')):
        os.remove(old)
    pictures = deck_images(folder, decks)
    size = {'3:4': (1080, 1440), '4:5': (1080, 1350), '9:16': (1080, 1920), '1:1': (1080, 1080), '16:9': (1600, 900), 'tall': (1200, 4000)}
    with tempfile.TemporaryDirectory() as tmp:
        page = os.path.join(tmp, 'slides.html')
        open(page, 'w', encoding='utf-8').write('<!doctype html><meta charset="utf-8"><style>@font-face{font-family:SlideSans;src:url(' + font() + ') format("woff2");font-weight:100 900}body{margin:0;background:#fff}canvas{display:block}</style><canvas></canvas><script>' + asset('slides.js')
                                                + '</script><script>const D=' + json.dumps(decks, ensure_ascii=False).replace('</', '<\\/') + ',I=' + json.dumps(pictures) + ';const [d,i]=location.hash.slice(1).split("-").map(Number);Promise.all([document.fonts.load("800 40px SlideSans"),document.fonts.load("500 40px SlideSans")]).then(()=>Slides.draw(document.querySelector("canvas"),D[d],i,I));</script>')
        def shoot(job):
            n, di, i, w, h, path = job
            subprocess.run([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', f'--user-data-dir={tmp}/profile-{n}', '--virtual-time-budget=4000', f'--window-size={w},{h}', f'--screenshot={path}', f'file://{page}#{di}-{i}'], capture_output=True, timeout=90)
        jobs = [(di, i, *size.get(d.get('size'), size['3:4']), os.path.join(out, f"{d['id']}-{i + 1}.png")) for di, d in enumerate(decks) for i in range(len(d['slides']))]
        def lane(n):
            for job in jobs[n::4]:
                shoot((n, *job))
        with futures.ThreadPoolExecutor(4) as run:
            list(run.map(lane, range(4)))
        from PIL import Image, ImageChops, ImageStat
        for di, i, w, h, path in jobs:
            d = decks[di]
            if not os.path.exists(path):
                sys.exit(f"{d['id']} page {i + 1} was not drawn")
            if d.get('size') == 'tall':
                im = Image.open(path).convert('RGB')
                edge = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).getbbox()
                im.crop((0, 0, im.width, edge[3] if edge else im.height)).save(path)
            if Image.open(path).convert('RGB').resize((60, 60)).getcolors(2):
                sys.exit(f"{d['id']} page {i + 1} came out blank: look at its art in report.json")
            made.append(path)
            small, band, most = Image.open(path).convert('L').resize((54, 72)), 0, 0
            for y in range(72):
                band = band + 1 if ImageStat.Stat(small.crop((3, y, 51, y + 1))).stddev[0] < 2.5 else 0
                most = max(most, band)
            flat = sum(ImageStat.Stat(small.crop((3, y, 51, y + 1))).stddev[0] < 2.5 for y in range(72))
            if (most > 18 or flat > 36) and d.get('size') != 'tall':
                print(f"LOOK {d['id']} page {i + 1}: {round(max(most, flat) / 0.72)}% of its height is empty: a bigger picture, or bigger words")
    beside(b, decks, made)
    if made:
        P.board([(os.path.basename(m), m) for m in made], os.path.join(folder, 'raw', 'sheets', 'finished.jpg'), min(len(made), 4), 460, 620)
    print(f'{len(made)} pictures in images/')
    return made


def build(folder):
    bad = check(folder)
    b = Book(folder)
    r, posts, img = filled(b, b.report), b.posts, {}
    into, aside, book = P.sorted_posts(folder)
    push = P.pushers(posts, book)
    kind = {i: n for n, v in enumerate(b.classes) for i in into[v['id']]}
    own, told = r.get('own') or {}, P.said_of(folder)
    parts = {k: filled(b, x) for k, x in b.parts.items() if x}
    follow = {k: {x: f[x] for x in ('post', 'of', 'has', 'among', 'tied', 'older', 'limit', 'away', 'what', 'usual')} for k in parts for f in [b.follow(k)] if f}  # the post each trial follows, chosen here and not by whoever wrote the card
    trials = {k: {**x['trial'], 'post': follow[k]['post'], 'watch': b.bench(k, follow[k]['post'])} for k, x in parts.items() if k in follow and isinstance(x.get('trial'), dict)}
    needs, untried = {k: x['needs'] for k, x in parts.items() if isinstance(x.get('needs'), dict)}, [k for k in parts if k not in follow]
    front = {i for v in b.classes for i in v['now'] + v['earlier']} | {i for x in parts.values() for t in x.get('typical') or [] for i in [t['post']]} | set((own.get('best') or []) + (own.get('flat') or []) + (own.get('all') or []))
    front |= {i for x in [r, *parts.values()] for _, t in leaves(x) if isinstance(t, str) for i in re.findall(r'(?<![\w@/.])[tixyh]\d{1,5}(?![\w.])', t) if i in posts}
    with futures.ThreadPoolExecutor(24) as run:  # the covers, all at once
        list(run.map(lambda i: P.picture(folder, posts[i]), [i for i in front if i in posts and posts[i]['pictures']]))
    for k, x in parts.items():
        x['traits'] = b.told(k)
        for t in x.get('typical') or []:
            p, clock = posts[t['post']], P.load(os.path.join(folder, 'raw', 'pictures', f"{t['post']}-times.json"), {}).get('at') or []
            t['total'], t['shut'] = len(p['pictures'] or []) if p['kind'] == 'photos' else None, p['kind'] == 'video' and not clock
            for g in t['pages']:
                path = None
                if isinstance(g.get('at'), (int, float)) and clock:
                    n = min(range(len(clock)), key=lambda q: abs(clock[q] - g['at'])) + 1
                    g['second'], path = clock[n - 1], os.path.join(folder, 'raw', 'pictures', f"{t['post']}-f{n:02d}.jpg")
                elif t['shut']:
                    path = P.picture(folder, p) if p['pictures'] else None
                elif isinstance(g.get('page'), int):
                    path = P.picture(folder, p, g['page'])
                if path and os.path.exists(path):
                    g['img'] = os.path.basename(path)[:-4]
                    img[g['img']] = shrink(path, 640, 78)
    shown = {}
    for i, p in posts.items():
        if P.score(p) is None:
            continue
        cover = P.picture(folder, p) if i in front and p['pictures'] else None
        try:
            if cover:
                img[i] = shrink(cover, 240, 68)
        except Exception:
            cover = None
        words = ' '.join(P.cover_words(folder, p, b.have).split()) if p['platform'] not in P.LIKES else ''
        shown[i] = {'p': p['platform'], 'k': p['kind'], 'u': p['url'], 'a': p['author'], 'f': p['followers'], 'd': (p['date'] or '')[:10], 's': P.score(p), 'y': p['plays'], 'w': p['saves'], 'l': p['likes'], 'c': p['comments'], 'r': p['shares'], **({'n': len(p['pictures'])} if p['kind'] == 'photos' and p['pictures'] else {'n': round(p['seconds'])} if p['kind'] == 'video' and p.get('seconds') else {}), 't': ' '.join(p['text'].split())[:220 if i in front else 110],
                    **({'o': words[:160]} if words and i in front else {}), **({'m': told[i]} if told.get(i) else {}), **({'h': 1} if cover else {}), **({'g': kind[i]} if i in kind else {'z': aside[i]} if i in aside else {}), **({'v': 1} if b.viral(i) else {}), **({'e': [FLAG[f] if b.zh else f for f in p['flags']] + (['在推 App 或产品'] if b.zh else ['pushes a product']) * (P.account_of(p) in push)} if p['flags'] or P.account_of(p) in push else {})}
    classes = [{'group': P.group(v), **{k: v[k] for k in ('id', 'tier', 'lean', 'usual', 'half', 'heat', 'on', 'most', 'n', 'hits', 'by', 'now', 'earlier', 'season', 'sells')}, 'name': b.fill(v['name']), 'says': b.fill(v['says']), 'all': [i for i in into[v['id']] if i in shown], 'part': parts.get(v['id'])} for v in b.classes]
    now = {P.account_of(p): p for p in sorted([posts[i] for v in b.classes for i in v['now']], key=P.reach)}  # the best one of each account
    searched = [f for f in PLATFORM if any(p['searched'] and p['platform'] == f for p in posts.values())]
    where = [{'p': f, 'n': sum(w[0] == f for w in now), 'hits': sum(w[0] == f and P.viral(p, b.cap) for w, p in now.items())} for f in searched]
    where.sort(key=lambda x: -x['hits'])
    decks = r.get('decks') or []
    img.update(deck_images(folder, decks))
    for t in r.get('texts') or []:
        for f in t.get('pictures') or []:
            if os.path.exists(os.path.join(folder, f)):
                img[f] = shrink(os.path.join(folder, f), 1200, 84)
    made, films = images(folder) if decks else [], [f['file'] for f in r.get('films') or [] if f.get('file')]
    makes = [x for k in ('decks', 'films', 'texts') for x in r.get(k) or []]
    todo = {d: t if isinstance(t, list) else [t] for d, t in r.get('week') or []}
    plan = [[d, [x['id'] for x in makes if x['day'] == d], todo.get(d, [])] for d in sorted({x['day'] for x in makes} | set(todo))]
    per = '、'.join(f"{PLATFORM[f]} {sum(1 for p in shown.values() if p['p'] == f):,}" for f in searched) if b.zh else ', '.join(f"{PLATFORM[f]} {sum(1 for p in shown.values() if p['p'] == f):,}" for f in searched)
    total = len(shown)
    under = f"领域：{b.me['field']} · 看了 {total:,} 条帖子（{per}）· {P.NOW.astimezone():%Y-%m-%d}" if b.zh else f"Field: {b.me['field']} · {total:,} posts read ({per}) · {P.NOW.astimezone():%Y-%m-%d}"
    files = [['posts.csv', '搜到的每条帖子：链接、粉丝、播放、收藏、小类、全文，用表格软件打开' if b.zh else 'Every post found: link, followers, plays, saves, class and full text; opens in any spreadsheet']]
    if made or films:
        files.append(['images/', '做好的图和视频，能直接上传' if b.zh else 'The finished pictures and films, ready to upload'])
    data = {'lang': 'zh' if b.zh else b.me.get('lang', 'en'), 'mode': b.mode, 'abroad': b.abroad, 'key': re.sub(r'\W+', '-', r.get('title', 'report'))[:40], 'title': r.get('title', ''), 'under': under, 'posts': shown, 'classes': classes, 'platforms': where, 'blind': sorted(P.one_sided(b.dir)), 'img': img, 'cap': b.cap, 'today': f'{P.NOW.astimezone():%Y-%m-%d}', 'recent': P.RECENT, 'settled': P.SETTLED,
            'still': any(v['tier'] == 'go' for v in b.classes), 'own': own, 'mine': sorted([f, h] for f, h in P.owned(b.dir)), 'trials': trials, 'needs': needs, 'untried': untried, 'follow': follow, 'cannot': str(b.me.get('cannot') or ''), 'unsure': r.get('unsure') or [], 'judge': r.get('judge') or [], 'limits': r.get('limits') or [], 'link': r.get('link') or [], 'decks': decks, 'films': r.get('films') or [], 'texts': r.get('texts') or [], 'plan': plan, 'files': files}
    html = asset('report.html').replace('__FONT__', font()).replace('__SLIDES__', asset('slides.js')).replace('__DATA__', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
    open(os.path.join(folder, 'report.html'), 'w', encoding='utf-8').write(html)
    spreadsheet(b)
    print(f"report.html {len(html) // 1024:,} KB, posts.csv {len(posts)} posts" + (f'. Still {len(bad)} to fix: this is not ready for the user.' if bad else ''))


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('lead', 'apart', 'check', 'build', 'images') or sys.argv[1] in ('lead', 'apart') and len(sys.argv) < 4:
        sys.exit(__doc__)
    if sys.argv[1] == 'lead':
        lead(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'apart':
        found = check_apart(Book(sys.argv[2]), sys.argv[3])
        print('\n'.join('FIX  ' + x for x in found) or 'Nothing to mend.')
    else:
        {'check': check, 'build': build, 'images': images}[sys.argv[1]](sys.argv[2])
