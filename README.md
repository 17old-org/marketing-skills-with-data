# Marketing skills with data

English | [简体中文](README.zh-CN.md)

Agent skills for SEO, competitor research, content, social and ads, with the data already included.

Most marketing skills only give your agent instructions; you still have to connect your own SEO tools and data accounts. These skills run on live data from [BizPeel](https://bizpeel.com): keywords, search rankings, backlinks, website traffic, AI search visibility, reviews, social posts, ads and app stores.

## Skills

Browse interactive examples, starter prompts and guides on the [BizPeel Skills docs](https://bizpeel.com/docs/skills):

- [bizpeel-market-opportunity-research](skills/bizpeel-market-opportunity-research/SKILL.md) ([guide](https://bizpeel.com/docs/skills/market-opportunity-research)): rank niche product opportunities or validate demand, alternatives and economics for an idea you already have.
- [bizpeel-customer-research](skills/bizpeel-customer-research/SKILL.md) ([guide](https://bizpeel.com/docs/skills/customer-research)): trace customer pains and buying behavior to reviews, discussions and firsthand accounts.
- [bizpeel-keyword-research](skills/bizpeel-keyword-research/SKILL.md) ([guide](https://bizpeel.com/docs/skills/keyword-research)): find the keywords a site should target and the pages to build first.
- [bizpeel-seo-audit](skills/bizpeel-seo-audit/SKILL.md) ([guide](https://bizpeel.com/docs/skills/seo-audit)): find the few fixes most likely to grow a site's search traffic.
- [bizpeel-keyword-clustering](skills/bizpeel-keyword-clustering/SKILL.md) ([guide](https://bizpeel.com/docs/skills/keyword-clustering)): group keywords by search intent and map each group to the page that should target it.
- [bizpeel-competitor-analysis](skills/bizpeel-competitor-analysis/SKILL.md) ([guide](https://bizpeel.com/docs/skills/competitor-analysis)): see where one competitor's search traffic comes from and the openings to take from it.
- [bizpeel-competitive-landscape](skills/bizpeel-competitive-landscape/SKILL.md) ([guide](https://bizpeel.com/docs/skills/competitive-landscape)): see who wins search in a market, what works for them, and the gaps left.
- [bizpeel-ai-visibility-audit](skills/bizpeel-ai-visibility-audit/SKILL.md) ([guide](https://bizpeel.com/docs/skills/ai-visibility-audit)): see whether ChatGPT, Gemini and Google's AI name you, and the few changes most likely to get you named.
- [bizpeel-ai-prompt-research](skills/bizpeel-ai-prompt-research/SKILL.md) ([guide](https://bizpeel.com/docs/skills/ai-prompt-research)): find what people ask AI about your market, and which sites the answers cite.

## What you need

- A BizPeel subscription. The skills are free to install; the data they use is paid from your BizPeel balance.
- An agent that supports Agent Skills and remote MCP servers.

Before a skill makes paid calls, it tells you the expected cost and the most it will hold from your balance, then starts. It stops to ask you only if the cost would pass twice the estimate. If your balance cannot cover it, the skill tells you before it starts.

## How to use

1. **Install the skill**: `npx skills@latest add 17old-org/marketing-skills-with-data --skill bizpeel-keyword-research -g -y`. It goes into your own skills folder (`-g`), not the project you have open, so every agent on your computer knows it from the start and uses it whenever a request fits.
2. **Connect your agent to BizPeel** (`https://bizpeel.com/mcp`) and ask in plain words, for example "Find the keywords example.com should target and the pages to build first."

An installed skill runs as it is on your computer, with any changes you make to it. When a newer version is out, the agent says so in one line at the end of its report, with the command that updates it.

## How the skills reach the data

Every skill connects to the BizPeel MCP server at `https://bizpeel.com/mcp`. The shared rules in [`_shared/bizpeel-rules.md`](_shared/bizpeel-rules.md) cover connecting, checking the account, finding data and spending.

## Language

The skills are written in English. Your agent replies and writes reports in your language; the data from BizPeel (keywords, titles, page text) stays as it comes back, untranslated.

## License

[MIT](LICENSE)
