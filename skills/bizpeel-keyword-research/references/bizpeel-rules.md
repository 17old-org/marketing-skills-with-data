# BizPeel agent rules (shared)

These rules apply to every skill in this repository. Each skill copies this block; when a skill and this block disagree, follow this block.

## Connect

If an MCP server named `bizpeel` is already connected, use it and skip this section. Otherwise use the BizPeel MCP server: `https://bizpeel.com/mcp` (Streamable HTTP). Pick the first option that applies.

- **A. Your client supports remote MCP and can open a browser (default).** Add a remote MCP server named `bizpeel` with the URL above, using your client's own command or config file. The user signs in with BizPeel in the browser; no key is needed. If the client has to restart to load the server, tell the user and wait.
- **B. Your client supports remote MCP but has no browser (CI, SSH, container).** Same URL, with the header `Authorization: Bearer $BIZPEEL_API_KEY` in the client's MCP config. If `BIZPEEL_API_KEY` is not set, ask the user to create a key under Agent connections at https://bizpeel.com/dashboard/connections and set it in the environment. Never ask the user to paste the key into chat. Never print, log or commit it.

## Verify

Call `get_account` every time a skill starts. BizPeel is connected only when this call succeeds; a tool list alone does not count. It also returns the plan and the balance.

If the call fails, help the user connect or sign in again (see Connect), then call it again. Do not run any data capability until it succeeds.

Any BizPeel account can connect, with or without a plan. Data capabilities and skills are paid from the balance. The report library (`search_projects`, `get_project`, `get_report`, `get_report_chapter`, `get_metrics`, `get_trending`, `export_projects`) and `submit_research` need a Starter, Pro or Founding Lifetime plan. If a library call is refused for the plan, nothing was charged or counted: tell the user once that BizPeel's reports need a plan (https://bizpeel.com/pricing), then go on with the rest of the skill without the library and do not call it again in this run.

## Updates

Follow this skill as it is in this folder, with any changes the user made to it. Right after `get_account`, if the BizPeel tools include `search_skills`, call it with this skill's id (the `name` at the top of its SKILL.md) and compare the `version` it gives for this skill with the `version` in the metadata at the top of this SKILL.md. This is a routine check: its one place in what you write is the line below, and only when the versions differ.

- When they differ, end the report with one line: a newer version of this skill is out, the `update` command `search_skills` gives, and that updating replaces any changes made to this copy. The line is a note for the user, not a question: finish the report as usual.
- When they match, or `search_skills` is not there, say nothing about versions at all: no "up to date", no "same as BizPeel's version", no "version checked".

## The website

When a skill studies a website (the user's own or another one), open it once before the first paid call. If what the user gave is not a website (a page on an app store, a marketplace or a social network, such as an App Store app page), or the site plainly does not match what the user described, tell the user what you found and ask for the right site; spend nothing until then. When it looks right, go on without asking.

## Find and run data

1. `search_capabilities`: find a data capability by words or category.
2. `get_capability`: read its parameters, output fields and price.
3. `run_capability`: call it with those parameters.

Take capability ids and parameters from these tools. Never invent them. Pass `locale` to every BizPeel tool: `zh` when the user writes in Chinese, `en` otherwise.

A call that fails without a charge is usually a passing outage at the supplier: wait about 30 seconds and run it again, up to three tries in all. BizPeel answering that a call timed out is such a failure. Fix a refused call's arguments and send it once more. A call that comes back with status `running` and a `callId` is still working: fetch it with `get_capability_result`, never by running it again. A call that got no answer from BizPeel at all (the tool call itself timed out or lost its connection) may have finished and been charged, and its result is not kept: do not send it again. If a capability the skill needs is not available (for example, paused for now), a call still fails after three tries, or a call got no answer, skip that part, tell the user which part has no data (for a call with no answer, that it may have been charged and that running it again is charged again), and go on with the rest.

## Spending

- Before the first paid call, price every call the run may need with `estimate_capabilities`, the optional ones too (a call not made costs nothing). Tell the user the expected cost and the most it will hold from the balance. When the expected cost is up to 50 cents, start right away. When it is over 50 cents, ask, and wait for their answer before the first paid call, unless they have already agreed to this cost or said any price is fine; once they agree, run it all without asking again. Ask again only if what the run has been charged would pass twice the expected cost. If it does not fit, do what its `next` says. Report a run's cost as the sum of what its calls charged. The balance also moves with the user's other runs and holds that are not yet settled, so never read a billing problem into a change in it.
- For everything else about spending (calls the estimate left out, retries, slow calls that come back running, refusals, choosing the cheapest capability), follow BizPeel's connection instructions and tool descriptions.

## Data

Give the data as it comes back. Do not make up numbers; when the data does not answer a question, say so.

Talk to the user and write reports in the user's language, but do not translate the data: keywords, titles, page text, names and categories stay as BizPeel returns them.
