# Customer research: source by source

Where to find people talking, what to query, and what to pull out. The capability that reads each source is named; everything else is free web reading.

## Reddit

Communities where the audience talks shop, unprompted. Most of the language is in the comments, not the posts.

**Finding the right communities**
- Search the problem and the job title: `reddit-search` with "<problem> tool", "<job title> software", or "best <category>".
- Look for communities by audience: agencies and freelancers (r/agency, r/freelance), founders (r/SaaS, r/Entrepreneur, r/smallbusiness, r/startups), developers (r/webdev, r/devops, r/programming, r/selfhosted), marketers (r/marketing, r/socialmedia, r/SEO), and hobby or lifestyle communities for consumer products.
- Note which subreddits keep coming up in the results: that is where to read more.

**Queries that work**
- `<problem> recommend` / `<problem> alternative` / `<category> suggestions`
- `<competitor> alternative`, `<competitor> vs`, `switched from <competitor>`
- `<product> review`, `is <product> worth it`
- Sort by `top` or `comment_count` with `timeframe: year` for threads people engaged with; `new` for fresh complaints.

**What to look for**
- "What tools do you use for X?" threads: alternatives and vocabulary.
- Complaint threads ("<competitor> keeps doing X"): pains and switching triggers.
- "I finally found a solution" posts: desired outcomes and the words for them.
- Upvote counts on comments: agreement, though the top comment is often the funniest, not the most typical.

Read the six to eight most useful threads in full with `reddit-comments`.

## G2 and Capterra

The richest structured source for software sold to businesses. Read both the product and its competitors.

**The product's own reviews**, in this order: three-star (honest gaps), one-star (failure modes; tell product from support and onboarding problems), five-star (the words for what they love), four-star (the wish buried in praise). Use `sort: lowest` for the first two and `sort: highest` or `recent` for the rest.

**Competitors' reviews**: four-star reviews are the most useful: customers who like the product and still name a gap. On G2, "likes" are their strengths (battlecard material), "dislikes" their weaknesses (openings), "problems solved" the job to be done. Capterra adds what the reviewer switched from and also considered, and their role and industry.

**Mining template**, per review: rating; what they use it for; the main complaint; what they compare it to or came from; role and company size; the quote; the date. Weigh incentivized reviews (marked on Capterra) and old reviews lower and say so.

Trustpilot (`trustpilot-reviews`) skews to consumers; it has no star filter, so read three to five pages (20 each, newest first) to reach the low ratings, and note batches of invited reviews posted on one day. AppSumo reviews, read on the web, are useful for small-business and prosumer software.

## Indie Hackers and Product Hunt

Strong signal for founders, builders and small businesses. Free web reading.

- Indie Hackers: questions about the problem, milestone posts where founders describe their stack and its pains, and comments on launches in the category. Search `site:indiehackers.com "<problem>"`.
- Product Hunt: the discussion on competing products: questions asked before buying (objections), first reactions from early adopters, and "alternatives to X" collections, which show how users map the market. `producthunt-product` gives a product's rating and launches; read its page for the comments.

## Public issue trackers

For open-source and developer products, the issue tracker is where users ask for what is missing and report what breaks, with upvotes counting how many want it. Free web reading.

- Open the repository's issues sorted by 👍 reactions (on GitHub: `is:issue is:open sort:reactions-+1-desc`) and read the top 20; then search the issues for each theme you found elsewhere.
- Record, per issue: the title, the upvotes, the date, labels such as "won't fix" or "planned", and the clearest sentence from the opening post.
- Count an issue's upvotes as demand, but its opening post as one source: upvoters did not say anything.
- Read competitors' trackers the same way when they are public.

## Hacker News

Strong signal for developers and technical buyers; skews to builders and sceptics.

- `hackernews-search` with the category, a competitor, or "Ask HN best tools for <job>", and read the best stories with `hackernews-comments`.
- Read the sceptical comments on competitors' "Show HN" posts.
- Expect critiques of architecture and business model, strong opinions on pricing (especially subscriptions), and first-principles objections heard nowhere else.

## LinkedIn

- Posts by practitioners describing their workflow: "<role> at <company size>" plus a problem; "we used to <old way>, now we <new way>" stories; posts asking for tool recommendations, whose commenters are active buyers. `linkedin-company-posts` and `linkedin-post-comments` read a company's posts and the comments on one post.
- Job postings: a posting admits a pain. Read which tools are required or nice to have (the stack around the product), which metrics the role owns, and what the role spends its time on (the job to be done). Search `site:linkedin.com/jobs "<role>" "<tool or category>"`.

## YouTube

**Videos worth reading**: tutorials for the problem the product solves, "best tools for X in <year>" roundups, and competitors' demos and walkthroughs. Find them with `youtube-search`; read the comments with `youtube-comments`, both `sort: top` and `sort: newest`: the top comments are the most agreeable or funniest, not the most typical.

**In the comments**: "does this work for <case>?" (edge cases and unmet needs), "I tried this but…" (where it fails), "what about <competitor>?" (active evaluation), and timestamps with questions (where the workflow confuses people).

For consumer products, read "<product> review" and "is <product> worth it" videos: commenters often explain their own reasons to buy or quit.

## X

- `x-search` with `"<competitor>"`, `"<problem>" recommend` or `alternative`, `"<category>" is broken` or `frustrated with <category>`; `sort: Top` for posts people engaged with, `Latest` for fresh complaints. Read the replies to a strong post with `x-replies`.
- Look for live complaints about competitors, practitioners discussing their stack, and the people the audience follows.

## Blogs, comparisons and other communities

- Search `"<competitor 1> vs <competitor 2>"` or `"best <category> software <year>"` and read the comments under those posts: their readers are evaluating, and their questions are the ones a sales process must answer.
- Slack and Discord communities, Facebook groups (still strong for small businesses, e-commerce, agencies, coaches) and paid communities: note them as places to go and listen; most cannot be read from here.

## Consumer and mobile products

Consumers do not gather on LinkedIn or G2: they leave traces in app stores, social media and communities around the activity the product serves.

**App Store and Google Play reviews** (`app-store-reviews`, `google-play-reviews`, and Apple's free review feed for more than the latest 100: see SKILL.md): read one- and two-star reviews first (failure modes, unmet expectations), then three-star ("it's good but…"), then five-star (what they love, in their words). Take what they hired the app to do ("I use this to…"), the moment it stopped working for them, what they compared it to or switched from, and the emotional words ("I love how…", "so frustrated that…"). Google Play can filter by `stars`; app versions show whether a complaint is old.

**Amazon reviews**, for physical products or software sold there: read the three-star ones and "Customer questions & answers"; free web reading.

**Reddit hobby and lifestyle communities**: find the subreddit for the activity, not the product (runners, home cooks, parents, language learners), and search it for the app or the problem.

**TikTok and Instagram**: search "<product> review" or "is <product> worth it" on the web and read the comments you can open; BizPeel does not read comments on these two. Questions in comments show unmet needs or unclear positioning, "does this work for…?" the jobs people want it for, "I switched from X" the triggers, and complaints about price, missing features or broken promises.

**YouTube for consumer products**: product reviews ("I tried X for 30 days"), "best apps for <task>" roundups, and creators showing how they use a product.

**Other consumer communities**: Discord servers (gaming, creator tools, productivity), Facebook groups (parents, hobbies, local communities), and dedicated forums (photography, audio, fitness, finance): note them as places to listen.
