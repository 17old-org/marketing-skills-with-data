# Marketing skills with data

English | [简体中文](README.zh-CN.md)

SEO and marketing skills for Claude Code, Codex, Cursor and other AI agents, with live data built in. Most marketing skills only tell your agent what to do, and you still have to connect your own SEO tools and data accounts. These run on live data from [BizPeel](https://bizpeel.com): keywords, search rankings, backlinks, website traffic, AI answers, reviews, social posts, ads and app stores.

Ask in any language. Your agent replies and writes the report in yours; the data (keywords, titles, page text) stays as it comes back.

## What a run looks like

An excerpt from a real Keyword Research run for tiiny.host (US, English, data from November 24, 2026). The agent's top finding: people who have an HTML file keep asking how to share it as a link, the searches are up 91% to 350% in a year at difficulty 0, page 1 is forum threads, and tiiny.host has no page that answers the question.

| Keyword | Monthly searches | Difficulty | Page to make |
|---|---:|---:|---|
| how to share an html file | 170 | 0 | New guide: How to Share an HTML File as a Link |
| how to share an html file as a link | 50 | 0 | Same guide |
| html viewer online | 18,100 | 11 | Revamp the existing tool page `/html-viewer/` |
| open html file | 880 | 18 | Add a "How to open an HTML file" section to `/html-viewer/` |
| free static website hosting | 590 | 18 | Rewrite `/blog/best-static-website-hosting/` as a free-plan comparison, linking to `/free-static-website-hosting/` |
| host pdf online | 140 | 18 | Keep `/pdf-upload/` and add upload steps and an FAQ |

The full report also covers why each keyword was picked and what Google shows for it today, more opportunities, risks and next steps. [See the walkthrough →](https://bizpeel.com/docs/skills/keyword-research)

## Skills

### Market research

| Skill | What it does | Typical cost |
|---|---|---|
| [Market Opportunity Research](https://bizpeel.com/docs/skills/market-opportunity-research)<br>[`bizpeel-market-opportunity-research`](skills/bizpeel-market-opportunity-research/SKILL.md) | Give it your skills, budget and target market, or a product idea, and it tells you which niche to enter first and how to start, or whether the idea holds up. | About $0.12 a run |
| [Customer Research](https://bizpeel.com/docs/skills/customer-research)<br>[`bizpeel-customer-research`](skills/bizpeel-customer-research/SKILL.md) | Give it a product. It reads reviews of it and its competitors on Reddit, G2, the app stores and more, and sorts out customers' pains, wants and words. Interview notes, surveys or support conversations you have can go in too. | About $0.23 a run |

### SEO

| Skill | What it does | Typical cost |
|---|---|---|
| [Keyword Research](https://bizpeel.com/docs/skills/keyword-research)<br>[`bizpeel-keyword-research`](skills/bizpeel-keyword-research/SKILL.md) | Give it a few topics (like "invoice templates") and your site. It picks the keywords worth doing first that the site can rank for, and tells you the page to write for each. | About $0.15 a run |
| [SEO Audit](https://bizpeel.com/docs/skills/seo-audit)<br>[`bizpeel-seo-audit`](skills/bizpeel-seo-audit/SKILL.md) | Give it a URL. It picks the one to three changes to make first, says why, and roughly how much traffic they could bring. | About $0.38 a run |
| [Keyword Clustering](https://bizpeel.com/docs/skills/keyword-clustering)<br>[`bizpeel-keyword-clustering`](skills/bizpeel-keyword-clustering/SKILL.md) | Give it a list of keywords, a topic or a URL. It groups the keywords by what searchers want and maps each group to a page to update or create. | About $0.35 a run |

### Competitors

| Skill | What it does | Typical cost |
|---|---|---|
| [Competitor Analysis](https://bizpeel.com/docs/skills/competitor-analysis)<br>[`bizpeel-competitor-analysis`](skills/bizpeel-competitor-analysis/SKILL.md) | Give it the competitor to analyze and your site. It finds what earns the competitor its search traffic, compares the two, and tells you which parts are easiest to take. | About $0.38 a run |
| [Competitive Landscape](https://bizpeel.com/docs/skills/competitive-landscape)<br>[`bizpeel-competitive-landscape`](skills/bizpeel-competitive-landscape/SKILL.md) | Give it a kind of product (like "invoicing software") and your site. It tells you who leads search for it, why they win and where your site can get in. | About $0.65 a run |

### AI search (GEO)

| Skill | What it does | Typical cost |
|---|---|---|
| [AI Visibility Audit](https://bizpeel.com/docs/skills/ai-visibility-audit)<br>[`bizpeel-ai-visibility-audit`](skills/bizpeel-ai-visibility-audit/SKILL.md) | Give it a product. It asks ChatGPT, Gemini and Google AI to recommend products like it, sees whether they name it, and tells you what to do first to get named. | About $0.31 a run |
| [AI Prompt Research](https://bizpeel.com/docs/skills/ai-prompt-research)<br>[`bizpeel-ai-prompt-research`](skills/bizpeel-ai-prompt-research/SKILL.md) | Give it a product. It finds the questions people ask AI about products like it, which sites the answers cite and whether they name this product. | About $0.45 a run |

### Ads

| Skill | What it does | Typical cost |
|---|---|---|
| [Competitor Ad Playbook](https://bizpeel.com/docs/skills/competitor-ads)<br>[`bizpeel-competitor-ads`](skills/bizpeel-competitor-ads/SKILL.md) | Give it a competitor's website and your product. It finds what the competitor runs on Meta, Google and LinkedIn, which ads they keep running and why those work, and where their ads are weak (down to what they promise that their pricing does not deliver), then writes three ads you can run with what the searches cost and what to watch out for. Run it again later for only what changed. | About $0.23 a run |

### Social media

| Skill | What it does | Typical cost |
|---|---|---|
| [Viral Post Ideas](https://bizpeel.com/tools/skills/viral-post-ideas)<br>[`bizpeel-viral-post-ideas`](skills/bizpeel-viral-post-ideas/SKILL.md) | Give it a topic, your account or your product. It finds posts that took off without a big following, shows which kinds work now and how they are made, and gives you one of each to model yours on. Pick one, and it writes yours in full or makes the pictures. | About $0.50 a run |

Example prompts and a guide for each skill are on the [BizPeel Skills docs](https://bizpeel.com/docs/skills).

## Get started

You need a BizPeel account with some balance (running the skills needs no plan: see [Billing & limits](https://bizpeel.com/docs/billing)) and an agent that supports Agent Skills and remote MCP servers, such as Claude Code, Codex or Cursor.

1. **Install the skills.** All eleven at once:

   ```bash
   npx skills@latest add 17old-org/marketing-skills-with-data --skill "*" -g -y
   ```

   Or one, by the name under it in the tables above:

   ```bash
   npx skills@latest add 17old-org/marketing-skills-with-data --skill bizpeel-keyword-research -g -y
   ```

   `-g` puts them in your own skills folder rather than the project you have open, so your agent can use them in every project.

2. **Connect your agent to BizPeel** at `https://bizpeel.com/mcp`. [Connect an agent](https://bizpeel.com/docs/connect-agent) has the steps for each agent.

3. **Ask in plain words**, for example "Find the keywords example.com should target and the pages to build first." Your agent picks the skill that fits.

## Cost

The skills are free to install. The data a run uses comes out of your BizPeel balance; the tables above show what a typical run costs. Before it starts, your agent tells you the expected cost and the most it will hold, and asks you first when it expects to spend over $0.50. Failed calls are not charged. [Billing & limits →](https://bizpeel.com/docs/billing)

## Updates

An installed skill runs as it is on your computer, including any edits you make. When a newer version is out, your agent says so in one line at the end of its report, with the command that updates it.

## How it works

Each skill connects to BizPeel's MCP server. The rules every skill follows for connecting, checking the account, finding data and spending are in [`_shared/bizpeel-rules.md`](_shared/bizpeel-rules.md).

## License

[MIT](LICENSE)
