# The files the report is built from

All text is in the user's language (`lang`), except what is quoted from posts: that stays in the market's language, with its meaning beside it. Whole sentences, short, everyday words, no term of yours the user has not met ("class", "tier", "pool", "group 2" stay out of the text).

Posts are named by the short id `posts.py` gives them (`t12` TikTok, `i7` Instagram, `x3` X, `h2` Threads, `y5` YouTube). An id in a text becomes a link that shows the post and opens it. Wherever a text needs a number, write the token and the script fills it in: `{t12.plays}` (X and Threads: likes), `{t12.saves}`, `{t12.followers}`, `{t12.likes}`, `{t12.comments}`, `{t12.views}`, `{t12.date}`, `{k3.n}` and `{k3.hits}` (small accounts that posted class k3 in the last two months, and how many of them took off), `{@handle.usual}`, `{@handle.followers}`, `{@handle.posts}`. A comparison is two numbers, never "half as many" by eye.

## user.json: who it is for

```
{"lang": "zh | en | ...", "mode": "field | creator | product", "field": "the field in a few words, in lang", "market": "English",
 "product": "name and link", "about": "what it does and for whom, or what the account is about",
 "cannot": "what they said they will not do or say, in their words", "has": "what they said they have or can show"}
```

`lang` is the language the user writes in; `market` the language of the posts, English unless they say otherwise. `product` and `about` only where there is one. `cannot` and `has` hold what the user said and nothing you concluded: no answer, no entry. `cannot` is quoted back to them in the report ("You said …"), so keep it as short as they put it; several things are joined by a comma.

## searches.json: the words of the first round

```
{"main": ["tiktok", "instagram", "x"], "test": ["threads", "youtube"],
 "same": ["the subject in four wordings; they go to every platform alike"],
 "lines": ["twenty, the strongest ten first: only TikTok gets them all"],
 "x": ["eight for X, two words each: it returns only posts holding every word"]}
```

`main` is read whole, `test` gets the four of `same` only.

## peers.json: the user's own accounts

```
[{"name": "...", "site": "https://...", "accounts": {"tiktok": "handle", "x": ["handle", "founder"]}, "own": true,
  "looked": "when no account was found: where you looked"}]
```

Left out when the user has no account.

## classes.json: the kinds of post

```
{"classes": [
   {"id": "k1", "name": "what it tells and how, in lang, as somebody would say it", "is": "one of these when its first page ...", "not": "looks like one and is not: ...",
    "says": "one short sentence for the reader: what is seen on such a first page",
    "search": ["five wordings as they stand on such first pages, off five posts"], "x": ["four phrases of two or three words, when it is told in words alone"],
    "posts": ["t12", "i7"]}],
 "off_topic": ["t7"], "other_language": ["t9"], "alone": ["t11"], "not_in": {"k3": ["t40"]}, "sells": ["t12"]}
```

`is` and `not` are read by the agents who place the other posts, so they name what is seen, in the market's language or English. `name` and `says` are read by the user. `alone`: on the field, and nobody else does it this way. `not_in` takes a post out again that was placed wrongly. `sells` has the posts, taken off or not, that push an app, a product, a template or a code; they stay in `posts` as well, and the script leaves their accounts out of the count (for a product it counts them and says so). How many took off, and which group a kind is in, is never written here: the script counts it.

## apart/k3.json: one class, taken apart

Written by the agent that gets `raw/apart-k3.txt`, which holds the form. `report.py lead DIR k3` counts what it named on the first pages and names the post the try follows; `report.py apart DIR k3` checks the file.

## report.json: the rest

```
{"title": "the field, and what the report answers",
 "own": {"says": "what came of the user's own posts: how many, what about, what they got; or that they could not be read", "all": ["x90", "x91"], "best": ["x90"], "flat": ["x97"]},
 "unsure": ["what cannot be told from this, or was taken for granted; three at most"],
 "limits": ["what was not searched, came back empty, or was left out of the count"],
 "judge": ["only what to look at besides the number each try names"],
 "link": [["TikTok", "where the address goes", "what to mind"]]}
```

`title` and `unsure` always. `own` when the user has accounts: `all` lists their posts when there are few, `best` and `flat` when there are enough to tell them apart; paragraphs in `says` are divided by `\n`. `link` for a product. Everything else on the pages comes from the other files and is worked out by the script: the four groups with their counts and dots, the wording a kind hangs on, the hits and the flat ones, the pages and comments of the typical posts, which post each try follows and why, how many hits keep within what the user said, the number a try is set against once it is out, and the table of platforms. Say none of it again, and write no count of your own beside it.

Finished posts are no part of this report. When the user asks for one afterwards, `references/finished-pieces.md` says what to add.
