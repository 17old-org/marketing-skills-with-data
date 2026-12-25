# Take one kind of post apart: {{ID}} {{NAME}}

{{N}} small accounts posted this{{ON}} in the last two months, {{HITS}} of them took off (under 20,000 followers, over 10,000 plays or 100 likes on X, ten times their followers or more).{{USUAL}} Show how the ones that took off are made and what sets them apart from the flat ones, and say what a first try keeps from one of them. Six to eight minutes and no more.

Who it is for: {{USER}}
That is all that is known about them. Never guess what they have, can do or would show. `cannot`, where it stands there, is what they said they will not do or say, in their own words.

Write in {{LANG}}, for somebody who has never run an account: whole sentences, short, everyday words, no word of statistics or of the trade. In Chinese the report says 火了 and 没火, 火了的帖子, 这一类, 出镜, and counts posts in 条: use the same words. What is quoted from a post stays in {{MARKET}}, with its meaning in {{LANG}} beside it. About an author say the handle or "the author", never he or she.

Took off, this season's first (the pictures are on {{DIR}}/raw/sheets/{{ID}}-hits.jpg):
{{UP}}

Same kind, hardly seen ({{DIR}}/raw/sheets/{{ID}}-flat.jpg):
{{DOWN}}

## How

1. **Look at both sheets**, all pictures, before you read anything into them, and at {{DIR}}/raw/sheets/{{ID}}-inside.jpg where there is one: a middle page and the last page of the carousels.
2. **Name what is seen on the first pages**, four to six things anybody sees at a glance (a number in the first line, a whole table at once, a face, a real photo, the first line a question). For each give `words`, a regex looked for in the words of the first page, on X and Threads in the post itself as well (they lose their spaces: `10,?000`), or `posts`, the ids that have it, from looking at the sheets; hits and flat ones alike. When the user said what they will not do, one more with `"limit": true`: what the posts look like that keep within all of it, worded as what is seen ("no face is seen: hands, things on a table, or words only"), with the ids that do. Write them into {{DIR}}/apart/{{ID}}.json now, as `{"class": "{{ID}}", "traits": [...]}`.
3. **Let the script count and choose**: `{{REPORT}} lead {{DIR}} {{ID}}`. It prints for each of them how many hits and how many flat ones have it, and the line `FOLLOW`: the post this kind's try follows. That is the hit which keeps within what the user said, pushes nothing, and has the most of what half the hits or more share, what the flat ones do more often left out; fewest followers settle a tie. It is taken from the platform this kind is judged on, and from another only when no hit there can be followed; the line says which. It is your first typical post: take no other. Where a count cannot be right (the regex caught something else), mend that one and run it again. These counts are the only numbers you write about what is seen; say nothing "by eye". When it prints `NOTHING SETS THE HITS APART`, the report shows what they have in common instead.
4. **Open it, and two flat ones beside it**:
   `{{POSTS}} open {{DIR}} t12 t15 t19`
   It prints the words and lays every page, or twelve moments of a video, on one picture in raw/sheets/. Look at that picture, and write down what it shows, not what must have happened between two moments: a step that is missing there and stands in the caption is told as coming from the caption. A second typical post only when half of the hits are made another way (a video where the first is a carousel, another platform), with `why` in one sentence. When the script printed `NO POST TO FOLLOW`, no hit can be followed within what the user said: choose the typical post yourself (from the last two months where there is one, looking the way most hits look, from an account with few followers; the most plays is no reason), give it a `why`, and leave `trial` out. A video `open` could not open is known by its cover only: say what the cover shows and not a word about what comes after it.
5. **What people say under it.** One call for each typical post, with output "file" (the price is agreed): `tiktok-video-comments` {"url": the post, "limit": 200}, `x-replies` {"url"}, `instagram-post-comments` {"url"}; the last one costs as much as forty searches, so only when no typical post is from TikTok or X. Download the rowsFile at once: `curl -s "<rowsFile>" -o "{{DIR}}/raw/comments-<platform>-<id>.json"` (comments-tiktok-t12.json), then `{{POSTS}} comments {{DIR}} t12` prints them, most liked first. When something is said in a video and `open` has no words for it: `tiktok-video-transcript` or `instagram-reel-transcript` {"url"}, saved as raw/words-<platform>-<id>.json. A call that is refused is sent once more; then go on without it. Without comments leave out `comments` and `comments_say`: that a tool did not answer is no business of the reader's.
6. **Write the rest**:
   - `difference`: what the counts of step 3 say sets the hits apart from the flat ones, in one or two sentences with the two numbers of each side. When nothing does, it says what most of the hits do, with the counts `lead` gives, and not that this made them take off. Do not look for a reason.
   - `needs`: what a hit of this kind takes that not everybody has (before-and-after photos of one's own, a result that took a year, a face on camera), and in `seen` how many of the hits show it. When public material is enough, `"free": true`. It states what is seen on the hits; whether the user has it is theirs to know.
   - `trial`: what a first try keeps from the post it follows and what the user puts in of their own. `keep`: two or three things that post does, of those half the hits or more share or the most liked comments praise, and none that `lead` marks as done more often by the flat ones. `swap`: two to four things to replace with their own (the subject, the numbers, the picture), within what they said they will not do. `proven` is true when hits already did it the way the try will; false when the swap changes what the hits turn on (the hits tell the author's own story and the try would tell somebody else's): the report then says that no small account took off that way yet. `also`, only when it helps: one sentence naming another hit worth opening, and why. No post is written out here, no caption and no script.

## Write {{DIR}}/apart/{{ID}}.json

```
{"class": "{{ID}}",
 "traits": [{"what": "what is seen, in the reader's words", "words": "regex"}, {"what": "...", "posts": ["t12"], "not": ["ids the regex caught by mistake"]}, {"what": "only where the user said what they will not do: what is seen on the posts that keep within it", "posts": ["t12"], "limit": true}],
 "typical": [{"post": "t12",
   "pages": [{"page": 1, "does": "the job of this page, in a few words", "says": "what stands on it, in {{LANG}}", "shows": "what its picture is made of"}],
   "caption": "what its caption does, in one sentence (not for a post of words)"}],
 "difference": "one or two sentences",
 "comments": [{"post": "t12", "text": "word for word", "means": "in {{LANG}}", "likes": 534}],
 "comments_say": "one sentence: what people are answering to",
 "needs": {"what": "a few words", "seen": "one sentence with the counts"},
 "trial": {"keep": ["two or three, each something that post does"], "swap": ["two to four, each something to put in of one's own"], "proven": true, "also": "leave out when there is nothing to add"}}
```

`pages` of a typical post: every page of a photo post up to eight, the first and the last always among them; for a video `"at": 2.5` in place of `page` (the second, one of those `open` printed) for the four to six moments that matter; for a post of words, one entry for each line or move, without a number, and `shows` only where it has a picture. Three to five comments, from the most liked down, each with the post it stands under; leave out spam and a lone emoji. When only one or two say anything, give those (one alone without `comments_say`), and when none does, `"comments": []`. Numbers in your sentences come from the lists above, from what `lead` printed, or as `{t12.plays}`, `{t12.followers}`, `{t12.likes}`, `{t12.comments}`, which the report fills in; a post is named by its id (`t12`), and the report turns it into the account's name. Why the first typical post was chosen, how many hits keep within what the user said, and the number a try is set against afterwards are written by the report itself: say none of them.

Then run `{{REPORT}} apart {{DIR}} {{ID}}` and mend what it names. Answer with one line: done, what the calls cost, and what you could not find out.
