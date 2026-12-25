# Contributing

Every skill's folder and its `name` start with `bizpeel-` (`skills/bizpeel-seo-audit/SKILL.md`, `name: bizpeel-seo-audit`), so it never takes the place of a same-named skill from another repository in the user's skills folder. BizPeel's site names a skill without the prefix (`bizpeel.com/docs/skills/seo-audit`) and adds it back in the install command.

1. Open a branch for your change and test the skill on at least one real example before opening a pull request.
2. Raise the `version` in the metadata at the top of each `SKILL.md` you changed (`1.0.0` → `1.0.1` for a fix, → `1.1.0` for a new step). Installed copies compare their version with BizPeel's and notify users when a newer release is out.
3. After changing `_shared/bizpeel-rules.md`, run `node scripts/sync-shared-rules.mjs` so every skill carries the updated copy, and raise each affected skill's version.
4. After changing `skills/bizpeel-viral-post-ideas`, run `python3 -m unittest discover tests`. The tests count invented posts, call nothing and cost nothing.
5. Open a pull request describing what changed, why, and what you tested it on.
