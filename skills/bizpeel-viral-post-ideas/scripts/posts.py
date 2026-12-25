#!/usr/bin/env python3
"""The data half of the viral post ideas skill: it writes the calls, counts, fetches pictures
and lays posts out to be looked at. What a post is about is never guessed here: that is read by you
and goes into classes.json.

Python 3.9 or later. Pillow draws the sheets; yt-dlp and ffmpeg take frames of videos; rapidocr reads
the words on the pictures. All at once, nothing installed for good:
  uv run --python 3.12 --with pillow --with pillow-heif --with yt-dlp --with imageio-ffmpeg --with rapidocr-onnxruntime python posts.py ...
or: python3 -m pip install pillow pillow-heif yt-dlp imageio-ffmpeg rapidocr-onnxruntime

Save each call's rows as DIR/raw/<kind>-<platform>-<label>.json
  kind      search | author | info | comments | words
  platform  tiktok | instagram | x | threads | youtube
  label     search: anything; author and info: the handle; comments and words: the post's short id (t12)

In the order of the work:
  posts.py handout DIR            every call still to be made, written out and divided among agents: the searches of
                                  searches.json and the accounts of peers.json; once classes.json is there, each class again;
                                  and who is small, on the platforms whose search does not say so
  posts.py pool    DIR            what came back, counted
  posts.py hot     DIR            every post that took off on a small account, with the words on its first page:
                                  what classes.json is made from
  posts.py classes DIR            is each of them in one place, and which classes are worth searching again?
  posts.py place   DIR            the recent posts the searches brought since, divided among agents who sort them
  posts.py verdict DIR            each class: how many small accounts posted it in the last two months, how many took off,
                                  and which of the report's four groups that puts it in
  posts.py apart   DIR            a brief for each class of the first two groups: one agent each takes it apart

To look closer:
  posts.py find     DIR 'twice a month|15th'   every post that has this (a regex) on its first page or in its caption
  posts.py account  DIR HANDLE [HANDLE ...]    what an account usually gets, and all its covers ranked on one sheet
  posts.py open     DIR ID [ID ...]            every page (or frames) of a post on one picture, and its words
  posts.py comments DIR ID                     the comments, most liked first
"""
import argparse, atexit, concurrent.futures as cf, datetime as dt, glob, importlib.util, json, os, re, shutil, statistics as st, subprocess, sys, time, urllib.error, urllib.request

NOW = dt.datetime.now(dt.timezone.utc)


def clock(folder):
    """The moment the run began, kept in its folder: a report built again days later counts the same two months, and no post turns flat behind its back."""
    global NOW
    raw = os.path.join(folder, 'raw')
    path = os.path.join(raw, 'clock.json')
    try:
        NOW = dt.datetime.fromisoformat(json.load(open(path))['now'])
    except Exception:
        if os.path.isdir(folder):
            os.makedirs(raw, exist_ok=True)
            json.dump({'now': NOW.isoformat()}, open(path, 'w'))
    return NOW
MISSED = []
atexit.register(lambda: MISSED and print(f'{len(MISSED)} pictures could not be fetched, the first: {MISSED[0]}. Their posts are read by their captions; go on.'))
AD_TAGS = re.compile(r'#(ad|ads|sponsored|partner|paidpartnership|gifted)\b|#\w+(partner|ambassador)\b', re.I)
BAIT = re.compile(r'\b(comment|reply|dm me|type)\b[^.\n]{0,24}["“\'‘]\s*[\w ]{2,20}["”\'’]|\bcomment [A-Z]{3,}\b', re.I)
LETTER = {'tiktok': 't', 'instagram': 'i', 'x': 'x', 'threads': 'h', 'youtube': 'y'}
LIKES = ('x', 'threads')  # no plays there, or none worth counting: a like is taken for a hundred plays


def post_key(url):
    """One key per post, however its link is written."""
    u = str(url or '')
    for name, pattern in (('tiktok', r'tiktok\.com/.*?/(?:video|photo)/(\d+)'), ('instagram', r'instagram\.com/(?:[^/]+/)?(?:p|reels?|tv)/([\w-]+)'),
                          ('x', r'(?:x|twitter)\.com/.*?/status/(\d+)'), ('threads', r'threads\.(?:com|net)/@[^/]+/post/([\w-]+)'),
                          ('youtube', r'(?:v=|youtu\.be/|/shorts/)([\w-]{11})')):
        m = re.search(pattern, u)
        if m:
            return name + ':' + m.group(1)
    return None


def when(value):
    """A date from ISO text, or from YouTube's "2 weeks ago", "6mo ago"."""
    if not value:
        return None
    m = re.search(r'(\d+)\s*(mo|mi|[a-z])[a-z]*\s+ago', str(value).lower())
    if m:
        days = {'s': 0, 'mi': 0, 'm': 0, 'h': 1 / 24, 'd': 1, 'w': 7, 'mo': 30, 'y': 365}.get(m.group(2))
        return NOW - dt.timedelta(days=int(m.group(1)) * days) if days is not None else None
    try:
        d = dt.datetime.fromisoformat(str(value).strip().replace('Z', '+00:00'))
        return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


def first_of(row, *names):
    return next((row[n] for n in names if row.get(n) is not None), None)


def load(path, default=None):
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else default


def dump(path, value):
    """Written beside it, then put in its place in one go: the agents who take the kinds apart read these files at the same time."""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    beside = f'{path}.{os.urandom(4).hex()}'
    with open(beside, 'w', encoding='utf-8') as file:
        json.dump(value, file, ensure_ascii=False, indent=1)
    os.replace(beside, path)


def rows_of(path):
    data = load(path)
    return data if isinstance(data, list) else (data or {}).get('rows', [])


def files(folder, kind):
    for path in sorted(glob.glob(os.path.join(folder, 'raw', kind + '-*.json'))):
        _, platform, label = os.path.basename(path)[:-5].split('-', 2)
        yield path, platform, label


def tidy(row, platform, author=None):
    """A row of any platform in one shape. An empty field stays None: not known, not zero."""
    d = when(first_of(row, 'posted_at', 'created_at', 'published_at', 'published', 'published_relative'))
    url = str(row.get('url') or '').split('?')[0] if platform != 'youtube' else row.get('url')
    pictures = str(row.get('image_urls') or '').split() or ([row['cover_url']] if row.get('cover_url') else [row['thumbnail']] if row.get('thumbnail') else [])
    photo = '/photo/' in (url or '') or not row.get('duration_seconds') and 'photomode' in ' '.join(pictures) if platform == 'tiktok' else platform in ('instagram', 'threads') and row.get('type') in ('photo', 'carousel')
    words = platform == 'x' or platform == 'threads' and not photo and row.get('type') != 'video'
    plays, likes, text = first_of(row, 'plays', 'views'), row.get('likes'), str(first_of(row, 'caption', 'text', 'title') or '')
    flags = []
    if row.get('advertised'):
        flags.append('advertised')
    if row.get('paid_partnership') or row.get('sponsor') or AD_TAGS.search(text):
        flags.append('brand deal')
    if platform not in LIKES and plays and plays >= 5000 and likes is not None and likes / plays < 0.005:
        flags.append('likes far too low for its plays')
    if BAIT.search(text):
        flags.append('asks for a comment to get something')
    return {'key': post_key(url), 'platform': platform, 'kind': 'photos' if photo else 'text' if words else 'video', 'url': url,
            'author': str(first_of(row, 'author', 'channel_url', 'channel') or author or '').rstrip('/').split('/')[-1].lstrip('@'),
            'followers': row.get('author_followers') or None,  # 0 comes for "not told", also on accounts with many
            'date': d.isoformat() if d else None, 'plays': plays, 'likes': likes,
            'comments': first_of(row, 'comments', 'replies'), 'shares': first_of(row, 'shares', 'reposts'), 'saves': first_of(row, 'saves', 'bookmarks'),
            'pinned': row.get('pinned'), 'type': row.get('type'), 'text': text, 'bio': row.get('author_bio'), 'pictures': pictures, 'flags': flags,
            'seconds': row.get('duration_seconds'), 'subtitles': row.get('subtitle_url'), 'video': row.get('video_url')}


def score(p):
    """X's views count ads and scrolling past, and Threads shows none; likes are what a post earned there."""
    return p['likes'] if p['platform'] in LIKES else p['plays']


def reach(p):
    """One scale for all platforms."""
    return None if score(p) is None else score(p) * (100 if p['platform'] in LIKES else 1)


def far(p):
    """The one meaning of "took off" in this skill: over 10,000 plays (X and Threads: 100 likes), ten times the followers
    or more, and not carried by an ad, a brand or a comment-to-get offer."""
    return p['followers'] is not None and not p['flags'] and (reach(p) or 0) >= max(10000, 10 * p['followers'])


def viral(p, cap=20000):
    """The same, on a small account."""
    return far(p) and p['followers'] < cap


def unit(platform):
    return 'likes' if platform in LIKES else 'plays'


def age(p):
    return (NOW - when(p['date'])).total_seconds() / 86400 if p.get('date') else None


def posts_of(folder):
    """Every post saved, once, with a short id that never changes between runs."""
    ids, found = load(os.path.join(folder, 'raw', 'ids.json'), {}), {}
    for kind in ('search', 'author'):
        for path, platform, label in files(folder, kind):
            for r in rows_of(path):
                p = tidy(r, platform, label.split('~')[0] if kind == 'author' else None)
                if not p['key'] or p['type'] == 'reply' or re.match(r'RT @', p['text']):
                    continue
                old = found.get(p['key'])
                if old:
                    for k, v in p.items():
                        if old.get(k) in (None, '', []) and v not in (None, '', []) or k == 'pictures' and len(v) > len(old[k]) or k == 'followers' and v and v > old[k]:
                            old[k] = v
                    old['flags'] = sorted(set(old['flags']) | set(p['flags']))
                else:
                    old = found[p['key']] = dict(p, terms=[], searched=False)
                if kind == 'search':
                    old['searched'] = True
                    if label not in old['terms']:
                        old['terms'].append(label)
    count, old_ones = {}, len(ids)
    for v in ids.values():
        count[v[0]] = max(count.get(v[0], 0), int(v[1:]))
    known = {(platform, label.lower()): first_of((rows_of(path) or [{}])[0], 'followers', 'subscribers') for path, platform, label in files(folder, 'info')}
    for p in found.values():
        if p['followers'] is not None:
            who = (p['platform'], p['author'].lower())
            known[who] = max(p['followers'], known.get(who) or 0)
    same = peers(folder)
    for key, p in found.items():
        p['peer'] = same.get((p['platform'], p['author'].lower()))
        if key not in ids:
            letter = LETTER[p['platform']]
            count[letter] = count.get(letter, 0) + 1
            ids[key] = f'{letter}{count[letter]}'
        p['id'] = ids[key]
        p['followers'] = known.get((p['platform'], p['author'].lower())) or None  # one number for an account, the highest any answer gave
    if len(ids) > old_ones:
        dump(os.path.join(folder, 'raw', 'ids.json'), ids)
    return {p['id']: p for p in found.values()}


def peers(folder):
    """{('tiktok', 'handle'): 'Name'} from peers.json: the accounts of the user."""
    return {(platform, str(h).lstrip('@').lower()): x.get('name') for x in load(os.path.join(folder, 'peers.json'), []) for platform, hs in (x.get('accounts') or {}).items() for h in (hs if isinstance(hs, list) else [hs]) if h}


def settings(folder, a=None):
    path = os.path.join(folder, 'raw', 'settings.json')
    s = load(path, {'days': 365, 'cap': 20000})
    for k in ('days', 'cap'):
        if a is not None and getattr(a, k, None):
            s[k] = getattr(a, k)
    dump(path, s)
    return s


def this_season(p):
    """Posted within three weeks of today's date a year or two ago: what came back then may come back now."""
    d = when(p.get('date'))
    return bool(d) and 365 < (NOW - d).days <= 800 and min((NOW.timetuple().tm_yday - d.timetuple().tm_yday) % 365, (d.timetuple().tm_yday - NOW.timetuple().tm_yday) % 365) <= 21


def coming(p):
    """Posted a year ago in the weeks that are just ahead: what took off then can go out now."""
    d = when(p.get('date'))
    return bool(d) and any(-14 <= (d - (NOW - dt.timedelta(days=n))).days <= 35 for n in (365, 730))


def pool(folder, a):
    posts, s = posts_of(folder), settings(folder, a)
    mine = [p for p in posts.values() if small(p, s) and age(p) is not None and p['searched']]
    print(f"{len(posts)} posts saved, {len(mine)} of small accounts (under {s['cap']:,} followers). In the last two months:")
    for platform in LETTER:
        L = [p for p in mine if p['platform'] == platform]
        now = [p for p in L if recent(p)]
        if L:
            print(f"  {platform:9} {len(now)} posts of {len({p['author'] for p in now})} small accounts, {len({p['author'] for p in now if viral(p, s['cap'])})} of them took off; {len({p['author'] for p in L if viral(p, s['cap'])})} within the year")
    print('By search: posts of small accounts in the last two months / that took off')
    for path, platform, label in files(folder, 'search'):
        L = [p for p in mine if p['platform'] == platform and label in p['terms'] and recent(p)]
        print(f"  {platform:9} {label:44} {len(L):3} / {sum(viral(p, s['cap']) for p in L)}")
    bare, (n, where) = unknown(folder, posts, s), ask_first(folder, posts, s)
    if n and not os.path.exists(os.path.join(folder, 'classes.json')):
        print(f"NOT YET `hot`: a search on {where} does not say who is small, and none of those posts count before that is known. `handout` once more ({n} accounts), start its agents, then `hot`.")
    elif bare:
        print(f"Went far, and the followers are not known yet: {len(bare)} accounts. go on with `hot`; the calls that search each class again ask for them too.")
    for platform, handle in sorted(owned(folder)):
        n = sum(p['platform'] == platform and str(p['author']).lower() == handle for p in posts.values())
        print(f"The user's own account, {platform} @{handle}: " + (f'{n} posts' if n else 'NO POST CAME BACK. That is not an account without posts: send its call once more' + (f'; then x-search with the query from:{handle}, saved as raw/search-x-own-{handle}.json' if platform == 'x' else '') + '. Still none: the report says just that, an account the user named could not be read, a name you tried yourself brought nothing; never that the user has not posted.'))


def slug(term):
    return re.sub(r'[\W_]+', '-', str(term).lower()).strip('-')[:48]


def search_calls(folder):
    """The calls searches.json stands for: [(capability, parameters, file name)]."""
    plan, out = load(os.path.join(folder, 'searches.json')) or {}, []
    main, test, lines = plan.get('main', []), plan.get('test', []), plan.get('lines', [])
    many = {'tiktok': 20, 'instagram': 10, 'threads': 6, 'youtube': 6} if len(main) > 2 else {}
    since = lambda n: f" since:{NOW - dt.timedelta(days=n):%Y-%m-%d} until:{NOW - dt.timedelta(days=2):%Y-%m-%d}"
    how = {'tiktok': lambda q: ('tiktok-photo-search', {'query': q, 'images': 'all'}), 'instagram': lambda q: ('instagram-reels-search', {'query': q}), 'x': lambda q: ('x-search', {'query': q + since(365 if q in plan.get('same', []) else RECENT + 2), 'sort': 'Top'}),
           'threads': lambda q: ('threads-search', {'query': q}), 'youtube': lambda q: ('youtube-search', {'query': q, 'uploaded': 'this-month'})}
    for platform in main + [t for t in test if t not in main]:
        more = [] if platform not in main else plan.get('x', []) if platform == 'x' else lines[:many.get(platform, 20)]
        for q in dict.fromkeys(plan.get('same', []) + more):
            out.append((*how[platform](q), f'search-{platform}-{slug(q)}.json'))
        if platform == 'tiktok':
            out += [('tiktok-video-search', {'query': q, 'date_posted': 'last-3-months'}, f'search-tiktok-{slug(q)}~video.json') for q in plan.get('same', [])]
    return out


def unknown(folder, posts, s):
    """Authors of posts that went far on platforms whose search does not tell the followers."""
    off, out = {i for i, why in sorted_posts(folder)[1].items() if why == 'off_topic'}, {}
    for p in sorted([p for p in posts.values() if p['searched'] and p['followers'] is None and (reach(p) or 0) >= 10000 and age(p) is not None and age(p) <= s['days'] and p['id'] not in off], key=lambda p: -reach(p)):
        out.setdefault((p['platform'], p['author']), p)
    return out


def strangers(folder, posts, s):
    """Threads and YouTube do not say in a search who is small, and nobody is counted before that is known: the accounts to ask for next, [(platform, handle)].
    A platform that is only tested gets a few, along with the second round. One that is read whole gets them as soon as its searches are in, or there is nothing to make kinds of.
    YouTube shows the flat ones too: once the posts are placed, everybody who posted one of the kinds is asked for there, however far it went. If only the ones that went far were,
    every kind would seem to take off. Among those, the ones nearest the line come first on YouTube: of 151 channels looked up, 24 of 53 under 100,000 plays were small, 12 of 98 above."""
    main, (into, _, book) = (load(os.path.join(folder, 'searches.json')) or {}).get('main', []), sorted_posts(folder)
    had = {(f, label.split('~')[0].lower()) for kind in ('info', 'author') for _, f, label in files(folder, kind)}
    new = lambda k: (k[0], k[1].lower()) not in had and not re.search(r'\s', k[1])
    gone, out = [k for k in unknown(folder, posts, s) if new(k)], []
    for platform, few, many in (('threads', 10, 60), ('youtube', 12, 120)):
        L = [k for k in gone if k[0] == platform][::-1 if platform == 'youtube' else 1]
        if platform not in main:  # it decides nothing, so it does not hold up a third round
            out += [] if os.path.exists(os.path.join(folder, 'raw', 'again.json')) else L[:few]
            continue
        if platform == 'youtube' and book:
            rows = [[k for k in dict.fromkeys((p['platform'], p['author']) for p in (posts[i] for i in ids if i in posts) if p['followers'] is None and recent(p)) if k[0] == platform and new(k)] for ids in into.values()]
            many, L = 500, list(dict.fromkeys(k for _, _, k in sorted((n, c, k) for c, row in enumerate(rows) for n, k in enumerate(row))))  # one of each kind in turn
        out += L[:max(0, many - sum(f == platform for f, _ in had))]
    return out


def account_calls(folder):
    tool_ = {'tiktok': 'tiktok-user-videos', 'x': 'x-user-posts', 'instagram': 'instagram-user-posts', 'threads': 'threads-user-posts'}
    out, posts, s = [], posts_of(folder), settings(folder)
    todo = [(f, h) for f, h in peers(folder) if (f, h) not in read_authors(folder)]
    for f, h in todo:
        out += [('youtube-channel', {'channel': '@' + h}, f'info-youtube-{h}.json'), ('youtube-channel-videos', {'channel': '@' + h}, f'author-youtube-{h}.json')] if f == 'youtube' else [(tool_[f], {'handle': h, **({'images': 'all'} if f == 'tiktok' else {})}, f'author-{f}-{h}.json')]
    asked = {h for f, h in todo}
    out += [(tool_['threads'], {'handle': h}, f'author-threads-{h}.json') if f == 'threads' else ('youtube-channel', {'channel': h if re.match(r'UC[\w-]{20}', h) else '@' + h}, f'info-youtube-{h}.json')
            for f, h in strangers(folder, posts, s) if h.lower() not in asked]
    return out


def ask_first(folder, posts, s):
    """How many accounts on YouTube and Threads, read whole, have to be asked for before anything can be counted there, and where: (12, 'YouTube')."""
    main, down = (load(os.path.join(folder, 'searches.json')) or {}).get('main', []), {'youtube': 'down-youtube-channel.txt', 'threads': 'down-threads-user-posts.txt'}
    L = [f for f, _ in strangers(folder, posts, s) if f in main and not os.path.exists(os.path.join(folder, 'raw', down[f]))]
    return len(L), ' and '.join(LANE[f] for f in dict.fromkeys(L))


SLOW = {'x-search': 3, 'tiktok-video-search': 2}  # how long a call takes, in searches of TikTok carousels


def handout(folder, a):
    """Who makes which call: several agents at once take a fraction of the time."""
    down = {os.path.basename(f)[5:-4] for f in glob.glob(os.path.join(folder, 'raw', 'down-*.txt'))}  # what is being mended is asked for once, not a hundred times
    left = lambda calls: [c for c in calls if c[0] not in down and not os.path.exists(os.path.join(folder, 'raw', c[2]))]
    first, accounts = left(search_calls(folder)), left(account_calls(folder))
    second = os.path.exists(os.path.join(folder, 'classes.json'))
    if second and classes(folder):
        sys.exit('Put classes.json right first.')
    # the first round is the searches and the accounts of the user; the second the classes, each in one hand, since a page needs the one before it
    chains = [left(calls) for calls in class_calls(folder)] if second else []
    singles = first + accounts
    if down:
        print(f"Left out, for it answered that it is being mended: {', '.join(sorted(down))}. Go on without it: what it would have shown is not judged, and `limits` in report.json says so in one sentence. To ask again, remove raw/down-<its name>.txt.")
    if not singles and not any(chains):
        print('Everything asked for is here.')
        return
    # only a further page waits for the one before it; everything else of a class can go to any hand. A search on X takes several times as long
    # as one on TikTok, so the hands are evened out by what they wait for, not by how many calls they hold: nine of them in one hand kept all the others waiting
    pieces = [[c] for c in singles]
    for calls in chains:
        for c in calls:
            if 'next_page_token from' in json.dumps(c[1]) and pieces and pieces[-1][-1] in calls:
                pieces[-1].append(c)
            else:
                pieces.append([c])
    slow = lambda calls: sum(SLOW.get(c[0], 1) for c in calls)
    lanes = [[] for _ in range(min(14, max(-(-slow(sum(pieces, [])) // 12), 1)))]
    for calls in sorted(pieces, key=slow, reverse=True):
        min(lanes, key=slow).extend(calls)
    lanes, raw = [sorted(l, key=lambda c: -SLOW.get(c[0], 1)) for l in lanes if l], os.path.join(os.path.abspath(folder), 'raw')
    os.makedirs(raw, exist_ok=True)
    print(f'{sum(map(len, lanes))} calls. Start {len(lanes)} agents together, in one message, in the background, on a small fast model, each with this one line:')
    for n, lane in enumerate(lanes, 1):
        path = os.path.join(raw, f'calls-{n}.txt')
        open(path, 'w', encoding='utf-8').write(f'''Fetch data with the bizpeel MCP tool run_capability and save it. The price is agreed: do not estimate, do not ask.
One call for each line below, with output: "file". Send the ones that do not wait for another together, six in one message. Each answers with rowsFile; download them at once, all in one command:
curl -s "<rowsFile>" -o "{raw}/<the name after the arrow>"
Where a line says "next_page_token from <file>", take it from that file once it is there: python3 -c "import json;print(next((r['next_page_token'] for r in json.load(open('{raw}/<file>')) if r.get('next_page_token')),''))". When it is empty there is no further page: leave out that line and those that follow from it.
"status": "running" means: take it with get_capability_result after the seconds it names, never by calling again. A call that is refused or fails is sent once more when the others of its message are back, and left out when it fails again: never wait, sleep or loop for it. An answer without rows is saved as []. When one says that the capability is paused or being mended, send no more of that capability, run touch "{raw}/down-<capability>.txt" (down-x-search.txt) and go on with the others.
Do nothing else, and look into nothing. At the end say in one line which names are missing and what the calls cost: every `charged_usd` added up, not two balances set against each other.

''' + ''.join(f'{tool_} {json.dumps(params, ensure_ascii=False)} -> {name}\n' for tool_, params, name in lane))
        print(f'  Read {path} and do what it says, all {len(lane)} calls.')
    print('Where you cannot start agents, do what the files say yourself.')
    print(manners(folder))


def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path):
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for wait in (2, 6, None):  # a connection cut off is tried again; an address that is refused is not
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read()
            open(path, 'wb').write(data)
            return path
        except Exception as error:
            if wait is None or isinstance(error, urllib.error.HTTPError):
                MISSED.append(f'{url[:80]} ({error})')
                return None
            time.sleep(wait)


def picture(folder, p, n=1):
    """The file of a post's nth picture, fetched when needed and made a real JPEG, which every browser opens."""
    path = os.path.join(folder, 'raw', 'pictures', f"{p['id']}-{n}.jpg")
    if os.path.exists(path):
        return path
    got = fetch(p['pictures'][n - 1], path + '.part') if len(p['pictures']) >= n else None
    if not got:
        return None
    from PIL import Image
    try:
        import pillow_heif
        pillow_heif.register_heif_opener()
    except ImportError:
        pass
    try:
        Image.open(got).convert('RGB').save(path, quality=90)
        return path
    except Exception as error:
        print(f"  {p['id']}: its picture cannot be read ({error}); pillow-heif reads the ones from phones", file=sys.stderr)
        return None
    finally:
        os.remove(got)


def fonts(size):
    from PIL import ImageFont
    for name in ('/System/Library/Fonts/Helvetica.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'arial.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def board(tiles, path, across, w, h, quiet=False):
    """Pictures side by side with a line of text over each."""
    from PIL import Image, ImageDraw
    down = (len(tiles) + across - 1) // across
    page = Image.new('RGB', (across * (w + 8) + 8, down * (h + 34) + 8), 'white')
    pen, font = ImageDraw.Draw(page), fonts(18)
    for i, (label, file) in enumerate(tiles):
        x, y = 8 + (i % across) * (w + 8), 8 + (i // across) * (h + 34)
        pen.text((x, y), label, fill='black', font=font)
        try:
            im = Image.open(file)
            im.draft('RGB', (w, h))  # a JPEG is read no larger than needed
            im = im.convert('RGB')
            im.thumbnail((w, h))
            page.paste(im, (x, y + 24))
        except Exception:
            if file is not None or label:
                pen.rectangle((x, y + 24, x + w, y + 24 + h), outline='lightgray')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    page.save(path, quality=82)
    if not quiet:
        print('  look at', path)


def written(folder):
    """{file name: the words on that picture}, as far as read."""
    return load(os.path.join(folder, 'raw', 'on_pictures.json'), {})


def _read(paths):
    import numpy as np
    from PIL import Image
    from rapidocr_onnxruntime import RapidOCR
    engine, out = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1), {}
    for path in paths:
        try:
            im = Image.open(path)
            im.draft('RGB', (720, 720))
            im = im.convert('RGB')
            im.thumbnail((960, 960))
            got, _ = engine(np.array(im)[:, :, ::-1])
            out[os.path.basename(path)] = ' / '.join(x[1].strip() for x in got or [] if x[1].strip())
        except Exception:
            out[os.path.basename(path)] = ''
    return out


def read_words(folder, paths=None):
    """The words on the pictures, read once on this computer; all covers there are when no paths are given."""
    have = written(folder)
    paths = paths if paths is not None else glob.glob(os.path.join(folder, 'raw', 'pictures', '*-1.jpg'))
    todo = sorted({p for p in paths if p and os.path.exists(p) and os.path.basename(p) not in have})
    if not todo or not importlib.util.find_spec('rapidocr_onnxruntime'):
        if todo:
            print('  the words on the pictures are not read: add --with rapidocr-onnxruntime')
        return have
    n = min(8, max(1, (os.cpu_count() or 4) - 2), len(todo))
    if n == 1 or len(todo) < 12:
        have.update(_read(todo))
    else:
        with cf.ProcessPoolExecutor(n) as run:
            for part in run.map(_read, [todo[k::n] for k in range(n)]):
                have.update(part)
    dump(os.path.join(folder, 'raw', 'on_pictures.json'), {**written(folder), **have})  # another agent may have read others meanwhile
    return have


def first_page(p, have):
    """The words on its first page; on X and Threads, where the picture has none, the post itself."""
    return have.get(f"{p['id']}-1.jpg") or (p['text'] if p['platform'] in LIKES else '')


def cover_words(folder, p, have=None):
    """All that is read at first sight: the words on the first page, and on X and Threads the post's own words before them."""
    have = written(folder) if have is None else have
    seen = have.get(f"{p['id']}-1.jpg") or ''
    return '\n'.join(t for t in (p['text'], seen) if t) if p['platform'] in LIKES else seen


def bare(text):
    """Letters and digits only: a picture's words come back with their spaces lost."""
    return re.sub(r'[\W_]+', '', str(text or '').lower())


def likeness(line, text):
    """How much of a line stands in a text, 0 to 1."""
    a, b = bare(line), bare(text)
    bits = {a[k:k + 6] for k in range(max(len(a) - 5, 1))}
    return sum(x in b for x in bits) / len(bits) if a else 0


def find(folder, a):
    posts, s, have = posts_of(folder), settings(folder), written(folder)
    for look_for in a.rest:
        want, got = re.compile(look_for, re.I), []
        for p in posts.values():
            seen, said = cover_words(folder, p, have), p['text']
            tight = re.compile(re.sub(r'\s+', '', look_for), re.I)
            where = [n for n, t in (('first page', seen), ('caption', said)) if t and (want.search(t) or tight.search(re.sub(r'\s+', '', t)))]
            if where and score(p) is not None:
                got.append((p, where, seen))
        got.sort(key=lambda t: -(reach(t[0]) or 0))
        print(f"\n{look_for}: {len(got)} posts of {len({p['author'].lower() for p, _, _ in got})} accounts, {len({p['author'].lower() for p, _, _ in got if viral(p, s['cap'])})} small accounts took off with it")
        for p, where, seen in got[:25]:
            print(f"  {p['id']}{' *' if viral(p, s['cap']) else ''}  {score(p):,} {unit(p['platform'])}  @{p['author']} {p['followers']}  {p['date'][:10]}  ({' and '.join(where)})  {seen[:160]}")


def usual_of(posts, p):
    """The median of the author's other posts: up to 20, nearest in time, without pinned and fresh ones."""
    if not p.get('date'):
        return None, 0
    others = [q for q in posts.values() if q['platform'] == p['platform'] and q['author'].lower() == p['author'].lower() and q['id'] != p['id'] and not q['pinned']
              and score(q) is not None and q['date'] and age(q) >= 2 and abs((when(q['date']) - when(p['date'])).days) <= 180]
    others = sorted(others, key=lambda q: abs((when(q['date']) - when(p['date'])).total_seconds()))[:20]
    return (st.median(score(q) for q in others), len(others)) if len(others) >= 5 else (None, len(others))


def read_authors(folder):
    return {(platform, label.split('~')[0].lower()) for _, platform, label in files(folder, 'author')}


def names_in(L):
    """What an account keeps naming in its captions, inside sentences: a product, a sponsor. [(word, in how many posts)]"""
    if len(L) < 6:
        return []
    count = {}
    for p in L:
        for w in set(re.findall(r'(?<![#\w])@[\w.]{3,}|(?<=[a-z,] )[A-Z][A-Za-z]{3,}\b', p['text'])):
            count[w] = count.get(w, 0) + 1
    author = L[0]['author'].lower()
    return sorted([(w, n) for w, n in count.items() if n >= 0.4 * len(L) and not re.fullmatch(r'(?:Janu|Febru)ary|March|April|June|July|August|(?:Sept|Nov|Dec)ember|October|(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day|Christmas|London|York|America|English|TikTok|Instagram|YouTube', w) and w.lstrip('@').lower().rstrip('s.') not in author + 's'], key=lambda t: -t[1])[:3]


def account(folder, a):
    posts, asked = posts_of(folder), {h.lstrip('@').lower() for h in a.rest}
    with cf.ThreadPoolExecutor(24) as run:  # all covers of all accounts at once
        list(run.map(lambda p: picture(folder, p), [p for p in posts.values() if p['author'].lower() in asked and p['pictures'] and score(p) is not None]))
    for handle in a.rest:
        handle = handle.lstrip('@').lower()
        L = [p for p in posts.values() if p['author'].lower() == handle and score(p) is not None]
        if not any(h == handle for _, h in read_authors(folder)):
            print(f'\n@{handle}: no author page saved; what follows is only what the searches found')
        for platform in LETTER:
            mine = sorted([p for p in L if p['platform'] == platform], key=lambda p: p['date'] or '', reverse=True)
            if not mine:
                continue
            v = [score(p) for p in mine if age(p) is not None and age(p) >= 2 and not p['pinned']]
            mid = st.median(v) if v else 0
            print(f"\n@{handle} on {platform}: {mine[0]['followers']} followers, {len(mine)} posts read, median {mid:,.0f} {unit(platform)}. Newest first; the number after x is times that median.")
            sold = [p for p in mine if re.search(r'affiliate|commission|link in (?:my )?bio|use (?:my )?code|\bad\b|sponsor', p['text'], re.I)]
            if sold:
                print(f"  {len(sold)} of {len(mine)} captions point to a link, a code or say affiliate ({' '.join(p['id'] for p in sold[:6])}): this account does sell something")
            for w, n in names_in(mine):
                print(f'  its captions name {w} in {n} of {len(mine)} posts: is this account made to sell it? Then say so')
            ranked = [p for p in sorted(mine, key=lambda p: -score(p)) if p['pictures']]
            if ranked:
                with cf.ThreadPoolExecutor(12) as run:
                    got = list(run.map(lambda p: picture(folder, p), ranked))
                for n in range(0, len(ranked), 24):
                    board([(f"{p['id']}  {score(p):,}  x{score(p) / max(mid, 1):.1f}", f) for p, f in list(zip(ranked, got))[n:n + 24]], os.path.join(folder, 'raw', 'sheets', f"account-{platform}-{handle}{'' if n == 0 else '-' + str(n // 24 + 1)}.jpg"), 8, 236, 330)
                print('  ^ all its covers, best first. Name what each opens on, then let `split` count whether that is the difference')
            known = [('length', lambda p: p['seconds'] if p['kind'] == 'video' else None), ('pictures', lambda p: len(p['pictures']) if p['kind'] == 'photos' else None), ('words in the caption', lambda p: len(p['text'].split()))]
            settled = [p for p in mine if age(p) is not None and age(p) >= 3 and not p['pinned']]
            for name, of in known + [('form', None)]:
                if of is None:
                    a_, b_ = [p for p in settled if p['kind'] == 'photos'], [p for p in settled if p['kind'] == 'video']
                    sides = ('photos', 'video')
                else:
                    have = [p for p in settled if of(p)]
                    if len(have) < 6:
                        continue
                    cut = st.median(of(p) for p in have)
                    a_, b_ = [p for p in have if of(p) <= cut], [p for p in have if of(p) > cut]
                    sides = (f'{cut:g} or less', 'more')
                if len(a_) >= 3 and len(b_) >= 3:
                    x_, y_ = st.median(score(p) for p in a_), st.median(score(p) for p in b_)
                    if max(x_, y_) >= 2 * max(min(x_, y_), 1):
                        print(f'  counted already: by {name}, {sides[0]}: median {x_:,.0f} ({len(a_)}); {sides[1]}: {y_:,.0f} ({len(b_)})')
            for p in mine:
                print(f"  {p['id']:5} {p['date'][:10] if p['date'] else '?'}  {p['kind']:6} {score(p):>9,}  x{score(p) / max(mid, 1):<5.1f} {kept(p):>6} saves  {'pinned ' if p['pinned'] else ''}{brackets(p)}{' '.join(p['text'].split())[:100]}")


def brackets(p):
    return '[' + '; '.join(p['flags']) + '] ' if p['flags'] else ''


def kept(p):
    return p['saves'] if p['saves'] is not None else '?'


def form(p):
    """photos of how many pages: one sheet of paper and a carousel are not the same thing."""
    if p['kind'] != 'photos':
        return p['kind']
    n = len(p['pictures'])
    return 'photos, how many pages is not told' if n == 1 and '/video/' in p['url'] else f"photos, {n} {'page' if n == 1 else 'pages'}"


RECENT, SETTLED = 60, 3  # the last two months; a post younger than three days has not got what it will get
ORDER = ('go', 'try', 'no', 'few', 'seen', 'old')
RUN = ('uv run -q --python 3.12 --with pillow --with pillow-heif --with yt-dlp --with imageio-ffmpeg --with rapidocr-onnxruntime python ' if shutil.which('uv') else f'"{sys.executable}" ') + f'"{os.path.dirname(os.path.abspath(__file__))}/'


def user(folder):
    return load(os.path.join(folder, 'user.json'), {})


def recent(p):
    return age(p) is not None and SETTLED <= age(p) <= RECENT


def small(p, s):
    return p['followers'] is not None and p['followers'] < s['cap'] and score(p) is not None


def account_of(p):
    return p['platform'], p['author'].lower()


def lane(p):
    """Where a post competes. On TikTok a carousel and a video of the same thing do so differently that they are counted apart; elsewhere the platform is enough."""
    return f"tiktok-{'photos' if p['kind'] == 'photos' else 'video'}" if p['platform'] == 'tiktok' else p['platform']


LANE = {'tiktok-photos': 'TikTok carousels', 'tiktok-video': 'TikTok videos', 'instagram': 'Instagram', 'x': 'X', 'threads': 'Threads', 'youtube': 'YouTube'}


def owned(folder):
    return {(f, str(h).lstrip('@').lower()) for x in load(os.path.join(folder, 'peers.json'), []) if x.get('own') for f, hs in (x.get('accounts') or {}).items() for h in (hs if isinstance(hs, list) else [hs]) if h}


def sorted_posts(folder):
    """classes.json and what the sorting agents wrote, put together: ({class: [ids]}, {id: other language, off topic, alone}, the file)."""
    book = load(os.path.join(folder, 'classes.json'), {})
    into, aside = {str(c['id']): list(dict.fromkeys(c.get('posts') or [])) for c in book.get('classes', [])}, {}
    for name in ('other_language', 'off_topic', 'alone'):
        aside.update({i: name for i in book.get(name) or []})
    taken = {i for ids in into.values() for i in ids} | set(aside)
    for path in sorted(glob.glob(os.path.join(folder, 'raw', 'placed-*.json'))):
        for i, k in (load(path) or {}).items():
            k = str(k)
            if i in taken:
                continue
            taken.add(i)
            if k in into:
                into[k].append(i)
            else:
                aside[i] = {'lang': 'other_language', 'off': 'off_topic'}.get(k, 'alone')
    for k, gone in (book.get('not_in') or {}).items():  # taken out again after a look at the pages
        into[k] = [i for i in into.get(k, []) if i not in gone]
        aside.update({i: 'alone' for i in gone})
    return into, aside, book


def read_as(folder, p, have, page, caption):
    """A post as a line to sort it by: the words on its first page, and its caption when that is something else."""
    seen, said = ' '.join(first_page(p, have).split()), ' '.join(p['text'].split())
    return f"PAGE: {seen[:page] or '-'}" + ('' if seen == said else f' | CAPTION: {said[:caption]}')


def hot(folder, a):
    """Every post that took off on a small account within the year, with the words on its first page: what the classes are made of."""
    posts, s = posts_of(folder), settings(folder, a)
    into, aside, _ = sorted_posts(folder)
    done, own = {i for ids in into.values() for i in ids} | set(aside), owned(folder)
    L = [p for p in posts.values() if viral(p, s['cap']) and not p['flags'] and p['id'] not in done and account_of(p) not in own and age(p) is not None and (age(p) <= s['days'] or this_season(p))]
    with cf.ThreadPoolExecutor(24) as run:
        list(run.map(lambda p: picture(folder, p), [p for p in L if p['pictures']]))
    have = read_words(folder, [os.path.join(folder, 'raw', 'pictures', f"{p['id']}-1.jpg") for p in L])
    L.sort(key=lambda p: (min(p['terms'] or ['~']), p['platform'], -reach(p)))  # what one search brought stands together
    parts = [L[k:k + 170] for k in range(0, len(L), 170)]
    for n, part in enumerate(parts, 1):
        with open(os.path.join(folder, 'raw', f'hot-{n}.txt'), 'w', encoding='utf-8') as f:
            for p in part:
                f.write(f"{p['id']}{' NEW' if recent(p) else ''} [{form(p)}] {read_as(folder, p, have, 230, 110)}\n")
    print(f"{len(L)} posts took off on small accounts and are in no class yet; {sum(map(recent, L))} of them in the last two months (NEW). Read them all and write classes.json:")
    for n in range(1, len(parts) + 1):
        print('  ' + os.path.join(os.path.abspath(folder), 'raw', f'hot-{n}.txt'))


def classes(folder, a=None):
    """Is every post that took off in one place, and which classes are worth searching again?"""
    posts, s = posts_of(folder), settings(folder)
    into, aside, book = sorted_posts(folder)
    L = {str(c['id']): c for c in book.get('classes', [])}
    if not L:
        sys.exit('classes.json has no classes yet')
    bad, seen = [], {}
    for k, ids in into.items():
        for i in ids:
            if i not in posts:
                bad.append(f'{k}: no such post {i}')
            elif i in seen:
                bad.append(f'{i} is in {seen[i]} and in {k}')
            seen[i] = k
    for k, c in L.items():
        if not re.fullmatch(r'k\d+', k):
            bad.append(f'{k}: ids are k1, k2, k3 ...')
        bad += [f'{k}: {part} is missing' for part in ('name', 'is', 'says') if not c.get(part)]
        if re.search(r'\s?[/／]\s?(?!\d)|\bor\b', str(c.get('name'))):
            bad.append(f"{k}: {c['name']!r} holds two kinds: split it, or name the one thing they share")
        if re.search(r'(?<![A-Za-z第])(?<!第 )(?<!on )[XN](?![A-Za-z])(?! ?上)', f"{c.get('name')} {c.get('says', '')}"):
            bad.append(f"{k}: {c['name']!r} has a letter for a number in it: say it as one would to a friend (how much, several; 多少, 几个)")
    own = owned(folder)
    lost = [] if glob.glob(os.path.join(folder, 'raw', 'placed-*.json')) else [p['id'] for p in posts.values() if viral(p, s['cap']) and not p['flags'] and p['id'] not in seen and p['id'] not in aside and account_of(p) not in own and age(p) is not None and (age(p) <= s['days'] or this_season(p))]
    if lost:
        bad.append(f"took off on a small account and in no class, off_topic, other_language or alone: {' '.join(lost)}")
    go, once = candidates(folder, posts, into)
    print(f"{len(L)} classes, {len(seen)} posts in them; alone {sum(v == 'alone' for v in aside.values())}, off topic {sum(v == 'off_topic' for v in aside.values())}, another language {sum(v == 'other_language' for v in aside.values())}")
    for k, c in sorted(L.items(), key=lambda t: -now_hot(posts, into[t[0]], s)):
        n = now_hot(posts, into[k], s)
        print(f"  {k} {c.get('name')}: {len({account_of(posts[i]) for i in into[k] if i in posts and small(posts[i], s)})} small accounts, {n} of them in the last two months{'  -> searched again' if k in go else '  -> searched once: does it take off now?' if k in once else ''}")
        said = x_only(posts, into[k])
        if k in go + once and len(set(c.get('x' if said else 'search') or [])) < (4 if said else 5):
            bad.append(f"{k}: {'x needs four different phrases of two or three words' if said else 'search needs five wordings as they stand on such first pages, off five posts, no two with the same main words'}")
    print('Neighbours: go through the names two by two. When the post of one becomes the post of the other by another number, job, city or year, they are one class: merge them now, before the search.')
    for x in bad:
        print('FIX  ' + x)
    return bad


def now_hot(posts, ids, s):
    return len({account_of(posts[i]) for i in ids if i in posts and viral(posts[i], s['cap']) and not posts[i]['flags'] and age(posts[i]) <= RECENT})


def candidates(folder, posts, into):
    """Which classes are searched again. In full: at least two small accounts took off with it in the last two months. Once, to see whether it still
    does: five or more took off with it within the year and hardly one lately, since the first round brings mostly old posts; or the one that did lately has
    fewer than a thousand followers, the best sign there is that it needs none."""
    s = settings(folder)
    lately = {k: now_hot(posts, ids, s) for k, ids in into.items()}
    year = {k: len({account_of(posts[i]) for i in ids if i in posts and small(posts[i], s) and viral(posts[i], s['cap']) and not posts[i]['flags']}) for k, ids in into.items()}
    bare_ = {k for k, ids in into.items() if len(ids) > 1 and any(i in posts and small(posts[i], s) and posts[i]['followers'] < 1000 and viral(posts[i], s['cap']) and not posts[i]['flags'] and age(posts[i]) <= RECENT for i in ids)}
    return ([k for k in sorted(into, key=lambda k: -lately[k]) if lately[k] >= 2][:12],
            [k for k in sorted(into, key=lambda k: (k not in bare_, -year[k])) if lately[k] < 2 and (year[k] >= 5 or k in bare_)][:6])


def searched_again(folder, into):
    """(searched again in full, searched once, all that were there when the last list was made). The list stays as it was made: later counts do not change it."""
    kept_ = load(os.path.join(folder, 'raw', 'again.json'), {})
    return kept_.get('picked', []), kept_.get('once', []), kept_.get('known', [])


def due(folder, posts, into):
    """What is still to be searched: classes added since the last list, and one looked at once that turned out to take off on several, with too few posts to say more; and, once, one that was passed over and that three or more took off with by now."""
    (full, once), (picked, looked, known), s = candidates(folder, posts, into), searched_again(folder, into), settings(folder)
    thin = lambda k: len({account_of(posts[i]) for i in into[k] if i in posts and small(posts[i], s) and recent(posts[i])}) < 5
    new = [k for k in full if k not in known or k in looked and thin(k)]
    late = sorted([k for k in into if k not in picked + looked + new and now_hot(posts, into[k], s) > 2], key=lambda k: -now_hot(posts, into[k], s))
    return new, list(dict.fromkeys([k for k in once if k not in known] + late[:3]))


def x_only(posts, ids):
    """A kind that took off in words alone is searched where words are posted."""
    hits = [posts[i]['platform'] for i in ids if i in posts and viral(posts[i])]
    return bool(hits) and set(hits) <= {'x', 'threads'} and 'x' in hits


def class_calls(folder):
    """For each class: search it again in several wordings, as recent as the platform allows, so that the flat ones are seen too. One wording alone decides
    the count (of two words for the same thing one brought 7 of 7, the other 1 of 11), so many wordings, a page or two of each."""
    posts, plan = posts_of(folder), load(os.path.join(folder, 'searches.json')) or {}
    into, _, book = sorted_posts(folder)
    (picked, looked, known), (full, once) = searched_again(folder, into), due(folder, posts, into)
    if full or once:
        picked, looked = picked + full, [k for k in looked if k not in full] + once
        dump(os.path.join(folder, 'raw', 'again.json'), {'picked': picked, 'once': looked, 'known': list(dict.fromkeys(known + list(into)))})
    day = lambda n: f'{NOW - dt.timedelta(days=n):%Y-%m-%d}'
    out = []
    for c in sorted([c for c in book.get('classes', []) if str(c['id']) in picked + looked], key=lambda c: (picked + looked).index(str(c['id']))):
        k, words, calls = str(c['id']), list(dict.fromkeys(c.get('search') or []))[:5], []
        short, hits = k in looked, [lane(posts[i]) for i in into[k] if i in posts and viral(posts[i]) and posts[i]['platform'] == 'tiktok']
        film = hits.count('tiktok-video') / len(hits) if hits else 0.5  # what takes off there: only carousels 0, only videos 1
        for platform, tool_, pages in (('tiktok', 'tiktok-photo-search', () if film > 0.75 else (1, 1, 1, 1) if short else (2, 2, 2, 1, 1)), ('instagram', 'instagram-reels-search', (1, 1, 1))):
            if platform not in plan.get('main', []) or 'x' in plan['main'] and x_only(posts, into[k]) or short and platform == 'instagram' and 'tiktok' in plan['main']:
                continue
            for q, many in zip(words, pages):
                name = f'search-{platform}-{k}-{slug(q)}'
                for n in range(many):
                    before = name + ('' if n == 1 else f'~{n}') + '.json'
                    calls.append((tool_, {'query': q, **({'images': 'all'} if platform == 'tiktok' else {}), **({'page_token': f'next_page_token from {before}'} if n else {})}, name + (f'~{n + 1}' if n else '') + '.json'))
            if platform == 'tiktok' and film > (0.5 if short else 0.25):
                calls += [('tiktok-video-search', {'query': q, 'date_posted': 'last-3-months'}, f'search-tiktok-{k}-{slug(q)}~video.json') for q in words[:2 if film > 0.75 and not short else 1]]
        if 'x' in plan.get('main', []):
            for q in list(dict.fromkeys(c.get('x') or []))[:4]:
                calls += [('x-search', {'query': f'{q} since:{day(a_)} until:{day(b_)}', 'sort': 'Top'}, f'search-x-{k}-{slug(q)}~{n}.json') for n, (a_, b_) in enumerate(((60, 31), (31, 3)), 1)]
        if 'youtube' in plan.get('main', []):
            calls += [('youtube-search', {'query': q, 'uploaded': 'this-month'}, f'search-youtube-{k}-{slug(q)}.json') for q in words[:3]]
        out += [[c for c in calls if c[2].split('-')[1] == f] for f in LETTER]  # a page needs the one before it, so a platform's calls stay in one hand
    return out


def place(folder, a):
    """What the searches brought since, divided among agents who say which class each belongs to. They do not see how far it went."""
    posts, s = posts_of(folder), settings(folder)
    into, aside, book = sorted_posts(folder)
    done, own, many = {i for ids in into.values() for i in ids} | set(aside), owned(folder), {}
    open_ = 'youtube' not in one_sided(folder)  # read whole: its search does not say who is small, so the posts are placed first and only those who posted one of the kinds are looked up
    maybe = lambda p: small(p, s) or open_ and p['platform'] == 'youtube' and p['followers'] is None and score(p) is not None
    todo = []
    for p in sorted(posts.values(), key=lambda p: -(reach(p) or 0)):
        if p['id'] in done or p['flags'] or not maybe(p) or account_of(p) in own or not (recent(p) or viral(p, s['cap']) and age(p) is not None and age(p) <= s['days']):
            continue
        many[account_of(p)] = many.get(account_of(p), 0) + 1
        if many[account_of(p)] <= 12:
            todo.append(p)
    if not todo:
        print('Every recent post of a small account has its place. Go on: posts.py verdict')
        return
    with cf.ThreadPoolExecutor(24) as run:
        list(run.map(lambda p: picture(folder, p), [p for p in todo if p['pictures'] and p['platform'] not in LIKES]))
    have = read_words(folder, [os.path.join(folder, 'raw', 'pictures', f"{p['id']}-1.jpg") for p in todo])
    todo.sort(key=lambda p: (min(p['terms'] or ['~']), p['id']))  # by search, not by plays: nobody is to sort by success
    n = max(1, min(8, -(-len(todo) // 90)))
    size, raw = -(-len(todo) // n), os.path.join(os.path.abspath(folder), 'raw')
    first = 1 + max([int(re.search(r'placed-(\d+)', f).group(1)) for f in glob.glob(os.path.join(raw, 'placed-*.json'))] or [0])
    card = '\n'.join(f"{c['id']}  {c['name']}\n    is one when: {c['is']}" + (f"\n    is not one: {c['not']}" if c.get('not') else '') for c in book['classes'])
    lang = user(folder).get('market', 'English')
    print(f'{len(todo)} posts to place. Start {n} agents together, in one message, in the background, each with this one line:')
    for k in range(n):
        path = os.path.join(raw, f'place-{first + k}.txt')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(f'''Say for every post below which class it belongs to. Read it by what stands on its first page (PAGE; words lose their spaces there), then by its caption. When both leave it open, look at the picture: {raw}/pictures/<id>-1.jpg.
Write {raw}/placed-{first + k}.json, one entry for each id and no other text: {{"t12": "k3", "t15": "-"}}
  k1, k2 ...  its first page does what the class says. A post on the same subject, told in another way, is not one. Another number, job, city or year is still the same class.
  "-"     on the field, and of no class here
  "off"   nothing to do with the field ({user(folder).get('field') or 'see the classes'})
  "lang"  its first page is in another language than {lang}
Never force one in: most belong to none. Decide by reading, not with a script. Nothing else is asked of you.

CLASSES
{card}

POSTS
''')
            for p in todo[k * size:(k + 1) * size]:
                f.write(f"{p['id']} [{form(p)}] {read_as(folder, p, have, 240, 130)}\n")
        print(f'  Read {path} and do what it says.')
    print(manners(folder))


def manners(folder):
    """The last line a step prints: what is written to the user next is in their language."""
    lang = str(user(folder).get('lang') or 'en')
    return '（接下来写给用户的每一句都用中文；助手一个个回来时不用说话，等全部回来再说。）' if lang.startswith('zh') else f"(Every line to the user is in their language: {lang}. While agents come back one by one, say nothing.)"


def one_sided(folder):
    """The platforms where only the ones that took off are seen: Threads' search brings nothing else, and where a platform is only tested the followers of the flat ones are not looked up."""
    return {'threads'} | ({'youtube'} - set((load(os.path.join(folder, 'searches.json')) or {}).get('main', [])))


def pushers(posts, book):
    """The accounts that push an app or a product: one such post, and none of theirs says what anybody else can expect."""
    return {account_of(posts[i]) for i in book.get('sells') or [] if i in posts}


def other_posts(posts, s, aside, push, keep, kind):
    """What small accounts got in each lane with their other posts on the subject in the last two months, those of the kind (its ids) left out: [accounts, of them took off].
    An account that posted both is in both counts, and here with what its other posts got: taking the kind's count from everybody's would lose it.
    On YouTube only the other kinds are counted: of the posts of no kind just the ones that went far were looked up."""
    seen = {}
    for p in posts.values():
        if p['id'] not in kind and small(p, s) and recent(p) and not p['flags'] and aside.get(p['id']) not in ('off_topic', 'other_language', 'alone' if p['platform'] == 'youtube' else '') and (keep or account_of(p) not in push):
            k = (account_of(p), lane(p))
            seen[k] = seen.get(k, False) or bool(viral(p, s['cap']))
    return {f: [sum(k[1] == f for k in seen), sum(v for k, v in seen.items() if k[1] == f)] for f in LANE}


def heat(half):
    """half is [accounts, took off] of the older month and of the newer one. Down: those who came later hardly took off any more, or three and more came and none did. Up: twice as many post it and twice as many take off."""
    if half[1] >= 3 and (half[2] >= 5 and half[3] / half[2] <= half[1] / half[0] / 2 or half[2] >= 3 and not half[3]):
        return 'down'
    return 'up' if half[3] >= 4 and half[2] >= 2 * max(half[0], 1) and half[3] >= 2 * max(half[1], 1) else None


def lately(half):
    """Somebody took off with it in the newer month too. On YouTube, searched one month back, the two months are not told apart."""
    return half[3] > 0 or not any(half)


def weigh(n, hits, others, half):
    """One kind in one lane, set against what the other posts of small accounts got there in the same two months. The share that took off says little
    by itself, since a search shows the flat ones only in part, and by another part in every lane; set against the rest of the same lane it says which kind does better.
    Still takes off: eight accounts or more posted it, half as many again took off as usual, three accounts more at least, and in the newer month somebody still did and it has not gone cold.
    Not now: fewer than half of what is usual there, or no more than one in five where that is no more than usual either."""
    if n < 5:
        return 'few', None
    norm = n * others[1] / others[0] if others[0] >= 15 else None
    if n >= 8 and norm is not None and hits >= 1.5 * norm and hits - norm >= 3 and lately(half) and heat(half) != 'down':
        return 'go', norm
    if (hits + 1) / n <= 0.2 and (norm is None or hits < 1.5 * norm) or norm is not None and hits < norm / 2:
        return 'no', norm
    return 'try', norm


def leaning(L, on, rate, said, cap):
    """A kind of the first group that hangs on one wording. Without the search that brought most of its hits, does it still take off half as often again as other posts do (rate)?
    None when it does, on five accounts or more or with three that took off; else that wording and what came with it and without it: {'said': ..., 'with': [accounts, of them took off], 'without': the same}.
    A wording is one wherever it was searched: in the first round, for this kind or for another. said tells what each search asked for."""
    came, asked = {}, {}
    for q in said.values():
        asked.setdefault(slug(q), q)
    one = lambda t: slug(said[t]) if t in said else re.sub(r'^k\d+-', '', t)
    for p in L:
        if recent(p) and lane(p) == on and p['searched']:
            for t in {one(re.sub(r'(~\d+|~video)+$', '', t)) for t in p['terms']}:  # the pages of a search are one wording
                who = came.setdefault(t, {})
                who[account_of(p)] = who.get(account_of(p), False) or viral(p, cap)
    if not came:
        return None
    top, rest = max(came, key=lambda t: (sum(came[t].values()), -len(came[t]), t)), {}
    for t in came:
        for who, took in came[t].items() if t != top else ():
            rest[who] = rest.get(who, False) or took
    if (len(rest) >= 5 or sum(rest.values()) >= 3) and sum(rest.values()) >= 1.5 * rate * len(rest):
        return None
    return {'said': asked.get(top) or top.replace('-', ' '), 'with': [len(came[top]), sum(came[top].values())], 'without': [len(rest), sum(rest.values())]}


def verdicts(folder):
    """Each class, judged by the small accounts that posted it in the last two months. One account counts once, however often it posted.
    What pushes an app or a product ("sells" in classes.json) is not counted and said beside the count; for a product it is, since that is what its maker is about to do."""
    posts, s = posts_of(folder), settings(folder)
    into, aside, book = sorted_posts(folder)
    picked, out, blind = searched_again(folder, into)[0], [], one_sided(folder)
    push, keep = pushers(posts, book), user(folder).get('mode') == 'product'
    plan = load(os.path.join(folder, 'searches.json')) or {}
    said = {**{slug(q): q for part in ('same', 'lines', 'x') for q in plan.get(part) or []}, **{f"{c['id']}-{slug(q)}": q for c in book.get('classes', []) for q in (c.get('search') or []) + (c.get('x') or [])}}
    for c in book.get('classes', []):
        k = str(c['id'])
        L = [posts[i] for i in into[k] if i in posts and small(posts[i], s) and not posts[i]['flags']]
        ads = [p for p in L if account_of(p) in push and recent(p)]
        L = [p for p in L if keep or account_of(p) not in push]
        best, each = {}, {}  # its best post stands for an account, over all and in each lane
        for p in L:
            for book_, key in ((best, account_of(p)), (each, (account_of(p), lane(p)))):
                if recent(p) and (key not in book_ or reach(p) > reach(book_[key])):
                    book_[key] = p
        by = {f: [sum(w[1] == f for w in each), sum(w[1] == f and viral(p, s['cap']) for w, p in each.items())] for f in LANE if any(w[1] == f for w in each)}
        month = {}  # the older month and the newer one, each counted for itself: an account that posted in both is in both. YouTube is searched one month back, so nothing is said of an older one there
        for p in L:
            if recent(p) and p['platform'] != 'youtube':
                key = (account_of(p), lane(p), 0 if age(p) > RECENT / 2 else 2)
                month[key] = month.get(key, False) or viral(p, s['cap'])
        half = {f: [0, 0, 0, 0] for f in by}
        for (_, f, j), took in month.items():
            half[f][j], half[f][j + 1] = half[f][j] + 1, half[f][j + 1] + took
        rest = other_posts(posts, s, aside, push, keep, set(into[k]))
        seen_ = {f: weigh(*by[f], rest[f], half[f]) for f in by if f not in blind}
        spot, norm = {f: v[0] for f, v in seen_.items()}, {f: v[1] for f, v in seen_.items()}
        more = lambda f: by[f][1] - norm[f] if norm[f] is not None else 0  # how many more took off than usual
        told = [f for f in spot if spot[f] != 'few']
        fair = [f for f in told if by[f][0] * 4 >= max(by[g][0] for g in told)]  # five accounts here do not outweigh fifty there
        on = min(fair, key=lambda f: (ORDER.index(spot[f]), -more(f), -by[f][0]), default=None)  # what the verdict is about: where it does best
        # Where few post it next to another lane, the kind is not judged by that lane. But when it does no better where most post it, and there half as
        # many again took off, three more at least, and the newer month has some too and has not gone cold, that is said: of that lane, and never as more than "may".
        aside_ = None
        if on and not (spot[on] == 'go' or spot[on] == 'try' and (norm[on] is None or by[on][1] >= 1.5 * norm[on])):
            lifts = [f for f in told if f not in fair and spot[f] != 'no' and norm[f] is not None and by[f][1] >= 1.5 * norm[f] and more(f) >= 3 and lately(half[f]) and heat(half[f]) != 'down']
            if lifts:
                aside_, on = on, max(lifts, key=lambda f: (more(f), by[f][0]))
        n, hits = by[on] if on else [len(best), sum(viral(p, s['cap']) for p in best.values())]
        t = 'try' if aside_ else spot[on] if on else 'old' if hits < 2 and k not in picked else 'seen' if hits >= 2 and set(by) <= blind else 'few'
        earlier = {}
        for p in L:
            if age(p) > RECENT and viral(p, s['cap']) and not (account_of(p) in best and viral(best[account_of(p)], s['cap'])) and (account_of(p) not in earlier or reach(p) > reach(earlier[account_of(p)])):
                earlier[account_of(p)] = p
        ads = [p for p in ads if on in (None, lane(p))]
        lean = leaning(L, on, norm[on] / n, said, s['cap']) if t == 'go' else None
        out.append({'id': k, 'name': c['name'], 'sells': [len({account_of(p) for p in ads}), len({account_of(p) for p in ads if viral(p, s['cap'])})], 'says': c.get('says', ''), 'tier': t, 'lean': lean, 'usual': norm[on] if on else None, 'more': more(on) if on else 0, 'half': half[on] if on else [0, 0, 0, 0], 'heat': heat(half[on]) if on else None, 'on': on, 'most': aside_, 'n': n, 'hits': hits, 'by': by, 'now': [p['id'] for p in sorted((each if on else best).values(), key=lambda p: -reach(p))], 'earlier': [p['id'] for p in earlier.values()],
                    'season': len({account_of(p) for p in L if coming(p) and viral(p, s['cap'])}), 'posts': [p['id'] for p in L]})
    out.sort(key=lambda v: (ORDER.index(v['tier']), bool(v['lean']), -v['more'], -v['hits'], -v['hits'] / max(v['n'], 1), -len(v['earlier'])))
    return out


def inside(folder, posts, v):
    """What comes after the first page of a class's carousels, on one picture: a page from the middle and the last one. Those of the lane it is judged by come first."""
    L = [sorted([posts[i] for i in v[part] if posts[i]['kind'] == 'photos' and len(posts[i]['pictures'] or []) > 2], key=lambda p: lane(p) != v['on']) for part in ('now', 'earlier')]
    turn = [(p, n) for p in L[0][:24] + L[1][:12] for n in (len(p['pictures']) // 2 + 1, len(p['pictures']))]
    if not turn:
        return None
    path = os.path.join(folder, 'raw', 'sheets', f"{v['id']}-inside.jpg")
    with cf.ThreadPoolExecutor(24) as run:
        got = list(run.map(lambda t: picture(folder, *t), turn))
    board([(f"{p['id']}{' *' if viral(p) else ''}  page {n} of {len(p['pictures'])}", f) for (p, n), f in zip(turn, got)], path, 10, 190, 270, quiet=True)
    return path


def fronts(folder, posts, v):
    """The first pages of a class of the first group, on one picture: what the name says is checked against them."""
    turn = [p for p in (posts[i] for i in v['now']) if p['pictures']][:60]
    if len(turn) < 2:
        return None
    path = os.path.join(folder, 'raw', 'sheets', f"{v['id']}-first.jpg")
    with cf.ThreadPoolExecutor(24) as run:
        got = list(run.map(lambda p: picture(folder, p), turn))
    board([(f"{p['id']}{' *' if viral(p) else ''}", f) for p, f in zip(turn, got)], path, 12, 190, 300, quiet=True)
    return path


def sides(posts, v, cap):
    """What a class is judged by when it is taken apart: one post for each small account, up to 24 that took off, this season's first, and up to 24 hardly anybody saw."""
    mine = list({account_of(p): p for p in sorted([posts[i] for i in v['now']], key=lambda p: (lane(p) == v['on'], reach(p)))}.values())  # the post where the kind does best, if the account has one there
    mine.sort(key=lambda p: (lane(p) != v['on'], -reach(p)))
    up = [p for p in mine if viral(p, cap)] + sorted([posts[i] for i in v['earlier']], key=age)
    return up[:24], sorted([p for p in mine if (reach(p) or 0) < 10000], key=lambda p: (lane(p) != v['on'], reach(p)))[:24]


def said_of(folder):
    """{id: one line in the user's language on what a post tells}"""
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, 'raw', 'said-*.json'))):
        out.update({str(i): str(t) for i, t in (load(path) or {}).items()})
    return out


def group(v):
    """Where the report puts a kind. 1: it takes off more easily than other posts. 2: it may: at least two took off, and set against other posts, where that can be done, half as many again.
    3: set against them, it does not. 4: it hardly took off lately: one small account at most, too little to set against anything."""
    if v['tier'] == 'go':
        return 1
    if v['usual'] is not None and v['hits'] < 1.5 * v['usual']:
        return 3
    return 2 if v['hits'] > 1 else 4


def first_two(v):
    """A kind the report takes apart and gives a trial for. Whether there is enough to say so (eight accounts, three more, one that took off in the last month, a month not gone cold) only decides which of the two groups it stands in."""
    return group(v) < 3


def chosen(folder):
    """The kinds taken apart page by page: every kind of the first two groups, ten at most. What the user can or cannot do removes none of them."""
    return [v for v in verdicts(folder) if first_two(v)][:10]


GROUP = {1: 'GROUP 1, takes off more easily than other posts', 2: 'GROUP 2, may take off more easily, not enough to be sure', 3: 'group 3, does not take off more easily', 4: 'group 4, hardly took off on small accounts in the last two months'}
NOTE = {'few': 'too few accounts posted it', 'seen': 'the flat ones cannot be seen there', 'old': 'hardly anybody posted it lately'}


def verdict(folder, a):
    posts, have = posts_of(folder), written(folder)
    waiting = [f for f in glob.glob(os.path.join(folder, 'raw', 'place-*.txt')) if not os.path.exists(f.replace('place-', 'placed-')[:-4] + '.json')]
    if waiting:
        print('NOT PLACED YET: ' + ', '.join(map(os.path.basename, waiting)))
    n, where = ask_first(folder, posts, settings(folder))
    if n > 5 and not waiting:
        print(f'NOT COUNTED YET: who is small among {n} accounts on {where} whose posts were placed. `handout`, start its agents, then verdict again. Asked for already, and no answer? Then go on without them.')
    V = verdicts(folder)
    for v in V:
        print(f"\n{v['id']} {v['name']}  {GROUP[group(v)]}{' (' + NOTE[v['tier']] + ')' if v['tier'] in NOTE else ''}{' on ' + LANE[v['on']] if v['on'] else ''}: {v['n']} small accounts posted it in the last two months, {v['hits']} took off" + (f", of the other posts there about {v['usual']:.0f} of {v['n']} do" if v['usual'] is not None else '') + (f"; the month before {v['half'][0]}/{v['half'][1]}, the last month {v['half'][2]}/{v['half'][3]}{', COOLING' if v['heat'] == 'down' else ''}" if any(v['half']) else '') + (f"; most post it on {LANE[v['most']]}, where it does no better than other posts, so this is group 2 at most" if v['most'] else '') + (' (' + ', '.join(f'{LANE[f]} {n}/{h}' for f, (n, h) in v['by'].items()) + ')' if v['by'] else '') + (f"; took off on {v['season']} in the weeks ahead a year ago" if v['season'] > 1 else '') + (f"; HANGS ON ONE WORDING: “{v['lean']['said']}” brought {v['lean']['with'][0]} accounts, {v['lean']['with'][1]} took off, the other wordings {v['lean']['without'][0]}, {v['lean']['without'][1]} took off (the report says so)" if v['lean'] else ''))
        if first_two(v):
            for i in v['now'][:14]:
                p = posts[i]
                print(f"    {i}{' *' if viral(p) else ''}  {score(p):,}  @{p['author']} {p['followers']}  {p['date'][:10]}  {form(p)}  {' '.join(cover_words(folder, p, have).split())[:110]}")
    shown = {v['id'] for v in chosen(folder)}
    with cf.ThreadPoolExecutor(3) as run:
        seen = [f for f in run.map(lambda v: inside(folder, posts, v), [v for v in V if v['id'] in shown]) if f]
        first = [f for f in run.map(lambda v: fronts(folder, posts, v), [v for v in V if v['tier'] == 'go']) if f]
    if first:
        print('\nThe first pages of the kinds of group 1: ' + ', '.join(first))
    if seen:
        print('\nLook inside, a middle page and the last one of every carousel, a sheet for each kind the report takes apart: ' + ', '.join(seen) + '\n  No other kind is looked inside. Every id that pushes something, taken off or not, goes into "sells" of classes.json: an app named, the screens of one and the same app on several accounts, a template or a code. One such post takes the whole account out. Then run verdict again: the counts change.')
    _, aside, book = sorted_posts(folder)
    if seen and not isinstance(book.get('sells'), list):
        print('FIX  classes.json: "sells" is missing ([] when nothing on these pictures pushes anything)')
    print(f'\nThe report takes apart: {" ".join(sorted(shown, key=lambda k: int(k[1:]) if k[1:].isdigit() else 0)) or "none"} (every kind of groups 1 and 2, ten at most).')
    print('\n* took off. Read the lines under the kinds of groups 1 and 2: a post that is not what the name says goes into "not_in" of classes.json ({"k3": ["t12"]}), and verdict is run again.')
    print(manners(folder))


def apart(folder, a):
    """A brief for each class that is taken apart: one agent each, all at once."""
    posts, s, have, L, me = posts_of(folder), settings(folder), written(folder), chosen(folder), user(folder)
    here = os.path.abspath(folder)
    os.makedirs(os.path.join(folder, 'apart'), exist_ok=True)
    if not L:
        print('No class to take apart.')
        return
    push = pushers(posts, sorted_posts(folder)[2])
    print('Start these agents together, in one message, in the background, each with its one line:')
    for v in L:
        up, down = sides(posts, v, s['cap'])
        for name, M in (('hits', up), ('flat', down)):
            with cf.ThreadPoolExecutor(24) as run:
                got = list(run.map(lambda p: picture(folder, p), M))
            if M:
                board([(f"{p['id']}  {score(p):,}  @{p['author'][:13]}", f) for p, f in zip(M, got)], os.path.join(folder, 'raw', 'sheets', f"{v['id']}-{name}.jpg"), 8, 236, 330, quiet=True)
        inside(folder, posts, v)
        row = lambda p: f"  {p['id']}  {score(p):,} {unit(p['platform'])}, {p['followers']} followers, {p['comments'] or 0} comments, {p['date'][:10]}, {form(p)}{', %.0f s' % p['seconds'] if p.get('seconds') else ''}, @{p['author']}{'  PUSHES A PRODUCT' if account_of(p) in push else ''}  PAGE: {' '.join(cover_words(folder, p, have).split())[:420 if p['platform'] in LIKES else 260]}"
        text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'take-apart.md'), encoding='utf-8').read()
        fill = {'ID': v['id'], 'NAME': v['name'], 'DIR': here, 'POSTS': RUN + 'posts.py"', 'REPORT': RUN + 'report.py"', 'LANG': me.get('lang', 'en'), 'MARKET': me.get('market', 'English'), 'N': str(v['n']), 'HITS': str(v['hits']), 'ON': ' on ' + LANE[v['on']] if v['on'] else '', 'USUAL': f" Of the other posts of small accounts there, about {v['usual']:.0f} of {v['n']} take off." if v['usual'] is not None else '',
                'USER': json.dumps({k: me[k] for k in ('mode', 'field', 'product', 'about', 'cannot', 'has') if me.get(k)}, ensure_ascii=False),
                'UP': '\n'.join(map(row, up)), 'DOWN': '\n'.join(map(row, down)) or '  none was found'}
        for k, t in fill.items():
            text = text.replace('{{' + k + '}}', t)
        path = os.path.join(here, 'raw', f"apart-{v['id']}.txt")
        open(path, 'w', encoding='utf-8').write(text)
        print(f'  Read {path} and do what it says.')
    # one line in the user's language for every post the report shows
    raw, V = os.path.join(here, 'raw'), verdicts(folder)
    told = said_of(folder)
    need = [i for i in dict.fromkeys(i for v in V for i in v['now'] + v['earlier'] if v['tier'] in ('go', 'try', 'seen') or viral(posts[i], s['cap'])) if i not in told]
    parts = [need[k:k + 90] for k in range(0, len(need), 90)]
    first = 1 + len(glob.glob(os.path.join(raw, 'said-*.json')))
    for n, ids in enumerate(parts, first):
        path = os.path.join(raw, f'say-{n}.txt')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(f"""Say of each post below in one line what it tells, in {me.get('lang', 'en')}, for somebody who sees its cover and cannot read it: one whole sentence as you would say it to a friend, never a headline with the small words cut out, under {'30 characters, with a space between a number or a Latin word and the Chinese next to it' if str(me.get('lang')).startswith('zh') else '14 words'}, its own numbers and joke included, no "this post". Everyday words; never he or she of the author. Read it, do not script it.
Write {raw}/said-{n}.json, one entry for each id and nothing else: {{"t12": "..."}}

""" + '\n'.join(f"{i} {read_as(folder, posts[i], have, 260, 160)}" for i in ids))
        print(f'  (small fast model) Read {path} and do what it says.')
    print(manners(folder))


def tool(*names):
    return next((shutil.which(n) for n in names if shutil.which(n)), None)


def frames(folder, p):
    """Twelve frames of a video with their seconds, thick at both ends; None when it cannot be opened."""
    base = os.path.join(folder, 'raw', 'pictures')
    os.makedirs(base, exist_ok=True)
    got = sorted(glob.glob(os.path.join(base, f"{p['id']}-f*.jpg")))
    if got:
        return got
    video = os.path.join(base, f"{p['id']}.mp4")
    loader = [tool('yt-dlp')] if tool('yt-dlp') else [sys.executable, '-m', 'yt_dlp'] if importlib.util.find_spec('yt_dlp') else None
    ff = tool('ffmpeg')
    if ff and subprocess.run([ff, '-version'], capture_output=True).returncode:
        ff = None
    if not ff:
        try:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            pass
    if not ff:
        return None
    if not os.path.exists(video) and p.get('video'):  # the file itself, as the search gave it; the page is only opened when that link is gone
        fetch(p['video'], video)
    if not os.path.exists(video) and loader:
        try:
            subprocess.run([*loader, '-q', '--no-warnings', '-f', 'mp4', '-o', video, p['url']], capture_output=True, timeout=90)
        except subprocess.TimeoutExpired:
            return None
    if not os.path.exists(video):
        return None
    told = re.search(r'Duration: (\d+):(\d+):([\d.]+)', subprocess.run([ff, '-i', video], capture_output=True, text=True, errors='replace').stderr)
    length = int(told.group(1)) * 3600 + int(told.group(2)) * 60 + float(told.group(3)) if told else p['seconds'] or 30
    times = sorted({round(min(max(t, 0), max(length - 0.15, 0)), 1) for t in [0, 1, 2.5] + [2.5 + (length - 5.5) * k / 5 for k in range(1, 5)] + [length - 3, length - 2, length - 1.2, length - 0.6, length - 0.15]})
    dump(os.path.join(base, f"{p['id']}-times.json"), {'length': round(length, 1), 'at': times})
    for n, at in enumerate(times, 1):
        subprocess.run([ff, '-loglevel', 'error', '-y', '-ss', f'{max(at, 0):.1f}', '-i', video, '-frames:v', '1', '-vf', 'scale=540:-2', os.path.join(base, f"{p['id']}-f{n:02d}.jpg")], capture_output=True, timeout=120)
    return sorted(glob.glob(os.path.join(base, f"{p['id']}-f*.jpg"))) or None


def spoken(folder, p):
    """What is said in a video: a transcript a call gave, else its subtitle file."""
    for path in glob.glob(os.path.join(folder, 'raw', f"words-{p['platform']}-{p['id']}.json")):
        r = (rows_of(path) or [{}])[0]
        text = first_of(r, 'transcript', 'text')
        if text:
            return ('[transcribed from the sound] ' if r.get('from_captions') is False else '') + str(text)
    if p.get('subtitles'):
        path = fetch(p['subtitles'], os.path.join(folder, 'raw', 'subtitles', p['id'] + '.vtt'))
        if path:
            keep = [l.strip() for l in open(path, encoding='utf-8', errors='replace') if l.strip() and '-->' not in l and not re.match(r'^(WEBVTT|\d+$)', l.strip())]
            return ' '.join(keep)
    return None


def open_posts(folder, a):
    posts = posts_of(folder)

    def ready(p):
        """Everything a post needs from the net, all posts at once: one after the other, a video takes 10 to 20 seconds."""
        if p['kind'] == 'video':
            spoken(folder, p)
            got = frames(folder, p) if p['platform'] in ('tiktok', 'instagram', 'youtube') else None
            if got:
                return got
        for k in range(1, len(p['pictures'] or []) + 1):
            picture(folder, p, k)

    wanted = list({i: posts[i] for i in a.rest if i in posts}.values())
    with cf.ThreadPoolExecutor(8) as run:
        taken = dict(zip([p['id'] for p in wanted], run.map(ready, wanted)))
    have = read_words(folder, [f for p in wanted for f in ((taken.get(p['id']) or [])[:3] + glob.glob(os.path.join(folder, 'raw', 'pictures', f"{p['id']}-[0-9]*.jpg")))])
    for i in a.rest:
        p = posts.get(i)
        if not p:
            print(f'{i}: no such post')
            continue
        mid, n = usual_of(posts, p)
        print(f"\n{i}  {p['url']}\n  @{p['author']}  {p['followers']} followers  {p['date'][:10] if p['date'] else '?'}  {form(p)}  {score(p):,} {unit(p['platform'])}, {p['likes']} likes, {p['comments']} comments, {p['shares']} shares, {p['saves']} saves"
              + (f"\n  usually {mid:,.0f} (median of {n} other posts): {score(p) / max(mid, 1):.1f} times" if mid is not None else f'\n  usual not known ({n} other posts read): save its author page for that')
              + (f"\n  flags: {'; '.join(p['flags'])}" if p['flags'] else ''))
        print('  TEXT ' + p['text'].replace('\n', '\n       '))
        if p['kind'] != 'video':
            for k in range(1, len(p['pictures'] or []) + 1):
                if have.get(f'{i}-{k}.jpg'):
                    print(f"  PAGE {k} of {len(p['pictures'])}: {have[f'{i}-{k}.jpg'][:400]}")
        if p['kind'] == 'video':
            words = spoken(folder, p)
            print('  SAID ' + (words or 'not known: no transcript saved (words-%s-%s.json) and no subtitle file' % (p['platform'], i)))
            shots = taken.get(i)
            if shots:
                print('  FIRST SECOND: ' + (have.get(os.path.basename(shots[0])) or 'no words on it')[:400])
                clock = load(os.path.join(folder, 'raw', 'pictures', f'{i}-times.json'), {'at': [], 'length': p['seconds']})
                print(f"  {clock['length']} seconds long. On the sheet: what is there in the first second, at which second it changes, how long it holds after")
                board([(f"{n}: {clock['at'][n - 1]} s" if n <= len(clock['at']) else str(n), f) for n, f in enumerate(shots, 1)], os.path.join(folder, 'raw', 'sheets', f'{i}.jpg'), 6, 330, 590)
                continue
            print('  THIS VIDEO COULD NOT BE OPENED: only its cover is known. Say nothing about what happens after the first moment.')
        got = [f for f in (picture(folder, p, k) for k in range(1, len(p['pictures']) + 1)) if f]
        if got:
            for k in range(0, len(got), 8):
                board([(f'page {k + j}', f) for j, f in enumerate(got[k:k + 8], 1)], os.path.join(folder, 'raw', 'sheets', f"{i}{'' if k == 0 else '-' + str(k // 8 + 1)}.jpg"), 4, 460, 640)
        elif p['pictures'] == []:
            print('  no pictures')


def comments_of(folder, p):
    """The comments saved from under one post, and from no other (t12 is not t120)."""
    name = f"comments-{p['platform']}-{p['id']}"
    return [r for path in sorted(glob.glob(os.path.join(folder, 'raw', name + '*.json'))) if not os.path.basename(path)[len(name)].isdigit() for r in rows_of(path)]


def comments(folder, a):
    for i in a.rest:
        p = posts_of(folder)[i]
        rows = sorted(comments_of(folder, p), key=lambda r: -(r.get('likes') or 0))
        print(f"\n{i}: {len(rows)} read of {p['comments']}")
        for r in rows[:120]:
            print(f"  {r.get('likes') or 0:>5}  @{r.get('author')}: {' '.join(str(r.get('text')).split())[:260]}")


if __name__ == '__main__':
    DO = {'handout': handout, 'pool': pool, 'hot': hot, 'classes': classes, 'place': place, 'verdict': verdict, 'apart': apart, 'find': find, 'account': account, 'open': open_posts, 'comments': comments}
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('command', choices=DO)
    ap.add_argument('folder')
    ap.add_argument('rest', nargs='*')
    ap.add_argument('--days', type=int)
    ap.add_argument('--cap', type=int)
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    a = ap.parse_args()
    clock(a.folder)
    DO[a.command](a.folder, a)
