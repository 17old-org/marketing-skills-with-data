# A finished post, when the user asks for one

The report names for each kind the post to follow, what to keep and what to put in of one's own. It writes no post out. This file is for afterwards, when the user says which try they want made: written out in full, as pictures, or as a film. Make that one, three at most, in the folder of the report.

A piece is finished when it goes up as it is. That takes what only the user has, so ask for it once, in one message, when it is not in the conversation yet: the facts and numbers the piece will state, and the pictures or screens it may show. Say what it will cost when a paid call is needed. Nothing about the user is made up to fill a page.

## What there is to show

Write `facts.json` and `material.json`:

- **What only this user can show**: numbers they have, results, before and after, screens, a public list; for a creator, what they do, know or have at hand. When their site publishes data, read enough of it to find six striking cases.
- **Pictures**, in `pics/`, each one looked at: the logo, real screens, store page, demo videos, what the user already posted. For each, `who` is in it, by the name its source gives.

```
facts.json     [{"fact": "The free plan covers 3 projects", "source": "https://...", "read": "2026-01-31", "beside": "what the page says next to it: a later figure, a fall, a hedge; or: nothing"}]
material.json  [{"file": "pics/map.png", "what": "the route screen, whole trip on one page", "who": "nobody", "from": "store page, third screenshot"}]
```

One fact per entry, as it stands at the source, the latest there is. A number worked out from others says how in `fact`, with all of them. `who` is the person seen in a picture, by the name its source gives (every one of them, in a testimonial or a team photo too), or `nobody`. Every picture a page uses is listed; the check sets the people in the picture against the people in the words.

## Make it

Each piece is of one kind the report took apart (`class`) and follows the post its try follows (`after`). **Two pieces are two ideas**: whoever sees both must not think they know the second already. When X or Threads is where it goes, it is a text, after what took off there. A film goes out on TikTok and Instagram alike, and so do the pages of a carousel. **Plan first**, a few lines: page by page the words, the picture, the fact. Take a subject when

- its first page can have what the report's `keep` names. If that is a face, there is a sharp photo of that person where the face fills a third of the width; without it, take another subject;
- **its source agrees with itself.** Read the page to the end and set every number beside the others there: customers times price against revenue, this month against the total. Where they do not fit, take another subject; a note about it saves nothing;
- only this user could have made it: with somebody else's name on the last page it no longer works;
- a reader would not feel cheated to learn what was left out: money from one-off sales, an audience they already had, a fall since. Say it on the page.

Get the pictures now, at full size, and look at each. Then make them:

- **They look like the posts that took off**, never like a flat one and never like an ad. Photos with words over them: `"look": "story"`, on every page, not only the first. Plain text on white, or a snapshot with a line over it: `"look": "plain"`. Every page has one big picture and few big words; a small screenshot on an empty page is what the flat ones look like.
- **On every page, the picture, the words and the number are about the same thing.** A page about one person does not show another.
- Page for page the jobs of the original, in its order and length. One thing per page, and each makes you want the next. No line is taken from the original.
- **A product on screen is the real one**: its own screenshots, moved, enlarged, cropped, marked, with words over them. Never draw its interface, not even after a screenshot: who opens the app finds another one. Draw what is not the app: a map, a calendar on the wall, a number that grows.
- **When the hits are recordings of an app at work and there are only still pictures**, the piece is a `record`: second by second what to open and tap, and the words on it. The user makes it in ten minutes, and it is true. Beside it goes at least one piece that needs nothing.
- **Any other video is delivered as a film**, made with `scripts/draw.py`, as long as the original and with the change at the same second. What the film turns on lies inside `SAFE`, clear of the app's buttons (the sheet of eight moments shows them in grey), and must be seen on a phone by somebody who does not know it is coming: what is empty looks empty and what is full looks full, the picture stands still for a second when it happens, the place itself grows or lights up, and a word or a number on the screen says it. `drawn` says what in it is not a real screen or photo.
- A product once, at the end, small, with an address short enough to type. Caption, and the user's own first comment, which says beforehand what people under the posts you opened doubted first; it answers nobody, for nobody has asked yet. A sound to search for in the app's commercial library.
- Finished means uploaded as it is on its day: no date in it that has not come yet, no blanks such as [your number], nothing the user said may not be said, nothing about them they did not say.

They go into `report.json` as `decks`, `films` and `texts` (the forms are below). `report.py images` draws them and lays each under the post it follows. Look at `raw/sheets/beside-*.jpg` as a stranger with a thumb on the screen, then at every page at full size: cut-off heads, covered words, empty halves only show there. Open every address and do every step a piece names.

**Then fresh eyes, once, for all pieces together**: as soon as the pictures, films, captions and replies stand, a new agent in the background, with the posts they follow, `facts.json`, `material.json` and this:

> These go out within the hour under your name. Open every page at full size, the film second by second, then the caption and the reply. For every page say to yourself: who or what is in the picture, who or what do the words speak of, where does the number come from. Open the source of every number and read what stands beside it. What would embarrass you, mislead someone, or make a stranger scroll on? The wrong person in a picture; a number its own source contradicts; a doubt that is known and not said; a claim with no fact; anything cut off, covered, empty, or too small for a phone; a first page weaker than the ones it follows; a film of which a stranger, without the caption, does not know in the first second what it is; an address or a step that does not work. Lay every screen of the product beside the real one (`pics/`): is there a button, a number, a layout the app does not have? Then see all pieces one after the other as somebody who follows this account: is one of them the other again? Write gate.json: [{"id": "A", "upload": true | false, "seen": [{"what": "what, on which page", "fix": "what puts it right in the picture itself, not a line that excuses it"}]}]. True if you would press the button now.

Mend each point in the piece, the ones called optional too when they are about truth or dates, write what you did into it as `mended` (what changed, not "done"), draw again and look at the changed pages yourself. A piece whose idea does not stand is replaced or dropped: two that are right beat three. No second round. Then `report.py check` and `report.py build` again: the report gains the pieces under the try they belong to, and `images/` the files to upload.

## The forms

Common to all three: `id` (A, B, C...), `name`, `day` (2026-01-31), `where` ("TikTok photos", "X"), `class` (the kind of post it is, `k3`), `after` (the post it follows, `t12`), `because` (why this subject, for this user), `made_of` (the files from material.json it uses, `drawn`, or `words`), and where it applies `caption`, `caption_means`, `reply` (the user's own first comment under it, written before anyone has asked), `reply_means`. `week` in `report.json`, when there are several: `[["2026-01-31", ["what to do besides posting"]]]`.

- **decks**: `look` (`story`, a photo or a screen filling the page and running into black, big words under it; `plain`, as people post: ordinary type on white; with `back` or `photo` words on white strips over a snapshot, and with `back` a `list` or `card` on a white card over it; or `brand`), `type` (`serif` for the titles on those cards), `size` (`3:4` for TikTok photos, `4:5` for Instagram, `9:16`, `1:1`, `16:9` for X, `tall` for a table on X), `brand` (`name`, `logo` a file, `hot` the brand's colour for the first and last page, `paper` a light background, `ink`, `accent` for the bar that matters; the name and logo show on the last page only, unless `"on": "all"`), `foot` (where the numbers are from, short; a slide's own `foot` replaces it), `slides`.
- **films**: `file` (`images/F.mp4`, made with `scripts/draw.py`), `shows` (what is seen, and what it is made from), `drawn` (what in it is not a real screen or photo; or `nothing`), `sound` (what kind to pick in the app). One that only the user can film has no `file` but `record`: `[["0-2 s", "what to open, tap or film", "the words on it", "what they mean"]]`, every step to the end, nothing to be made up by them.
- **texts**: `text`, `text_means`, `pictures` (the files that go out with it, in order; the numbers on them are the numbers in the text).

A slide is `{"top": "small label", "art": {...}, "head": "one sentence", "sub": "one or two short ones", "link": "address, last page only", "bg": "hot | paper | dark", "back": "a photo behind the page", "photos": ["one to three small ones in a row under the title (`plain`)"]}`. Under 9 words in `head`, under 22 in `sub`.

In `story`, `back` is the photo of the page, on every page: another one each time, or another part of it. `at` [0.52, 0.4] is the point of the photo, from its left and top, that stands in the middle of the free part (the face), `zoom` 1 to 3 brings it closer, `value` puts one big number over it, `inset` a logo in the corner, and words between *asterisks* take the colour `accent` of `brand`. With `art` a `shot`, the screen stands large in front of the darkened photo; with a `list`, up to three points do. Capitals only where the original has them. `art` is one of:

| kind | what to give | when |
|---|---|---|
| `number` | `value`, `label`, `tag` | one number carries the page |
| `two` | `a` and `b`, each `label`, `value`, `unit` | a contrast; the best first page |
| `bars` | `items` [[label, value, text over it]], `hot` [which bars] | a change over days; up to 31 bars, label only some |
| `shot` | `src` a file in the folder | the product, a page, a result |
| `photo` | `src` | a full-page photo with the words over it; in `plain`, on white strips as in the app |
| `picture` | `src`, drawn with `scripts/draw.py` | what this user makes visible: a map, a timeline, a before and after |
| `card` | `lines`, `tag` | a quote or a question |
| `list` | `items` [[title, detail]], up to 6 | things to save |
| `table` | `rows` [[left, top, under it]] | with size `tall` |
| `none` | | one sentence fills the page |
