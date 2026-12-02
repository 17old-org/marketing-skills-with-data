# 带数据的营销 Skill

[English](README.md) | 简体中文

给 Agent 用的 SEO、竞品研究、内容、社媒和广告 Skill，数据已经接好。

大多数营销 Skill 只给 Agent 写了做法，你还得自己去接 SEO 工具和数据账号。这里的 Skill 直接用 [BizPeel](https://bizpeel.com) 的实时数据：关键词、搜索排名、外链、网站流量、AI 搜索可见度、评价、社媒帖子、广告和应用商店。

## Skill 列表

可在 [BizPeel Skills 文档总览](https://bizpeel.com/zh/docs/skills) 浏览每个 Skill 的真实交付节选、适用提问与使用指南：

- [bizpeel-market-opportunity-research](skills/bizpeel-market-opportunity-research/SKILL.md)（市场机会挖掘与验证 · [详情页](https://bizpeel.com/zh/docs/skills/market-opportunity-research)）：从零找出值得先试的细分方向，或验证手里已有的产品想法。
- [bizpeel-customer-research](skills/bizpeel-customer-research/SKILL.md)（用户原话挖掘 · [详情页](https://bizpeel.com/zh/docs/skills/customer-research)）：从评价、讨论和访谈中找出用户痛点、购买行为及其原始出处。
- [bizpeel-keyword-research](skills/bizpeel-keyword-research/SKILL.md)（关键词规划 · [详情页](https://bizpeel.com/zh/docs/skills/keyword-research)）：找出网站该做哪些关键词、先建哪些页面。
- [bizpeel-seo-audit](skills/bizpeel-seo-audit/SKILL.md)（SEO 诊断 · [详情页](https://bizpeel.com/zh/docs/skills/seo-audit)）：找出最该先改的几处，让搜索流量涨起来。
- [bizpeel-keyword-clustering](skills/bizpeel-keyword-clustering/SKILL.md)（关键词分组 · [详情页](https://bizpeel.com/zh/docs/skills/keyword-clustering)）：把关键词按搜索意图分组，每组对到该做的页面。
- [bizpeel-competitor-analysis](skills/bizpeel-competitor-analysis/SKILL.md)（竞品分析 · [详情页](https://bizpeel.com/zh/docs/skills/competitor-analysis)）：看清一个竞品的搜索流量从哪来，找出能抢的机会。
- [bizpeel-competitive-landscape](skills/bizpeel-competitive-landscape/SKILL.md)（竞争格局 · [详情页](https://bizpeel.com/zh/docs/skills/competitive-landscape)）：看清一个赛道在搜索上谁领先、什么内容吃香、哪里还有空白。
- [bizpeel-ai-visibility-audit](skills/bizpeel-ai-visibility-audit/SKILL.md)（AI 曝光诊断 · [详情页](https://bizpeel.com/zh/docs/skills/ai-visibility-audit)）：看 ChatGPT、Gemini、Google AI 回答时提不提你，找出最可能让 AI 提到你的几处改动。
- [bizpeel-ai-prompt-research](skills/bizpeel-ai-prompt-research/SKILL.md)（AI 提示词研究 · [详情页](https://bizpeel.com/zh/docs/skills/ai-prompt-research)）：看人们会问 AI 哪些和你行业相关的问题，回答引用了哪些网站。

## 需要什么

- BizPeel 订阅。Skill 免费安装，用到的数据从你的 BizPeel 余额扣费。
- 支持 Agent Skills 和远程 MCP 服务的 Agent。

Skill 调用付费数据前，会先告诉你预计花费和最多先冻结多少余额，然后直接开始；实际花费要超过预计的 2 倍时，才会停下来问你。余额不够时，开始前就会告诉你。

## 怎么用

1. **安装 Skill**：`npx skills@latest add 17old-org/marketing-skills-with-data --skill bizpeel-keyword-research -g -y`。装在你自己的 Skill 目录里（`-g`），不进当前打开的项目，电脑上的 Agent 一开始就认识它，碰到对得上的需求就会用。
2. **把 Agent 连上 BizPeel**（`https://bizpeel.com/mcp`），直接用大白话说需求，比如「帮我看看 example.com 该做哪些关键词、先建哪些页面」。

装好的 Skill 按你电脑上的那份运行，你改过的内容也算数。有新版时，Agent 会在报告最后用一句话告诉你，并给出更新命令。

## Skill 怎么拿到数据

每个 Skill 都连 BizPeel 的 MCP 服务 `https://bizpeel.com/mcp`。连接、检查账户、找数据和花费的规则写在 [`_shared/bizpeel-rules.md`](_shared/bizpeel-rules.md)。

## 语言

Skill 用英文写。Agent 用你的语言回复、写报告；BizPeel 返回的数据（关键词、标题、网页内容）保持原文，不翻译。

## 许可证

[MIT](LICENSE)
