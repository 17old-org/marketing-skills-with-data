"""What the scripts of bizpeel-viral-post-ideas count and ask for, on invented posts.
No network, nothing to install:  python3 -m unittest discover tests"""
import collections, concurrent.futures, contextlib, datetime as dt, importlib.util, io, json, os, random, re, sys, tempfile, types, unittest, warnings

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'bizpeel-viral-post-ideas')


def script(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SKILL, 'scripts', name + '.py'))
    sys.modules[name] = module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


P = script('posts')
R = script('report')  # it imports posts
NO_ARGS = types.SimpleNamespace(days=None, cap=None, rest=[])
PLATFORMS = ('tiktok', 'instagram', 'x', 'threads', 'youtube')


def setUpModule():
    warnings.simplefilter('ignore', ResourceWarning)


def read(path):
    with open(path, encoding='utf-8') as file:
        return file.read()


def ago(days):
    return (P.NOW - dt.timedelta(days=days)).isoformat()


def said(step, *args):
    """What a step prints."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        step(*args)
    return out.getvalue()


def row(platform, n, author, days, plays, followers, text):
    """One post, in the shape a search of that platform returns it. Threads and YouTube do not tell the followers."""
    return {
        'tiktok': {'url': f'https://www.tiktok.com/@{author}/photo/{7 * 10 ** 18 + n}', 'author': author, 'author_followers': followers, 'plays': plays, 'likes': plays // 10, 'caption': text, 'posted_at': ago(days)},
        'instagram': {'url': f'https://www.instagram.com/reel/C{n:09d}/', 'author': author, 'author_followers': followers, 'plays': plays, 'likes': plays // 10, 'caption': text, 'posted_at': ago(days)},
        'x': {'url': f'https://x.com/{author}/status/{10 ** 18 + n}', 'author': author, 'author_followers': followers, 'likes': plays // 100, 'text': text, 'created_at': ago(days)},
        'threads': {'url': f'https://www.threads.net/@{author}/post/C{n:09d}', 'author': author, 'likes': plays // 100, 'text': text, 'type': 'text', 'posted_at': ago(days)},
        'youtube': {'url': f'https://www.youtube.com/watch?v={n:011d}', 'channel_url': f'https://www.youtube.com/@{author}', 'views': plays, 'title': text, 'published': f'{days} days ago'},
    }[platform]


class Run:
    """The folder of a run, with the posts one search on each platform brought."""

    def __init__(self, case, main=('tiktok',), test=(), **user):
        held = tempfile.TemporaryDirectory()
        case.addCleanup(held.cleanup)
        self.dir, self.rows, self.found, self.kinds, self.aside = held.name, collections.defaultdict(list), {}, collections.defaultdict(list), {'alone': [], 'off_topic': [], 'other_language': [], 'sells': []}
        self.write('user.json', {'mode': 'field', 'field': 'balcony plants', 'lang': 'en', 'market': 'English', **user})
        self.write('searches.json', {'main': list(main), 'test': list(test), 'same': [f'same {n}' for n in range(4)], 'lines': [f'line {n}' for n in range(20)], 'x': [f'words {n}' for n in range(8)]})

    def write(self, name, value):
        P.dump(os.path.join(self.dir, name), value)

    def post(self, author, days, plays, kind='alone', platform='tiktok', followers=500, search='a'):
        """Adds a post to a kind ("k1") or to those of no kind, and returns the id the script will give it. The searches are filled one after the other, in the order of their names."""
        self.rows[platform].append(row(platform, len(self.rows[platform]) + 1, author, days, plays, followers, 'a post'))
        i = f'{P.LETTER[platform]}{len(self.rows[platform])}'
        self.found[i] = search
        (self.aside if kind in self.aside else self.kinds)[kind].append(i)
        return i

    def save(self, classes=True):
        for platform, rows in self.rows.items():
            searches = collections.defaultdict(list)
            for n, post in enumerate(rows):
                searches[self.found[f'{P.LETTER[platform]}{n + 1}']].append(post)
            for search, posts in searches.items():
                self.write(f'raw/search-{platform}-{search}.json', posts)
        if classes:
            self.write('classes.json', {'classes': [{'id': k, 'name': f'kind {k}', 'is': 'x', 'says': 'x', 'posts': ids, 'search': [f'{k} wording {w}' for w in 'abcde'], 'x': [f'{k} words {w}' for w in 'abcd']} for k, ids in self.kinds.items()], **self.aside})
        return self

    def judged(self, kind='k1'):
        return next(v for v in P.verdicts(self.save().dir) if v['id'] == kind)

    def others(self, kind='k1', lane='tiktok-photos'):
        self.save()
        into, aside, _ = P.sorted_posts(self.dir)
        return P.other_posts(P.posts_of(self.dir), P.settings(self.dir), aside, set(), False, set(into[kind]))[lane]

    def asked(self):
        """The accounts the next handout asks for: {platform: [handles]}"""
        out = collections.defaultdict(list)
        for platform, handle in P.strangers(self.dir, P.posts_of(self.dir), P.settings(self.dir)):
            out[platform].append(handle)
        return out


class OtherContent(unittest.TestCase):
    """How many of as many accounts took off with other content: counted from their other posts."""

    def test_an_account_that_took_off_with_both_is_in_both_counts(self):
        run = Run(self)
        for n in range(8):
            run.post(f'both{n}', 10, 50000 if n < 4 else 300, 'k1')
        for n in range(4):
            run.post(f'both{n}', 12, 50000)
        for n in range(15):
            run.post(f'other{n}', 12, 300)
        self.assertEqual(run.others(), [19, 4])
        v = run.judged()
        self.assertEqual((v['n'], v['hits'], round(v['usual'], 2)), (8, 4, 1.68))
        self.assertEqual(P.group(v), 2)  # 4 against 1.7 is no lead of three

    def test_an_account_that_took_off_only_with_other_content(self):
        run = Run(self)
        for n in range(8):
            run.post(f'both{n}', 10, 300, 'k1')
            run.post(f'both{n}', 12, 50000 if n < 5 else 300)
        self.assertEqual(run.others(), [8, 5])

    def test_several_posts_of_an_account_count_once(self):
        run = Run(self)
        run.post('one', 10, 300, 'k1')
        for plays in (300, 50000, 400):
            run.post('two', 12, plays)
        self.assertEqual(run.others(), [1, 1])

    def test_never_more_took_off_than_posted(self):
        dice = random.Random(3)
        for _ in range(25):
            run = Run(self)
            posts = [(f'u{dice.randrange(12)}', dice.choice(['k1', 'k2', 'alone']), dice.choice([300, 50000]), dice.randrange(5, 58)) for _ in range(60)]
            for author, kind, plays, days in posts:
                run.post(author, days, plays, kind)
            for kind in run.kinds:
                rest = [(author, plays) for author, k, plays, _ in posts if k != kind]
                self.assertEqual(run.others(kind), [len({a for a, _ in rest}), len({a for a, plays in rest if plays > 10000})])


class Months(unittest.TestCase):
    """The older month and the newer one, each counted for itself: [accounts, took off, accounts, took off]."""

    def test_an_account_that_posted_in_both_is_in_both(self):
        run = Run(self)
        for n in range(8):
            run.post(f'both{n}', 45, 50000 if n < 4 else 400, 'k1')
            run.post(f'both{n}', 10, 300, 'k1')
        for n in range(20):
            run.post(f'other{n}', 12, 50000 if n == 0 else 300)
        v = run.judged()
        self.assertEqual((v['n'], v['hits'], v['half'], v['heat']), (8, 4, [8, 4, 8, 0], 'down'))
        self.assertEqual(P.group(v), 2)  # it no longer takes off, so it is not in the first group

    def test_the_best_post_in_one_month_does_not_hide_the_other(self):
        for old, new, half in ((50000, 300, [1, 1, 1, 0]), (300, 50000, [1, 0, 1, 1]), (50000, 50000, [1, 1, 1, 1])):
            run = Run(self)
            run.post('one', 45, old, 'k1')
            run.post('one', 10, new, 'k1')
            for n in range(5):
                run.post(f'more{n}', 12, 300, 'k1')
            self.assertEqual(run.judged()['half'], [half[0], half[1], half[2] + 5, half[3]])

    def test_the_first_group_takes_a_hit_in_the_newer_month(self):
        for newer, place in (((), 2), ((0,), 2), ((0, 0), 2), ((1,), 1), ((1, 0), 1)):
            with self.subTest(newer=newer):
                run = Run(self)
                for n in range(20):
                    run.post(f'one{n}', 45, 50000 if n < 12 else 300, 'k1')
                for n, hit in enumerate(newer):
                    run.post(f'new{n}', 15, 50000 if hit else 300, 'k1')
                for n in range(30):
                    run.post(f'other{n}', 12, 50000 if n < 3 else 300)
                v = run.judged()
                self.assertEqual((P.group(v), v['half']), (place, [20, 12, len(newer), sum(newer)]))

    def test_a_smaller_platform_speaks_for_a_kind_only_with_a_hit_in_the_newer_month(self):
        for days, on, place in ((15, 'tiktok-photos', 2), (45, 'x', 3)):
            with self.subTest(days=days):
                run = Run(self, main=('tiktok', 'x'))
                for n in range(6):
                    run.post(f'one{n}', 45 if n else days, 50000 if n < 5 else 300, 'k1')
                for n in range(30):
                    run.post(f'other{n}', 12, 50000 if n < 3 else 300)
                for n in range(40):  # most post it on X, where it does no better than anything else
                    run.post(f'one{n}', 12, 50000 if n < 4 else 300, 'k1', 'x')
                    run.post(f'other{n}', 12, 50000 if n < 4 else 300, platform='x')
                v = run.judged()
                self.assertEqual((v['on'], P.group(v)), (on, place))

    def test_two_posts_in_one_month_count_once(self):
        run = Run(self)
        for n in range(5):
            run.post(f'one{n}', 10, 300, 'k1')
            run.post(f'one{n}', 20, 50000, 'k1')
        self.assertEqual(run.judged()['half'], [0, 0, 5, 5])

    def test_nothing_is_said_of_an_older_month_on_youtube(self):
        run = Run(self, main=('youtube',))
        for n in range(9):
            run.post(f'one{n}', 10, 50000, 'k1', 'youtube')
            run.write(f'raw/info-youtube-one{n}.json', [{'subscribers': 800}])
        v = run.judged()
        self.assertEqual((v['n'], v['hits'], v['half'], v['heat']), (9, 9, [0, 0, 0, 0], None))


class Groups(unittest.TestCase):
    """Where the report puts a kind, by how many posted it, how many of them took off, and how many of 30 accounts with other posts did."""

    def put(self, n, hits, others):
        run = Run(self)
        for m in range(n):
            run.post(f'one{m}', 10, 50000 if m < hits else 300, 'k1')
        run.post('spring', 200, 50000, 'k1')  # it took off once, long ago
        for m in range(30 if others is not None else 0):
            run.post(f'other{m}', 12, 50000 if m < others else 300)
        return run.judged()

    def test_every_kind_has_one_place(self):
        for n, hits, others, place in ((10, 6, 3, 1),
                                       (10, 3, 3, 2),  # half as many again, and a lead of two
                                       (4, 2, 3, 2),  # too few accounts to set against the others
                                       (4, 1, 3, 4), (4, 0, 3, 4), (0, 0, 3, 4),  # one that took off is not enough, wherever it stands
                                       (6, 1, 1, 4),
                                       (10, 1, 3, 3), (10, 0, 6, 3), (12, 2, 6, 3),
                                       (9, 3, None, 2), (9, 1, None, 4)):  # nothing to set it against
            with self.subTest(n=n, hits=hits, others=others):
                self.assertEqual(P.group(self.put(n, hits, others)), place)

    def test_half_as_many_again_counts_at_a_low_share_too(self):
        v = self.put(35, 6, 3)  # 6 of 35, where the others would have 3.5
        self.assertEqual((P.group(v), v['tier']), (2, 'try'))
        v = self.put(35, 5, 3)
        self.assertEqual((P.group(v), v['tier']), (3, 'no'))

    def test_the_page_and_the_script_agree_on_what_is_taken_apart(self):
        run = Run(self)
        for m in range(4):
            run.post(f'one{m}', 10, 50000 if m < 1 else 300, 'k1')
            run.post(f'two{m}', 10, 50000 if m < 2 else 300, 'k2')
        run.save()
        self.assertEqual([v['id'] for v in P.chosen(run.dir)], ['k2'])
        printed = said(P.verdict, run.dir, NO_ARGS)
        self.assertRegex(printed, r'k2 kind k2  GROUP 2')
        self.assertRegex(printed, r'k1 kind k1  group 4')

    def test_no_more_than_ten_are_taken_apart(self):
        run = Run(self)
        for m in range(300):
            run.post(f'other{m}', 12, 50000 if m < 3 else 300)
        for k in range(11):
            for m in range(10):
                run.post(f'{k}by{m}', 10, 50000 if m < 6 else 300, f'k{k + 1}')
        first = [v['id'] for v in P.verdicts(run.save().dir) if P.first_two(v)]
        self.assertEqual((len(first), [v['id'] for v in P.chosen(run.dir)]), (11, first[:10]))


class OneWording(unittest.TestCase):
    """A kind of the first group whose hits nearly all came with one search."""

    def kind(self, run, k, *searches):
        for w, (n, hits) in zip('abcde', searches):
            for m in range(n):
                run.post(f'{k}{w}{m}', 10, 50000 if m < hits else 300, k, search=f'{k}-{k}-wording-{w}')

    def run_of(self, **kinds):
        run = Run(self)
        for m in range(30):
            run.post(f'other{m}', 12, 50000 if m < 3 else 300)
        for k, searches in kinds.items():
            self.kind(run, k, *searches)
        return run

    def test_it_is_said_with_both_counts(self):
        run = self.run_of(k1=((12, 8), (12, 1)))
        v = run.judged()
        self.assertEqual((P.group(v), v['n'], v['hits']), (1, 24, 9))
        self.assertEqual(v['lean'], {'said': 'k1 wording a', 'with': [12, 8], 'without': [12, 1]})
        self.assertIn('HANGS ON ONE WORDING', said(P.verdict, run.dir, NO_ARGS))

    def test_not_when_the_others_do_well_too(self):
        run = self.run_of(k1=((12, 8), (12, 4)))
        self.assertIsNone(run.judged()['lean'])
        self.assertNotIn('HANGS ON ONE WORDING', said(P.verdict, run.dir, NO_ARGS))

    def test_a_handful_without_it_proves_nothing(self):
        self.assertEqual(self.run_of(k1=((12, 8), (3, 2))).judged()['lean'], {'said': 'k1 wording a', 'with': [12, 8], 'without': [3, 2]})

    def test_not_when_a_handful_without_it_took_off(self):
        self.assertIsNone(self.run_of(k1=((6, 5), (4, 4))).judged()['lean'])

    def test_a_wording_is_one_wherever_it_was_searched(self):
        """In the first round, for the kind itself, for another kind."""
        run = self.run_of(k1=((4, 4), (3, 1)))
        for search in ('k1-wording-a', 'k2-k1-wording-a'):
            for m in range(4):
                run.post(f'{search}{m}', 10, 50000 if m < 3 else 300, 'k1', search=search)
        run.write('searches.json', {'main': ['tiktok'], 'same': ['K1 wording A']})
        self.assertEqual(run.judged()['lean'], {'said': 'K1 wording A', 'with': [12, 10], 'without': [3, 1]})

    def test_a_wording_may_begin_like_the_id_of_a_kind(self):
        run = self.run_of()
        for search, hits in (('k12-lesson-plans', 8), ('lesson-plans', 6)):
            for m in range(12):
                run.post(f'{search}{m}', 10, 50000 if m < hits else 300, 'k1', search=search)
        run.write('searches.json', {'main': ['tiktok'], 'same': ['K12 lesson plans', 'lesson plans']})
        self.assertIsNone(run.judged()['lean'])  # two wordings, and both do well

    def test_the_pages_of_a_search_are_one_wording(self):
        run = self.run_of(k1=((12, 8),))
        for m in range(12):
            run.post(f'more{m}', 10, 50000 if m < 6 else 300, 'k1', search='k1-k1-wording-a~2')
        self.assertEqual(run.judged()['lean'], {'said': 'k1 wording a', 'with': [24, 14], 'without': [0, 0]})

    def test_it_stands_last_in_its_group(self):
        run = self.run_of(k1=((12, 9), (12, 1)), k2=((6, 3), (6, 3))).save()
        self.assertEqual([(v['id'], P.group(v)) for v in P.verdicts(run.dir)], [('k2', 1), ('k1', 1)])


class TakenApart(unittest.TestCase):
    """What the hits of a kind have that its flat posts have not."""

    def book(self, *traits, **rest):
        """Eight hits, six of them on TikTok, and eleven flat posts, three of them on TikTok."""
        run = Run(self, main=('tiktok', 'x'))
        ids = {name: [run.post(f'{name}{n}', 10, plays, 'k1', platform) for n in range(many)] for name, many, plays, platform in (('up', 6, 50000, 'tiktok'), ('down', 3, 300, 'tiktok'), ('up_x', 2, 50000, 'x'), ('down_x', 8, 300, 'x'))}
        run.save()
        run.write('apart/k1.json', {'class': 'k1', 'traits': [{'what': f'thing {n}', 'posts': [i for name, many in t.items() for i in ids[name][:many]]} for n, t in enumerate(traits)], **rest})
        self.dir, self.ids = run.dir, ids
        return R.Book(run.dir)

    def test_what_only_the_platform_makes_is_no_difference(self):
        b = self.book({'up': 6, 'down': 3}, {'up': 5, 'up_x': 1}, {'up': 6, 'down': 3, 'up_x': 2, 'down_x': 8})
        self.assertEqual([(t['hot'], t['flat'], t['tells']) for t in b.traits('k1')], [(6, 3, 'place'), (6, 0, 'apart'), (8, 11, 'common')])

    def test_no_platform_has_both(self):
        run = Run(self, main=('tiktok', 'x'))
        up, down = [run.post(f'up{n}', 10, 50000, 'k1') for n in range(6)], [run.post(f'down{n}', 10, 300, 'k1', 'x') for n in range(6)]
        run.save()
        run.write('apart/k1.json', {'class': 'k1', 'traits': [{'what': 'a page to turn', 'posts': up}]})
        self.assertEqual([t['tells'] for t in R.Book(run.dir).traits('k1')], ['place'])

    def on_x(self, *many):
        """A kind judged on X that is on Instagram too: so many hits and flat posts on X, so many on Instagram."""
        run = Run(self, main=('x', 'instagram'))
        piles = [[run.post(f'{name}{n}', 10, plays, 'k1', platform) for n in range(m)] for m, (name, plays, platform) in zip(many, (('a', 50000, 'x'), ('b', 300, 'x'), ('c', 50000, 'instagram'), ('d', 300, 'instagram')))]
        for n in range(60):
            run.post(f'other{n}', 12, 50000 if n < 3 else 300, platform='x')
            run.post(f'other{n}', 12, 50000 if n < 40 else 300, platform='instagram')
        return run.save(), *piles

    def test_what_is_the_other_way_round_where_the_kind_is_judged_is_told_nowhere(self):
        """On X no hit shows a face and every flat post does. On Instagram, with more posts, every hit does and no flat one."""
        run, x_up, x_down, up, down = self.on_x(5, 5, 19, 19)
        face, number = {'what': 'a face', 'posts': x_down + up}, {'what': 'a number', 'posts': x_up[:4] + up[:12] + x_down[:3] + down[:11]}
        run.write('apart/k1.json', {'class': 'k1', 'traits': [face, number]})
        b = R.Book(run.dir)
        rows, follow = b.traits('k1'), b.follow('k1')
        self.assertEqual((b.by['k1']['on'], [(t['hot'], t['flat'], t['tells']) for t in rows]), ('x', [(19, 5, 'turned'), (16, 14, 'no')]))
        self.assertEqual([[t['what'] for t in L] for L in (b.told('k1'), R.shared(rows))], [['a number'], ['a number']])
        self.assertEqual((follow['usual'], follow['post']), (['a number'], x_up[0]))
        self.assertIn('NOTHING SETS THE HITS APART', said(R.lead, run.dir, 'k1'))
        # its count is not taken for what the hits have in common, not even when no half of them have anything in common
        run.write('apart/k1.json', {'class': 'k1', 'difference': '19 of 24 show a face.', 'traits': [face, {'what': 'a number', 'posts': x_up[:4] + up[:6] + x_down[:3] + down[:5]}]})
        self.assertTrue(any(line.startswith('difference: nothing sets') for line in R.check_apart(R.Book(run.dir), 'k1')))
        # what the user will not do is kept, whichever way round it is
        run.write('apart/k1.json', {'class': 'k1', 'traits': [{'what': 'no face', 'posts': x_down + up + x_up[3:4], 'limit': True}, number]})
        b = R.Book(run.dir)
        self.assertEqual(([t['what'] for t in b.told('k1')], b.follow('k1')['post']), (['no face', 'a number'], x_up[3]))

    def test_what_the_flat_ones_do_more_often_is_no_reason_to_follow(self):
        run, x_up, x_down, up, down = self.on_x(8, 8, 6, 6)
        over_all, on_x, both = [{'what': what, 'posts': sum(posts, [])} for what, posts in (('a face', (x_up[:4], x_down[:6], up[:3], down)), ('a price', (x_up[:4], x_down, up, down[:2])), ('a number', (x_up[4:], x_down[:4], up[:4], down[:4])))]
        run.write('apart/k1.json', {'class': 'k1', 'traits': [over_all, on_x, both]})
        b = R.Book(run.dir)
        follow, printed = b.follow('k1'), said(R.lead, run.dir, 'k1')
        self.assertEqual((b.by['k1']['on'], [(t['hot'], t['flat'], t['tells'], t['worse']) for t in b.traits('k1')]), ('x', [(7, 12, 'maybe_not', True), (10, 10, 'common', True), (8, 8, 'no', False)]))
        self.assertEqual((follow['usual'], follow['of'], follow['post']), (['a number'], 1, x_up[4]))
        self.assertRegex(printed, r'a face: .*too few posts to be sure\. The flat ones do it more often: never in `keep`')
        self.assertRegex(printed, r'a price: .*The flat ones do it more often on X: never in `keep`')
        self.assertNotRegex(printed, r'a number: .*never in')
        # what the user will not do is kept, whoever does it more often
        run.write('apart/k1.json', {'class': 'k1', 'traits': [{**on_x, 'limit': True}, both]})
        self.assertEqual(R.Book(run.dir).follow('k1')['post'], x_up[0])

    def test_what_only_the_platform_makes_may_be_followed(self):
        """Half do it on X and all on Instagram, on both sides: the flat posts have it more often only because more of them are on Instagram."""
        run, x_up, x_down, up, down = self.on_x(10, 4, 4, 14)
        run.write('apart/k1.json', {'class': 'k1', 'traits': [{'what': 'a face', 'posts': x_up[:5] + x_down[:2] + up + down}]})
        b = R.Book(run.dir)
        self.assertEqual([(t['hot'], t['flat'], t['tells'], t['worse']) for t in b.traits('k1')], [(9, 16, 'place', False)])
        self.assertEqual(b.follow('k1')['usual'], ['a face'])
        self.assertNotIn('never in `keep`', said(R.lead, run.dir, 'k1'))

    def test_a_kind_of_which_nothing_can_be_told_is_no_dead_end(self):
        run, x_up, x_down, up, down = self.on_x(5, 5, 19, 19)
        turned, nowhere, number = {'what': 'a face', 'posts': x_down + up}, {'what': 'a map', 'posts': down[:1]}, {'what': 'a number', 'posts': x_up[:4] + up[:12] + x_down[:3] + down[:11]}

        def asked(*traits, **rest):
            run.write('apart/k1.json', {'class': 'k1', 'traits': list(traits), 'difference': 'Nothing was found that holds.', **rest})
            return 'NOTHING OF THIS CAN BE TOLD' in said(R.lead, run.dir, 'k1'), [line.split(':')[0] for line in R.check_apart(R.Book(run.dir), 'k1') if line.startswith('difference')]

        self.assertEqual(asked(turned), (True, []))
        self.assertEqual(asked(turned, nowhere), (True, []))
        self.assertEqual(asked(turned, difference=''), (True, ['difference is missing']))
        self.assertEqual(asked(turned, nowhere, number), (False, ['difference']))  # there is a count again, and it is asked for
        self.assertEqual(asked(turned, number, difference='16 of the 24 have a number.'), (False, []))

    def test_as_many_comments_as_say_something(self):
        run = Run(self)
        for n in range(8):
            run.post(f'up{n}', 10, 50000, 'k1')
        run.save()
        words = [{'post': 't1', 'text': text, 'likes': 7} for text in ('which pot is it', 'how deep is the soil', 'mine died')]

        def asked(**rest):
            run.write('apart/k1.json', {'class': 'k1', 'traits': [], 'typical': [{'post': 't1'}], **rest})
            return [line for line in R.check_apart(R.Book(run.dir), 'k1') if line.startswith('comments')]

        self.assertEqual(asked(), [])  # none was saved
        run.write('raw/comments-tiktok-t1.json', [{'text': c['text'], 'likes': 7, 'author': 'one'} for c in words])
        self.assertEqual(len(asked()), 1)  # nobody has looked at them
        for many in range(4):
            self.assertEqual(asked(comments=words[:many]), [])

    def test_a_platform_with_two_hits_turns_nothing_round(self):
        b = self.book({'up': 6, 'down_x': 2}, {'up': 6, 'down_x': 8})
        self.assertEqual((b.by['k1']['on'], [(t['tells'], t['worse']) for t in b.traits('k1')]), ('x', [('apart', False), ('common', False)]))

    def wrong(self, *traits, **rest):
        return '\n'.join(R.check_apart(self.book(*traits, **rest), 'k1'))

    def test_what_they_have_in_common_is_told_with_its_count(self):
        same = ({'up': 6, 'down': 3}, {'up': 6, 'down': 3, 'up_x': 2, 'down_x': 8}, {'up': 1, 'down': 1})
        rule = 'nothing sets the hits apart'
        self.assertIn(rule, self.wrong(*same, difference='It cannot be told from these posts.'))
        self.assertNotIn(rule, self.wrong(*same, difference='6 of the 8 are carousels.'))
        self.assertNotIn(rule, self.wrong({'up': 5, 'up_x': 1}, *same, difference='They show a whole table at once.'))
        self.book(*same)
        self.assertIn('NOTHING SETS THE HITS APART', said(R.lead, self.dir, 'k1'))

    def test_a_comment_belongs_to_the_post_it_was_saved_from(self):
        run = Run(self)
        for n in range(12):
            run.post(f'up{n}', 10, 50000, 'k1')
        run.save()
        for name, text in (('t1', 'which pot is it'), ('t1-2', 'and the soil'), ('t12', 'mine died')):
            run.write(f'raw/comments-tiktok-{name}.json', [{'text': text, 'likes': 7, 'author': 'one'}])
        posts = P.posts_of(run.dir)
        self.assertEqual([{r['text'] for r in P.comments_of(run.dir, posts[i])} for i in ('t1', 't12', 't2')], [{'which pot is it', 'and the soil'}, {'mine died'}, set()])
        run.write('apart/k1.json', {'class': 'k1', 'traits': [], 'typical': [{'post': 't1'}, {'post': 't12'}], 'comments': [{'post': 't1', 'text': 'mine died', 'likes': 7}, {'post': 't12', 'text': 'mine died', 'likes': 7}, {'post': 't1', 'text': 'nobody said this', 'likes': 7}]})
        wrong = [line for line in R.check_apart(R.Book(run.dir), 'k1') if line.startswith('comments')]
        self.assertEqual(len(wrong), 2, wrong)
        self.assertIn('stands under t12, not under t1', wrong[0])
        self.assertIn('is not word for word among those saved from under t1', wrong[1])

    def test_a_post_of_words_is_read_with_its_picture(self):
        have = {'x1-1.jpg': 'on the picture', 't1-1.jpg': 'on the page'}
        x, t = {'id': 'x1', 'platform': 'x', 'text': 'the post itself'}, {'id': 't1', 'platform': 'tiktok', 'text': 'the caption'}
        self.assertEqual((P.cover_words('', x, have), P.cover_words('', t, have)), ('the post itself\non the picture', 'on the page'))
        self.assertEqual((P.first_page(x, have), P.first_page({**x, 'id': 'x2'}, have), P.first_page({**t, 'id': 't2'}, have)), ('on the picture', 'the post itself', ''))


class Together(unittest.TestCase):
    """Ten agents take ten kinds apart in one folder at the same time."""

    def test_nobody_reads_a_file_half_written(self):
        run = Run(self)
        path, value = os.path.join(run.dir, 'raw', 'ids.json'), {f'key {n}': f't{n}' for n in range(4000)}
        P.dump(path, value)
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            held = list(pool.map(lambda n: P.dump(path, value) if n % 2 else P.load(path, value), range(400)))
        self.assertTrue(all(h == value for h in held if h is not None))
        self.assertEqual([name for name in os.listdir(os.path.join(run.dir, 'raw')) if name.startswith('ids.json.')], [])

    def test_the_ids_are_written_once_and_stay(self):
        run = Run(self)
        for n in range(3):
            run.post(f'one{n}', 10, 300, 'k1')
        run.save()
        path = os.path.join(run.dir, 'raw', 'ids.json')
        first = [p['author'] for p in P.posts_of(run.dir).values()]
        os.utime(path, (1, 1))
        self.assertEqual([p['author'] for p in P.posts_of(run.dir).values()], first)
        self.assertEqual(os.stat(path).st_mtime, 1)  # nothing new, so nobody writes
        run.post('new', 10, 300, 'k1')
        run.save()
        self.assertEqual([(i, p['author']) for i, p in P.posts_of(run.dir).items()][-1], ('t4', 'new'))
        self.assertGreater(os.stat(path).st_mtime, 1)


class WhoIsSmall(unittest.TestCase):
    """Threads and YouTube do not say in a search how many follow somebody."""

    def test_youtube_only_tested_asks_for_the_ones_nearest_the_line(self):
        run = Run(self, main=('tiktok',), test=('youtube',))
        for n in range(30):
            run.post(f'far{n}', 10, 11000 + 1000 * n, platform='youtube')
            run.post(f'flat{n}', 10, 300, platform='youtube')
        run.save(classes=False)
        self.assertEqual(run.asked()['youtube'], [f'far{n}' for n in range(12)])
        self.assertNotIn('NOT YET', said(P.pool, run.dir, NO_ARGS))
        run.write('raw/again.json', {'picked': [], 'once': [], 'known': []})
        self.assertEqual(run.asked()['youtube'], [])  # it decides nothing, so nobody waits for it again

    def test_read_whole_the_flat_channels_of_a_kind_are_asked_for_too(self):
        run = Run(self, main=('youtube',))
        far, flat, none = [f'far{n}' for n in range(42)], [f'flat{n}' for n in range(30)], [f'none{n}' for n in range(9)]
        ids = {name: run.post(name, 10, 300 if name in flat else 40000, platform='youtube') for name in far + flat + none}
        run.post('Two Words', 10, 40000, platform='youtube')  # a name, not a handle: nobody can be found by it
        run.save(classes=False)
        self.assertIn('NOT YET', said(P.pool, run.dir, NO_ARGS))
        self.assertEqual(set(run.asked()['youtube']), set(far + none))
        run.write('classes.json', {'classes': [{'id': 'k1', 'name': 'a kind', 'is': 'x', 'says': 'x', 'posts': []}], 'alone': [], 'sells': []})
        self.assertEqual(run.asked()['youtube'], [])  # first the posts are placed
        run.write('raw/placed-1.json', {**{ids[name]: 'k1' for name in far + flat}, **{ids[name]: '-' for name in none}})
        self.assertEqual(set(run.asked()['youtube']), set(far + flat))
        for name in far + flat[:20]:
            run.write(f'raw/info-youtube-{name}.json', [{'subscribers': 800}])
        self.assertEqual(run.asked()['youtube'], flat[20:])
        self.assertEqual([v['by'] for v in P.verdicts(run.dir)], [{'youtube': [62, 42]}])

    def test_the_kinds_are_asked_for_in_turn(self):
        run = Run(self, main=('youtube',))
        ids = {k: [run.post(f'{k}{n}', 10, 300, platform='youtube') for n in range(3)] for k in ('k1', 'k2')}
        run.save(classes=False)
        run.write('classes.json', {'classes': [{'id': k, 'name': k, 'posts': []} for k in ids]})
        run.write('raw/placed-1.json', {i: k for k, L in ids.items() for i in L})
        self.assertEqual(run.asked()['youtube'], ['k10', 'k20', 'k11', 'k21', 'k12', 'k22'])


class Price(unittest.TestCase):
    """The numbers in step 2 of SKILL.md are the calls the script asks for."""

    KINDS = 14

    def table(self):
        lines = [[c.strip() for c in line.strip()[1:-1].split('|')] for line in read(os.path.join(SKILL, 'SKILL.md')).splitlines() if line.startswith('| ')]
        return {c[0]: {f: {k: int(n) for k, n in re.findall(r'`([a-z-]+)` ×(\d+)', cell)} for f, cell in zip(PLATFORMS, c[1:])} for c in lines if len(c) == 6 and c[0]}

    def expected(self, main, test):
        out = collections.Counter()
        for name, cells in self.table().items():
            only = main if name.startswith(('Each kind', 'On top, when read whole')) else (main if len(main) <= 2 else ()) if name.startswith('On top, when no more') else (*main, *test)
            for platform in only:
                out.update(cells[platform])
        return out

    def test_the_searches_match_the_table(self):
        for main, test in ((('tiktok', 'instagram', 'x'), ('threads', 'youtube')), (('youtube',), ()), (('threads',), ()), (('tiktok', 'youtube'), ()), (('x', 'instagram'), ()), (PLATFORMS, ())):
            with self.subTest(main=main):
                run = Run(self, main, test)
                for k in range(self.KINDS):
                    for n in range(3):
                        run.post(f'u{k}x{n}', 10, 90000, f'k{k + 1}')
                run.save()
                run.write('raw/again.json', {'picked': [f'k{k + 1}' for k in range(12)], 'once': ['k13', 'k14'], 'known': [f'k{k + 1}' for k in range(self.KINDS)]})
                calls, table = collections.Counter(c[0] for c in P.search_calls(run.dir) + [c for chain in P.class_calls(run.dir) for c in chain]), self.expected(main, test)
                for name in ('threads-search', 'youtube-search'):
                    self.assertEqual(calls[name], table[name], name)
                # further pages run out and some kinds are searched once only, so for these the table has what runs came to, between two thirds of the most and the most
                for name in ('tiktok-photo-search', 'instagram-reels-search', 'x-search'):
                    self.assertLessEqual(table[name], calls[name], name)
                    self.assertGreaterEqual(table[name], calls[name] * 2 / 3, name)


class WholeRun(unittest.TestCase):
    """A run from the first handout to the verdict on an invented platform, where it is known how often each kind takes off."""

    RATE = {'k1': .6, 'k2': .2, 'k3': .15, 'k4': .25, 'k5': .1}

    def go(self, main):
        dice, run, made = random.Random(11), Run(self, main), collections.Counter()
        size = {f'{f}{n}': dice.choice([300, 900, 2500, 6000, 90000, 400000]) for f in PLATFORMS for n in range(2500)}

        def search(platform, want):
            made['posts'] += 1
            who = f'{platform}{dice.randrange(2500)}'
            kind = want if want and dice.random() < .6 else dice.choice([*self.RATE, '-', '-', '-'])
            took = dice.random() < (self.RATE.get(kind, .2) if size[who] < 20000 else .6)
            return row(platform, made['posts'], who, dice.randrange(4, 29 if platform == 'youtube' else 58), max(12000, 11 * size[who]) if took else dice.randrange(200, 6000), size[who], f'{kind} told in its own way')

        def fetch():
            text = said(P.handout, run.dir, NO_ARGS)
            for path in re.findall(r'Read (\S+calls-\d+\.txt)', text):
                for line in read(path).splitlines():
                    call = re.match(r'([a-z-]+) (\{.*\}) -> (\S+)$', line.strip())
                    if not call:
                        continue
                    name, params, file = call[1], json.loads(call[2]), call[3]
                    made[name] += 1
                    who = str(params.get('channel') or params.get('handle')).lstrip('@')
                    kind = re.match(r'search-\w+-(k\d+)-', file)
                    run.write('raw/' + file, [{'subscribers': size[who]}] if name == 'youtube-channel' else [row('threads', 10 ** 6 + made[name], who, 90, 100, 0, '-') | {'author_followers': size[who]}] if name == 'threads-user-posts'
                              else [search(file.split('-')[1], kind and kind[1]) for _ in range(12)])

        def place():
            text = said(P.place, run.dir, NO_ARGS)
            for path in re.findall(r'Read (\S+place-\d+\.txt)', text):
                got = dict(re.findall(r'^(\w+) \[.*?(k\d|-) told', read(path), re.M))
                P.dump(path.replace('place-', 'placed-')[:-4] + '.json', got)

        fetch()
        if 'NOT YET' in said(P.pool, run.dir, NO_ARGS):
            fetch()
        said(P.hot, run.dir, NO_ARGS)
        for name in sorted(os.listdir(os.path.join(run.dir, 'raw'))):
            if name.startswith('hot-'):
                for i, kind in re.findall(r'^(\w+)\b.*?(k\d|-) told', read(os.path.join(run.dir, 'raw', name)), re.M):
                    (run.kinds if kind in self.RATE else run.aside)[kind if kind in self.RATE else 'alone'].append(i)
        run.rows.clear()
        run.save()
        fetch()
        place()
        for _ in range(3):
            if 'NOT COUNTED YET' not in said(P.verdict, run.dir, NO_ARGS):
                break
            fetch()
            place()
        return {v['id']: v for v in P.verdicts(run.dir)}, made

    def test_the_kind_that_takes_off_is_found_on_youtube_alone(self):
        found, made = self.go(('youtube',))
        self.assertEqual({k for k, v in found.items() if P.group(v) == 1}, {'k1'})
        self.assertTrue(all(v['n'] >= 15 for v in found.values()), {k: v['by'] for k, v in found.items()})
        self.assertLess(found['k5']['hits'] / found['k5']['n'], .3)  # the flat ones were looked up as well
        self.assertLessEqual(made['youtube-channel'], 500)

    def test_threads_alone_shows_what_took_off_and_never_says_more(self):
        found, made = self.go(('threads',))
        self.assertTrue(found)
        self.assertEqual({k for k, v in found.items() if P.group(v) == 1}, set())
        self.assertLessEqual(made['threads-user-posts'], 60)

    def test_the_usual_platforms_need_no_further_handout(self):
        found, made = self.go(('tiktok', 'x'))
        self.assertEqual({k for k, v in found.items() if P.group(v) == 1}, {'k1'})
        self.assertEqual(made['youtube-channel'] + made['threads-user-posts'], 0)


if __name__ == '__main__':
    unittest.main()
