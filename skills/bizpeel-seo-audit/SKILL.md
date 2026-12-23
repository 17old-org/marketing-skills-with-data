---
name: bizpeel-seo-audit
description: Check a website's SEO and report the one to three changes most worth making for search traffic that turns into customers, using live data from BizPeel (a site crawl, current rankings, live search results, backlinks and search demand). Use when the user wants a site's SEO audited or reviewed, or when a site gets little or falling Google traffic, does not show up in search, or the user wants to know what to fix first for SEO, even if they never say "audit", as well as SEO 诊断, 网站体检 and 网站没流量.
metadata:
  version: 1.0.10
  bizpeel-capabilities: site-audit, onpage-instant, domain-rank-overview, relevant-pages, ranked-keywords, backlinks-summary, backlinks-top-pages, google-serp, keyword-overview, keyword-suggestions
---

# SEO audit

The goal is a short list of changes that would bring a site more search visitors who could become customers, written so that someone with no SEO background can carry them out. Look at a lot and recommend little. The report opens with one to three recommendations, and each one either wins a clearly larger share of relevant searches or ends a loss the site is really suffering.

Use it to check a site's SEO. To study a competitor or a whole market in depth, use a competitor or market analysis instead.

Read `references/bizpeel-rules.md` before anything else and follow it: connect to BizPeel, check the account, price the work, and never invent data.

## What you need from the user

- **The site** to audit.
- **What the business does** and what it wants from search. If the user has not said, read the homepage, write one sentence for each, and confirm both in a single message. Do not run a long interview.
- **Market**: country and language. Use the United States and English unless the user says otherwise or the site plainly serves another market.

## Plan and price the work

Before the first paid call, price the run at once with `estimate_capabilities`:

- one `site-audit` of the site (`max_pages: 50`);
- one `backlinks-summary` and one `backlinks-top-pages` (`limit: 20`);
- one `domain-rank-overview` and one `relevant-pages` (`limit: 20`);
- one site-level `ranked-keywords` (`type: organic`, `limit: 100`), and one with `page` for each page you will compare (about five, `limit: 50`);
- about fifteen `google-serp` checks at `depth: 20` and `reads: 3`. Which queries you will check is not known yet, so use the site's name in their place: the price of a check does not depend on the query;
- one `keyword-overview` and up to three `keyword-suggestions` (`limit: 100`), in case unmet demand (searches no page answers yet) could change the decision;
- a few `onpage-instant` checks, for pages you might name that the crawl does not reach.

Tell the user the expected cost and the most it will hold. When the expected cost is up to 50 cents, start right away; when it is over 50 cents, ask, and start once they agree. If it does not fit the balance or today's spending cap, do what the tool's `next` says and do not start. If a paid call is refused partway because the balance or today's spending cap has run out, make no more paid calls: tell the user what is done, what is still missing and the amount the refusal names, and carry on from there once they top up; do not start over.

## The data

- `site-audit`: crawls up to 50 pages (`max_pages: 50`) from the homepage by following links. It lists the problems it found, with how many pages each touches and a few example pages, then each crawled page: status, whether it can be indexed and why not, canonical (the URL a page declares as its preferred version), click depth, how many crawled pages link to it, load time and title. It can take a minute or two: while it runs, do the other orientation calls, then fetch its result.
- `onpage-instant`: the basics for one page the crawl did not reach: status code, title, description, H1, word count, internal and external links, and its problems. For its canonical and index directives, read the page yourself.
- `backlinks-summary` and `backlinks-top-pages`: orientation only. How strong the site's links are, and which of its pages hold them. If there is no backlink data, write "no recorded data": it is not a problem.
- `domain-rank-overview` and `relevant-pages`: orientation only. Estimated organic traffic and keyword counts for the site and its strongest pages. They are estimates with no observation date, not measured visits.
- `ranked-keywords`: the queries each page gets its traffic from. Make one site-level call first (`type: organic`, `limit: 100`), then one with `page` for each page you are comparing. The site-level call is only a sample, so a page absent from it may still rank. Each row has its own observation date (`observed_at`); the date on keyword metrics (volume, difficulty) is not when the ranking was seen.
- `google-serp`: every ranking claim in the report rests on one of these live checks. Ask for `depth: 20` and `reads: 3`. Google is read three times for the query and the reads are merged, so `position` on a row is the best place seen across them, not a single Google position. In the report, use `organic_position` (the site's best place among organic results) and its page, counting ten results to a page, so #10 is the last place on page 1 and #11 the first on page 2: "#10 (page 1)", "#11 (page 2)". `seen_in` is how many of the reads showed the site; if it is 1, call the position unconfirmed, and rely on Search Console instead where you can. Write "not in the first 20 results" for any page that does not appear in them. Note the query as run, with its country, language and date, the number of organic results returned and the URL that matched; these go in the evidence section at the end, not in the report's tables. If the lookup itself failed, the position is unknown: do not write "not in the first 20 results".
- Search Console: if this environment gives you the site's Search Console, use its clicks and impressions to tell a page that is hardly seen from one that is seen but rarely clicked. Without access, note the gap in coverage and carry on.
- `keyword-overview` and `keyword-suggestions`: how many people search for what a candidate page is aimed at. A single `keyword-overview` batch of the relevant queries is normally enough. Use `keyword-suggestions` (one call per seed, one to three seeds) only when demand that no page answers yet could change your choice.
- Reading the web (fetch, scrape or search): the site's pages and sitemap, the top results for a query, and competitors' pages.

Stop researching when one more lookup would probably not change which opportunities come out on top. If the user set a budget, stay inside it and say which comparison it ruled out.

## Workflow

### 1. Get your bearings

Check the account. Once that is done, start `site-audit`; while the crawl runs, call `backlinks-summary`, `backlinks-top-pages`, `domain-rank-overview`, `relevant-pages` and the site-level `ranked-keywords`, and read the sitemap and the site's menus. Use the sitemap, not just the pages the crawl sampled, to list the kinds of page the site has: for example product, pricing, comparison or alternatives, tools and templates, guides, categories, services or locations. List only the ones that exist.

A crawl that fails or finds almost nothing (a certificate error, 5xx responses, a single page) comes first: find out why before anything else. When it found only one or two pages because the home page builds its links with JavaScript, price a second `site-audit` with `start_from: sitemap` and run it (this second crawl is not in the first estimate). Try the http/https and www variants and follow the redirects yourself, and search for the business by name. If the domain is dead and the business now lives on another one, the whole recommendation changes to redirecting the old domain to the new one.

### 2. Read the kinds of page that can bring buyers

For each kind of page that could bring in buyers, read the main content (not menus or shared template parts) of at least two pages: the one the ranking data shows doing best, and one doing badly or about average. For each, ask what the searcher is trying to decide or find out, and whether the page gives them specific, correct information with sources, or a stock answer with a name, place or keyword swapped in. Then look at what the top results for the same query offer.

On software sites, check one thing directly: pages comparing the product with a competitor (or offering an alternative to it) and pages about a competitor's pricing are two different kinds of page, because the buyer is asking a different question on each. Read pages of the same kind next to each other. When their visibility is uneven, look for the cause in intent, how specific the content is, links and site strength. A page of that kind that already sits near the top should be protected rather than rewritten.

For every page you might name in the report, confirm the basics from its row in the crawl (or `onpage-instant` if the crawl missed it) and from reading it: status code, canonical, any noindex or other index directive, and which internal links lead to it. Look wider when the crawl missed a kind of page, when pages of one kind perform very unevenly, if a tool or template page proves to have rankings, or if a live search shows a different page from the one you expected.

Do the live checks at this stage, before any drafting. For each candidate page, check its group of queries (the main term and the variants buyers really type), and check both pages whenever you compare one that does well with one that does not. Just before writing, check again the queries the top recommendation depends on. When two checks of one query differ, report the newer result with the older one in brackets, e.g. "#12 (page 2) [first check: #9 (page 1)]", and treat the difference as normal movement within a day, not a trend. A single check cannot serve as a baseline.

### 3. Make a shortlist

Keep a working file, `opportunities.md`, in your working folder (notes for you, not for the user). Give each serious candidate its own row, usually five to ten in all, covering at least three of these kinds:

- a page that gets less search traffic than the demand it is aimed at should bring
- demand that no page meets, including searches for features, frameworks or use cases the product itself claims
- a page that already wins and needs protecting or correcting
- a fault in access, indexing or redirects that is losing visits
- getting visitors who already arrive to take their next step

Columns: pages | what you saw | evidence (each query with its monthly volume, the date, and either "not in the first 20 results" or its position written as "#14 (page 2)") | the change | the searchers and their value to the business | likely gain | effort | biggest uncertainty.

Before ranking the rows, do any lookup that could move one: a volume you lack, a sibling page you have not checked, a query you have not run live.

### 4. Choose

Favour a contained change that directly fixes a problem you have shown, for people likely to buy, with a believable route to a real gain. An opportunity with more search volume but a shakier diagnosis does not win just because it is bigger. Three things go straight to the top: a genuine blocker of access or indexing, a traffic loss you can measure, and a dead domain.

On their own, these never make a row a recommendation: the volume of one sampled query, a fix being easy, a crawler warning, a traffic figure that assumes first place, or a menu or redirect repair with no shown loss of traffic. Such rows go in the table of other options, not among the top three. Never suggest rewriting a page that is already near the top for the query it targets.

Each shortlist row ends up either as a recommendation or in the report's "Other options we weighed" table, with a concrete reason. "Maybe later if sales wants it" is not a reason; "a quarter of the top candidate's demand, and the page is already seventh" is. For the second-best row, write one sentence on why the top choice beats it, and put that sentence in the report.

### 5. Estimate the gain honestly

- Say how the gain would come: ranking for something new, moving up for something already ranked, or more clicks at the same position. If the page ranks already, part of that volume reaches it today, so a scenario built on the full volume makes the gain look bigger than it is.
- Size it on the whole group of queries the change serves rather than one exact term. Where variants overlap, say so instead of counting the same people twice.
- Volumes cover only the market you checked (the United States unless you say otherwise). Never scale them up to a made-up worldwide figure.
- A search is not a visit. Pick a share of clicks, state it, and show the result in a scenario table. A scenario at first place is fine if it is marked as hypothetical, never as a promise.
- If you do not know the site's current traffic, call the result total potential visits, not extra visits, and do not add up queries that overlap.
- You may judge business value from intent and fit with the product; say that it is your judgement. Never make up a conversion rate or revenue.
- If you have no number, say which way it points and why, for example "third for its main query today, so little room to grow".

### 6. Check the draft, then write

Write a draft. Hand the draft and the shortlist to a reviewer, either another agent or model if one is available here, or yourself reading it fresh. The reviewer makes the best case for the strongest row you turned down and says whether the draft deals with it; checks that the evidence for the top recommendation is in the draft; checks that every important finding from step 2 is either a recommendation or a table row; checks dates, countries and how positions are written; and points out bullets that have grown into paragraphs, and jargon. Fix what it raises, check any new fact against the evidence, and only then write the final report.

## The report

Write it in Markdown, titled with the site and "SEO audit". Four sections, in this order:

1. **Start here**: two or three bullets: what to do first, what to do next if anything, and what already works.
2. **Recommendations**: one to three, most important first. Give each a level-3 heading saying what to do and to which page or handful of pages, then:
   - **What to change**: two to four bullets, each starting with a verb, saying what changes, with a link to the page.
   - **Why**: also two to four bullets: the gap you saw, the people searching and their value to the business, the likely gain and the biggest uncertainty. Keep the gain and how sure you are in the same place.
   - A small evidence table: demand and where the site stands now, or the page that does well against the one that does not, or what the page says now against what you propose. The table should need no explanation: the column header carries the country and the date; positions appear as "#10 (page 1)" or as "not in the first 20 results". Do not write "10/17", arrows or result counts; the volume header says "estimated". Only when a limit cannot fit in the headers, add a bullet headed "How to read this". A two-row scenario table, marked hypothetical, is optional.
3. **Other options we weighed**: one table: Option | Finding | Decision. One row per shortlist candidate that was not recommended: first the second-best, with its sentence from step 4, then the rest, and a single row for routine maintenance. Keep each cell short enough to fit on one line of text.
4. **How this report was made**: made with the SEO Audit skill on BizPeel data; a two-line note on coverage and limits; what the run cost (if a call failed or timed out, say which part has no data; if money is still held for it, give the amount and say it goes back to the balance within about an hour); then a `<details><summary>Evidence and working</summary>` block, closed by default, with the crawl sample, the kinds of page you read, the full table of live checks (query, volume, position, organic results returned, time), the calculations and the sources. It must stand on its own: a path to a local file is not evidence.

How to write it: short bullets with one point each, typically 8 to 20 words each. Avoid paragraphs in the Problem / Change / Expected effect pattern, and never sum up the same thing twice. Length is not a target: if the main part grows past roughly two screens, put the supporting detail in the collapsed evidence block; do not delete it. If nothing turns out to be worth doing, say so: report what works and what the audit could not settle, instead of filling every section.

An example recommendation and options table:

```markdown
## Recommendations

### Turn the Billbird pricing page into a real cost comparison

**What to change**

- Replace the generic plan blurb on [/billbird-pricing](URL) with Billbird's current plans and their cost at 5, 20 and 50 clients.
- Add a short "moving over" section: importing invoices, recurring billing, payment links.

**Why**

- Its copy matches three other pricing pages word for word; only the vendor name changes.
- People checking a rival's prices are close to buying, which suits a free trial.
- At first place, roughly 70–110 US visits a month in total. Hypothetical, not a forecast.

| Query | Est. US searches/mo | Tallyo position, US, Nov 12, 2026 |
|-|-:|-|
| billbird pricing | 210 | #14 (page 2) |

## Other options we weighed

| Option | Finding | Decision |
|-|-|-|
| Invoice template library | Not in the first 20 results; 880 est. US searches/mo; templates are images with nothing to download | Second choice. More demand, but the cause is less certain and it needs a full rebuild; fix the pricing page first. |
```

## Rules for the whole run

- Keep the tone calm and plain: no exclamation marks, alarming words or padding, and no em dashes in sentences. Use words like "critical" or "severe" only when they are literally true.
- The first time a technical term appears, explain it in everyday words: 301, canonical, crawler, structured data, meta description.
- What you saw is not proof of why. Look-alike content with uneven rankings, a crawler warning or rows missing from the data do not show a penalty, a page being left out of the index, or why a page sits at the position it holds.
- The day you fetched data is not the day it was observed. Give the date a ranking was seen, or say it is unknown.
- When backlink or ranking data is missing, say "no recorded data"; it does not mean something is wrong.
- Difficulty and volume help you decide; they are not the aim. A small query can matter a lot to a business with valuable customers, and an easy one is not worth doing just because it is easy.
- Keep apart what the data said and what you checked yourself, and state both in the closing section.
