# 带数据的营销 Skill

[English](README.md) | 简体中文

给 Claude Code、Codex、Cursor 等 AI Agent 用的 SEO 和营销 Skill，数据已经接好。大多数营销 Skill 只告诉 Agent 怎么做，你还得自己去接 SEO 工具和数据账号；这里的 Skill 直接用 [BizPeel](https://bizpeel.com) 的实时数据：关键词、搜索排名、外链、网站流量、AI 回答、评价、社媒帖子、广告和应用商店。

用什么语言问都行。Agent 用你的语言回复、写报告；返回的数据（关键词、标题、网页内容）保持原文，不翻译。

## 跑出来是什么样

下面是关键词规划给 tiiny.host 真实跑出来的一段（美国、英文，数据取自 2026-11-24）。Agent 最先指出的机会：手里有 HTML 文件的人一直在搜怎么把它变成链接发给别人，这类搜索一年涨了 91% 到 350%、难度都是 0，搜索结果第一页全是论坛帖，tiiny.host 却没有一页正面回答这个问题。

| 关键词 | 月搜索量 | 难度 | 要做的页面 |
|---|---:|---:|---|
| how to share an html file | 170 | 0 | 新建指南页：How to Share an HTML File as a Link |
| how to share an html file as a link | 50 | 0 | 同上（同一页） |
| html viewer online | 18,100 | 11 | 改版现有工具页 `/html-viewer/` |
| open html file | 880 | 18 | 并入 `/html-viewer/`：加一节「How to open an HTML file」 |
| free static website hosting | 590 | 18 | 把现有的 `/blog/best-static-website-hosting/` 改写成「免费方案对比」，链到 `/free-static-website-hosting/` |
| host pdf online | 140 | 18 | 守住现有的 `/pdf-upload/`：加上传步骤和常见问题 |

完整报告还写了每个词为什么选、今天的 Google 结果长什么样，以及更多机会、风险和下一步。[看完整演示 →](https://bizpeel.com/zh/docs/skills/keyword-research)

## Skill 列表

### 市场调研

| Skill | 能做什么 | 一次大约多少钱 |
|---|---|---|
| [市场机会挖掘与验证](https://bizpeel.com/zh/docs/skills/market-opportunity-research)<br>[`bizpeel-market-opportunity-research`](skills/bizpeel-market-opportunity-research/SKILL.md) | 给它你的技能、预算和想做的海外市场，或者一个产品想法，它告诉你先做哪个方向、怎么起步，或者这个想法值不值得做。 | 约 $0.12 / 次 |
| [用户原话挖掘](https://bizpeel.com/zh/docs/skills/customer-research)<br>[`bizpeel-customer-research`](skills/bizpeel-customer-research/SKILL.md) | 给它一个产品，它读完这个产品和竞品在 Reddit、G2、应用商店等地方的评价，整理出用户的痛点、想要什么和原话。手上有访谈记录、问卷或客服对话，也可以一起给它。 | 约 $0.23 / 次 |

### 搜索（SEO）

| Skill | 能做什么 | 一次大约多少钱 |
|---|---|---|
| [关键词规划](https://bizpeel.com/zh/docs/skills/keyword-research)<br>[`bizpeel-keyword-research`](skills/bizpeel-keyword-research/SKILL.md) | 给它几个想做的话题（比如「发票模板」）和你的网站，它挑出最值得先做、也最有机会排上去的关键词，并告诉你每个词该写什么页面。 | 约 $0.15 / 次 |
| [SEO 诊断](https://bizpeel.com/zh/docs/skills/seo-audit)<br>[`bizpeel-seo-audit`](skills/bizpeel-seo-audit/SKILL.md) | 给它一个网址，它挑出最该先改的一到三处，说清楚为什么、大概能多带来多少流量。 | 约 $0.38 / 次 |
| [关键词分组](https://bizpeel.com/zh/docs/skills/keyword-clustering)<br>[`bizpeel-keyword-clustering`](skills/bizpeel-keyword-clustering/SKILL.md) | 给它一批关键词、一个主题或一个网址，它按搜索意图把词分成几组，每组对到一个该改或该新建的页面。 | 约 $0.35 / 次 |

### 看竞品

| Skill | 能做什么 | 一次大约多少钱 |
|---|---|---|
| [竞品分析](https://bizpeel.com/zh/docs/skills/competitor-analysis)<br>[`bizpeel-competitor-analysis`](skills/bizpeel-competitor-analysis/SKILL.md) | 给它要分析的竞品和你的网站，它查清竞品的搜索流量靠什么拿到，两边一对比，告诉你哪几块最容易抢过来。 | 约 $0.38 / 次 |
| [竞争格局](https://bizpeel.com/zh/docs/skills/competitive-landscape)<br>[`bizpeel-competitive-landscape`](skills/bizpeel-competitive-landscape/SKILL.md) | 给它一类产品（比如「发票软件」）和你的网站，它告诉你这类产品在搜索上谁领先、靠什么赢，你的网站能从哪里切进去。 | 约 $0.65 / 次 |

### AI 搜索（GEO）

| Skill | 能做什么 | 一次大约多少钱 |
|---|---|---|
| [AI 曝光诊断](https://bizpeel.com/zh/docs/skills/ai-visibility-audit)<br>[`bizpeel-ai-visibility-audit`](skills/bizpeel-ai-visibility-audit/SKILL.md) | 给它一个产品，它去问 ChatGPT、Gemini 和 Google AI 推荐同类产品时提不提它，再告诉你先做哪几件事最可能被提到。 | 约 $0.31 / 次 |
| [AI 提示词研究](https://bizpeel.com/zh/docs/skills/ai-prompt-research)<br>[`bizpeel-ai-prompt-research`](skills/bizpeel-ai-prompt-research/SKILL.md) | 给它一个产品，它找出人们会问 AI 的同类问题，看回答引用了哪些网站、提没提这个产品。 | 约 $0.45 / 次 |

### 广告

| Skill | 能做什么 | 一次大约多少钱 |
|---|---|---|
| [竞品广告借鉴](https://bizpeel.com/zh/docs/skills/competitor-ads)<br>[`bizpeel-competitor-ads`](skills/bizpeel-competitor-ads/SKILL.md) | 给它一个竞品网站和你的产品，它查清对手在 Meta、Google、LinkedIn 投了哪些广告、哪几条投得最久、强在哪、广告的短板在哪（包括广告承诺了、定价页却做不到的地方），再给你三条能直接投的广告、搜索词的价格和投放时要注意的地方。过段时间再跑一次，只告诉你变了什么。 | 约 $0.23 / 次 |

### 社交媒体

| Skill | 能做什么 | 一次大约多少钱 |
|---|---|---|
| [低粉爆款选题](https://bizpeel.com/zh/tools/skills/viral-post-ideas)<br>[`bizpeel-viral-post-ideas`](skills/bizpeel-viral-post-ideas/SKILL.md) | 给它一个领域，或者你的账号、产品，它找出粉丝很少却火了的帖子，告诉你现在发什么更容易火、这些帖子是怎么做的，再挑好原帖给你照着做。看中哪条，再让它写成完整文案或做成图。 | 约 $0.50 / 次 |

每个 Skill 的示例提问和使用指南见 [BizPeel Skill 文档](https://bizpeel.com/zh/docs/skills)。

## 开始使用

你需要一个有余额的 BizPeel 账号（跑 Skill 不用订阅，见[计费与限额](https://bizpeel.com/zh/docs/billing)），以及支持 Agent Skills 和远程 MCP 服务的 Agent，比如 Claude Code、Codex、Cursor。

1. **安装 Skill。** 一次装全部 11 个：

   ```bash
   npx skills@latest add 17old-org/marketing-skills-with-data --skill "*" -g -y
   ```

   或者只装一个，名字用上面表格里每个 Skill 下面那一行：

   ```bash
   npx skills@latest add 17old-org/marketing-skills-with-data --skill bizpeel-keyword-research -g -y
   ```

   `-g` 会装到你自己的 Skill 目录，不进当前打开的项目，所以在哪个项目里 Agent 都能用。

2. **把 Agent 连上 BizPeel**（`https://bizpeel.com/mcp`）。各个 Agent 怎么连，见 [连接 Agent（MCP）](https://bizpeel.com/zh/docs/connect-agent)。

3. **直接用大白话说需求**，比如「帮我看看 example.com 该做哪些关键词、先建哪些页面」。Agent 会自己挑对得上的 Skill。

## 花费

Skill 免费安装，跑的时候用到的数据从你的 BizPeel 余额扣，一次大约多少钱见上面的表格。开跑前 Agent 先告诉你预计花费和最多冻结多少，预计超过 $0.50 会先问你。调用失败不扣费。[计费与限额 →](https://bizpeel.com/zh/docs/billing)

## 更新

装好的 Skill 按你电脑上的版本运行，你自己改过的地方也会生效。有新版时，Agent 会在报告最后用一句话提醒，并给出更新命令。

## 怎么拿到数据

每个 Skill 都连 BizPeel 的 MCP 服务。连接、检查账户、找数据和花费的规则写在 [`_shared/bizpeel-rules.md`](_shared/bizpeel-rules.md)。

## 许可证

[MIT](LICENSE)
