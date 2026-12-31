# Changelog

## Unreleased

- Install from `https://mcp.genfeed.ai/mcp` in every manifest and instruction. The `toolsets` query is gone: the server ignored it. Clients installed with the older URL keep working. `scripts/validate.py` refuses the query.

## 0.1.20 — 2026-12-30

- Claude plugin: put the app-tile icon of 0.1.18 (`icon.png`) and the matching `assets/logo.jpg` back. The 0.1.19 restore of the older icon is reverted.

## 0.1.19 — 2026-12-30

- Claude plugin: restore the icon of the published 0.1.9 (`icon.jpg`, byte for byte) in place of `icon.png`, because the directory scan refused the changed image in 0.1.18. `assets/logo.jpg` is restored to the same file. `assets/icon-512.png` (Codex and Antigravity) is unchanged.

- Tell the agent to show a brief before it generates a video or image: `generate_media` with `action: brief` shows the card and nothing is generated until the person presses a generate button. Each version is then its own `generate_media` call with the `briefId`, and `action: versions` shows them as one card to pick from. A video of more than one clip needs an approved plan (`plan_video`, then `start_video`). Added to the combined skill (hard rule 11), `GEMINI.md` and `rules/AGENTS.md`, word for word as in the Genfeed MCP server instructions of genfeed.ai v0.3.41.
- Tell the agent to ask what worked for the brand before it creates a video or image: `get_insights` with `action: worked` returns the brand's own best recent posts and the strongest outliers with their numbers, and the person picks one as the reference. With nothing found, the agent offers to continue without one. Added to the combined skill (hard rule 10), `GEMINI.md` and `rules/AGENTS.md`, in the same shared words.

## 0.1.18 — 2026-12-19

- Use the shared Genfeed app tile for the Claude plugin icon, `assets/icon-512.png` and `assets/logo.jpg`: the white G at 59% of the width on plain `#000000`, rendered from the SVG. The mark itself is unchanged.
- The `tool-snapshot` workflow now refreshes the snapshot itself: when it is behind the latest genfeed.ai release it checks out that tag, runs `scripts/refresh_tools.py` and opens or updates one pull request from `automation/tool-snapshot`. The job stays red, with the same message, until the snapshot on main matches the release.
- Record in `submissions/directories.md` that the OpenAI plugin is in review (package 0.1.14).

## 0.1.17 — 2026-12-04

- Replace the Claude plugin icon and `assets/icon-512.png` (Codex and Antigravity logo) with the Genfeed mark as a plain full-bleed black 512 × 512 PNG: white G on black, no rounded corners or other colour at the edges.

## 0.1.16 — 2026-12-04

- Every client now tells the agent to read the brand's writing rules before it writes content: `get_context` with `action: brand_context`, then follow `writingRules`, or let `generate_text` write it. The brand rule wins over the agent's own style. Added to the combined skill (hard rule 9), the Claude plugin skill, `GEMINI.md`, a new always-on `rules/AGENTS.md`, and a line for a repository's `AGENTS.md` in the Codex section of the README.
- Add an Antigravity plugin at the repository root (`.antigravity-plugin/plugin.json`, `mcp_config.json`, `rules/AGENTS.md`, the shared `skills/genfeed`). It has not been run through `agy plugin validate`, installed or imported in Antigravity from this environment.
- `scripts/validate.py` checks the new manifests, the Antigravity connector URL and that each client file carries the writing-rules instruction.

## 0.1.15 — 2026-12-04

- Claude plugin: serve the directory icon as `icon.png` (512 × 512 PNG) instead of the progressive JPEG, and add `documentationUrl`, `supportUrl` and `termsOfServiceUrl` next to `icon` and `privacyPolicyUrl`, the five fields the directory reads from `plugin.json`.
- Claude plugin README no longer says it is not a published directory listing.

## 0.1.14 — 2026-12-02

- Add the reviewer-accessible OpenAI demo recording URL to the combined skill and MCP package.
- Correct P5 review copy to validate a proposed target and read back a draft, without promising date/time validation or treating a separate target as an attached, schedule-ready draft. Publishing and scheduling behavior is unchanged.

## 0.1.13 — 2026-12-02

- OpenAI listing: lead the long description with one purpose (plan, draft and schedule social content), name the intended users and the limits, and set the category to Creativity. The portal could not confirm the Productivity category against a description that listed every capability. The Claude, Cursor and Grok manifests keep their wording.
- Change review case P5 from schedule-then-cancel to validate-a-schedule and save-a-draft, in `plugin.json`, `submissions/test-cases.md` and the demo script. The review workspace's channel can be a live account, so no review case schedules or publishes.
- Add the support URL (`https://genfeed.ai/contact`) to the OpenAI interface block in `plugin.json` and the Codex manifest; OpenAI's package check blocks submission without it.
- Point `server.json` at the registry name that is live, `ai.genfeed/genfeed`, and replace the description (it said "Approval-first") with the server's own: "Create, review, schedule and publish on-brand posts, images, videos and articles with Genfeed." Its version now follows the server release (0.3.10) instead of the plugin, because the registry picks the latest by semver and 0.2.13-icons.1 is already published.
- Add `submissions/directories.md` (state of every directory listing and the next step) and `submissions/muse.md` (Meta Muse form answers and tool classification).
- Build `genfeed-openai-<version>.zip` for OpenAI's upload-a-ZIP portal and put the review cases and release notes in `plugin.json` so the portal imports them.

## 0.1.12 — 2026-11-26

- Rewrite the skill, the Claude plugin skill, `GEMINI.md`, `README.md`, `llms-install.md` and `AGENTS.md` to the merged MCP tools the server lists since v0.3.4 (each takes `action` plus one `input` object), for example `save_post`, `schedule_release`, `get_context`, `check_channel`, `generate_media` and `check_job`. Scheduling and publishing now follow the server's confirmation step (`confirmed: true` only after the person agrees), and approvals are decided in the Genfeed review inbox: `resolve_approval` is listed only on the staff endpoint.
- State that the server ignores the `toolsets` query and lists every tool the endpoint and role allow.
- Update `submissions/test-cases.md`, `submissions/reviewer-setup.md` and `submissions/demo-script.md` to the current tools. The rest of `submissions/` is unchanged: it records what was sent to reviewers.
- Refresh the tool snapshot and the acceptance worksheet from genfeedai/genfeed.ai v0.3.8 (catalog revision `9e77b08`): 31 tools. Rows for the retired tools are gone and the 25 new rows are `NOT RUN`.
- `scripts/validate.py` now checks every backticked tool name in the skill, both playbooks, `GEMINI.md`, `README.md`, `llms-install.md`, `AGENTS.md`, `CONTRIBUTING.md` and the three submission instruction files against the snapshot.
- Replace the Genfeed Studio pointers in the Claude plugin, README and install notes with plain wording that the Claude connector does not generate media, because the Studio generate page no longer opens. The `submissions/` copy is unchanged: it records what was sent to reviewers.

## 0.1.11 — 2026-10-29

- Refresh the bundled catalog and acceptance inventory to the audited 151-tool source, including the clipper toolset and clip-editor actions. Acceptance rows remain untested until client evidence exists.
- Prefer the native Library gallery, distinguish discovery from callable client tools, and document recovery from a stale client tool list.
- Correct the default-profile description and align every client manifest and skill version.

- Migrate scheduling checks and media uploads to `check_channel` and `upload_media` (`action` plus `input`) in the skill, Claude plugin skill and Gemini instructions, and refresh the tool snapshot and acceptance inventory from the monorepo actions catalog.
- Correct Gemini account and brand discovery instructions and validate its tool references alongside the other client playbooks.

## 0.1.10 — 2026-10-21

- Add a Codex `.codex-plugin/plugin.json` with `interface.logo` and `interface.composerIcon`, and a packaged 512 × 512 PNG (`assets/icon-512.png`, from the approved Genfeed artwork), so the installed plugin no longer shows a placeholder icon.
- Advertise the Genfeed icons (served from `mcp.genfeed.ai/icons/`) in the MCP Registry `server.json`.

## 0.1.9 — 2026-10-12

- Use the owner-approved 500 × 500 JPEG as the bundled Claude plugin icon, matching the directory upload.

## 0.1.8 — 2026-10-06

- Use the existing 1024 × 1024 Genfeed artwork with centered margins for the native Claude plugin icon.

## 0.1.7 — 2026-10-05

- Include the existing Genfeed app icon and explicit public privacy URL in the native Claude listing.

## 0.1.6 — 2026-10-05

- Preserve Grok's root native MCP connector while keeping Claude isolated under `plugins/claude`.
- Correct Claude setup and portal copy to use the dedicated OAuth resource and Studio handoff.
- Cover Claude skill metadata, symlinks and tool references in package validation.

## 0.1.5

- Package Claude content operations separately with a restricted OAuth MCP resource and its own playbook.
- Keep the standard creative plugin and skills for other clients.
- Update Claude installation and publishing docs; production and live review gates remain explicit.

## 0.1.4 - 2026-10-05

- Refresh the 142-tool snapshot from the current curated MCP catalog and expose role requirements.
- Update account, brand, discovery, media generation, upload and scheduler guidance to the current tools.
- Add a reproducible catalog refresh script and reject playbook and acceptance-inventory drift in package validation.
- Keep acceptance cases untested until actual reviewer evidence is recorded.
- Document the single-command Claude Code plugin install with the older-client fallback.

## 0.1.3 - 2026-10-03

- Connect URL profile adds `knowledge`: `core,scheduler,content,generation,analytics,brand,knowledge,onboarding`. The playbook tells agents to call `search_knowledge` before writing anything that must be accurate about the brand, and the previous profile did not list it. Production already serves the `knowledge` toolset (server card, 2026-09-23).
- Skill: correct the bare-URL note; the bare URL lists only the bounded `default` profile.
- `submissions/public-endpoint-check.json` keeps the recorded 2026-09-23 probe URL; re-record it with the outstanding live-client checks.

## 0.1.2 - 2026-09-23

- Enforce stricter OpenAI final listing lengths and supply a recording script, portal copy and per-tool evidence worksheet.
- Correct portable and Claude component declarations; add Codex marketplace discovery.
- Use standard skill metadata and keep optional CLI installation in the setup documentation.
- Include deployed onboarding tools in the shared connection profile.
- Add brand assets and platform submission materials, including honest acceptance and policy gates.
- Validate official schema snapshots, paths, versions and connection consistency; build submission archives in CI.
- Clarify pending approvals and prevent treating approval IDs as completed release IDs.

## 0.1.1 - 2026-09-23

- Connect URL profile is now `core,scheduler,content,generation,analytics,brand`. Production rejected the previous `onboarding` segment (`Unknown toolset(s): onboarding`) because that toolset has no deployed MCP tools yet; the new profile works on today's deploy and after the next one.
- Skill: fallback when the connection tools are absent; `resolve_approval` described as admin-gated.
- Added `.grok-plugin/` (plugin, mcp, marketplace) and root `.mcp.json` for Grok Build; README section for Grok.
- Validate workflow checks every manifest carries the same connect URL.

## 0.1.0 - 2026-09-23

- Initial package: playbook skill, Claude Code marketplace and plugin, Cursor plugin, Gemini CLI extension, Agent Plugins layout, MCP Registry `server.json`, and install docs.
- The MCP server stays in the genfeed.ai monorepo. Manifests point at the hosted Streamable HTTP endpoint.
