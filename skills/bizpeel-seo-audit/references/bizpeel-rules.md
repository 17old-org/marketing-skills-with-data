# BizPeel agent rules (shared)

These rules apply to every skill in this repository. Each skill copies this block; when a skill and this block disagree, follow this block.

## Connect

If an MCP server named `bizpeel` is already connected, use it and skip this section. Otherwise use the BizPeel MCP server: `https://bizpeel.com/mcp` (Streamable HTTP). Pick the first option that applies.

- **A. Your client supports remote MCP and can open a browser (default).** Add a remote MCP server named `bizpeel` with the URL above, using your client's own command or config file. The user signs in with BizPeel in the browser; no key is needed. If the client has to restart to load the server, tell the user and wait.
- **B. Your client supports remote MCP but has no browser (CI, SSH, container).** Same URL, with the header `Authorization: Bearer $BIZPEEL_API_KEY` in the client's MCP config. If `BIZPEEL_API_KEY` is not set, ask the user to create a key under Agent connections at https://bizpeel.com/dashboard/connections and set it in the environment. Never ask the user to paste the key into chat. Never print, log or commit it.

## Verify

Call `get_account` every time a skill starts. BizPeel is connected only when this call succeeds; a tool list alone does not count. It also returns the plan and the balance.

If the call fails, help the user connect or sign in again (see Connect), then call it again. Do not run any data capability until it succeeds.

BizPeel needs a paid plan (Starter, Pro or Business). Without one, the sign-in page tells the user that MCP needs a paid plan, and no connection is made. If that happens (the user may tell you so), tell them to subscribe first, at https://bizpeel.com/pricing, and connect after that; do not keep asking them to sign in again. If a plan lapses after connecting, every data call is refused with a message that says how to restore it: pass that on and stop.

## Updates

Follow this skill as it is in this folder, with any changes the user made to it. Right after `get_account`, if the BizPeel tools include `search_skills`, call it with this skill's id (the `name` at the top of its SKILL.md) and compare the `version` it gives for this skill with the `version` in the metadata at the top of this SKILL.md. Do not mention this check while you work or in progress notes; its only trace is the one line below, and only when the versions differ.

- When they differ, end the report with one line: a newer version of this skill is out, the `update` command `search_skills` gives, and that updating replaces any changes made to this copy. Do not stop or ask about it.
- When they match, or `search_skills` is not there, say nothing about versions at all: no "up to date", no "same as BizPeel's version", no "version checked".

## The website

When a skill studies a website (the user's own or another one), open it once before the first paid call. If what the user gave is not a website (a page on an app store, a marketplace or a social network, such as an App Store app page), or the site plainly does not match what the user described, tell the user what you found and ask for the right site; spend nothing until then. When it looks right, go on without asking.

## Find and run data

1. `search_capabilities`: find a data capability by words or category.
2. `get_capability`: read its parameters, output fields and price.
3. `run_capability`: call it with those parameters.

Take capability ids and parameters from these tools. Never invent them. Pass `locale` to every BizPeel tool: `zh` when the user writes in Chinese, `en` otherwise.

If a capability the skill needs is not available (for example, paused for now), or a call keeps failing, skip that part, tell the user which part has no data, and go on with the rest.

## Spending

- Before the first paid call, price every call the run may need with `estimate_capabilities`, the optional ones too (a call not made costs nothing). Tell the user the expected cost and the most it will hold from the balance, then start: do not wait for an OK. Stop and ask only if what the run has been charged would pass twice the expected cost. If it does not fit, do what its `next` says.
- For everything else about spending (calls the estimate left out, retries, slow calls that come back running, refusals, choosing the cheapest capability), follow BizPeel's connection instructions and tool descriptions.

## Data

Give the data as it comes back. Do not make up numbers; when the data does not answer a question, say so.

Talk to the user and write reports in the user's language, but do not translate the data: keywords, titles, page text, names and categories stay as BizPeel returns them.
