# Genfeed for agents

Use Genfeed from an AI assistant to inspect brands, prepare content, generate media,
request scheduled releases, and read analytics. This package contains one playbook
skill and client manifests. The hosted MCP server lives in
[genfeedai/genfeed.ai](https://github.com/genfeedai/genfeed.ai/tree/master/apps/server/mcp).

## Connect

```text
https://mcp.genfeed.ai/mcp?toolsets=core,scheduler,content,generation,analytics,brand,knowledge,onboarding
```

Use Streamable HTTP and sign in with Genfeed OAuth when prompted. A Genfeed account,
workspace access and sufficient credits for paid generation are required. The server lists every tool your endpoint and role allow and ignores the `toolsets` query, which the
packaged URL keeps so installed clients stay valid. Tool availability
depends on the deployed server and your role; counts are not fixed.

OAuth opens a browser for authorization. Social-channel linking also requires the
channel owner's browser consent. A pending Genfeed approval is not a completed
write; some accounts need an authorized reviewer in Genfeed before it can execute.
See [the playbook](skills/genfeed/SKILL.md) and [reviewer setup](submissions/reviewer-setup.md).

## Install by client

### Claude Code

```text
/plugin install genfeed --marketplace genfeedai/agent
```

Requires Claude Code 2.1.275 or newer. On older versions, run `/plugin marketplace add genfeedai/agent`, then `/plugin install genfeed@genfeed`.

The Claude plugin lives in `plugins/claude` and loads only its content-operations playbook and `https://mcp.genfeed.ai/mcp/claude` connector. It does not generate images, video or audio. Open `/mcp`, select Genfeed, and
complete OAuth. Direct MCP-only alternative:

```bash
claude mcp add --transport http genfeed --scope user https://mcp.genfeed.ai/mcp/claude
```

### Cursor

Until a marketplace listing is approved, add this server to Cursor's MCP settings:

```json
{"mcpServers":{"genfeed":{"url":"https://mcp.genfeed.ai/mcp?toolsets=core,scheduler,content,generation,analytics,brand,knowledge,onboarding"}}}
```

Complete OAuth when prompted. This config connects tools; it does not install the
playbook. For skill-only installation use the command below. A published plugin
bundles both. [Cursor submission instructions](submissions/cursor.md).

### Antigravity

This repository is an Antigravity plugin: `.antigravity-plugin/plugin.json` points at the shared `skills/genfeed` playbook, `mcp_config.json` connects the hosted server, and `rules/AGENTS.md` is the always-on rule that sends the agent to the brand's writing rules before it writes content. Install it from the repository:

```bash
agy plugin install genfeedai/agent
```

Complete OAuth when prompted. Validate a checkout with `agy plugin validate --strict .`.

### Codex

For the packaged skill and connector, register this repository's marketplace:

```bash
codex plugin marketplace add genfeedai/agent
```

Refresh/restart the supported desktop client, select the Genfeed source in Plugins,
and install Genfeed. Registration alone does not install it. Direct MCP-only setup:

```bash
codex mcp add genfeed --url "https://mcp.genfeed.ai/mcp?toolsets=core,scheduler,content,generation,analytics,brand,knowledge,onboarding"
codex mcp login genfeed
```

To make Codex follow the brand's writing rules, add this line to the `AGENTS.md` of the repository you write content from. The plugin does not add it for you:

```text
Before you write or generate content for a brand with Genfeed, call `get_context` with `action: brand_context` and follow the `writingRules` it returns, or let `generate_text` with `action: content` write it. The brand rule wins over your own style.
```

If Genfeed discovery describes a tool that Codex cannot call, refresh the client's
MCP tools or reconnect to the same server URL. An existing chat can retain an older
tool list across server updates. `find_tools` describes available tools; it does
not load them into the client. `get_assets` provides the native Library gallery.
After updating a plugin installed from a local marketplace, restart the desktop
app so it picks up the new package files, as described in the
[OpenAI plugin guide](https://developers.openai.com/plugins/build/plugins#install-a-local-plugin-manually).

### ChatGPT

For development, enable Developer mode in Settings → Security and login, then open
[Plugins](https://chatgpt.com/plugins), add the MCP URL above and complete OAuth.
Availability depends on your account and workspace settings. For skill-plus-MCP
local testing, use OpenAI's registered connection workflow in
[the OpenAI guide](submissions/openai.md). Public listing is a separate review.

### Claude chat / Cowork

Add a custom remote connector using `https://mcp.genfeed.ai/mcp/claude` and complete browser OAuth. Use brands, drafts, existing assets, scheduling and analytics here. This connector does not generate media. Install the dedicated Claude playbook where plugins are supported. Read [Claude’s guide](submissions/claude.md) for the separate plugin and connector submissions.

### Grok

[Grok Connectors](https://grok.com/connectors) → New Connector → Custom → paste the
MCP URL and authenticate. This connects Grok chat. The `.grok-plugin/` catalog and
`.mcp.json` separately package the skill and connector for Grok Build.
[Grok publishing instructions](submissions/grok.md).

### Gemini CLI

```bash
gemini extensions install https://github.com/genfeedai/agent
```

The extension uses `httpUrl` and loads `GEMINI.md`. Complete authentication in the
client; do not use a URL containing credentials.

### Skill-only installation

```bash
npx skills add genfeedai/agent
```

This installs the playbook into supported agents. It does **not** register the MCP
server, authenticate, or publish a marketplace listing. Configure the connector
separately. OpenClaw can use the same skill and hosted connector; configure its connection
explicitly. The optional CLI setup is described below.

## API-key fallback

Use only for non-Claude clients that cannot use OAuth. The Claude connector requires browser OAuth. Create a key using the optional CLI:

```bash
genfeed login
genfeed keys create -n "mcp" -p mcp
```

Send it in an `Authorization: Bearer <key>` header. Codex supports
`--bearer-token-env-var GENFEED_API_KEY`. Never store real credentials in the repo,
paste them into a chat, or append them to a URL. On 401, stop and sign in again.

## Verify and troubleshoot

Call `get_context` with `action: account`, then with `action: brands`. Both must succeed. Do not generate,
schedule, or publish during setup, and do not decide an approval; those are decided in the Genfeed review inbox. If a tool is missing,
inspect the [public server card](https://mcp.genfeed.ai/.well-known/mcp/server-card.json)
and report a deployment mismatch. On 403, check the account's role/scopes; do not
retry with another account. Check availability and schemas with `find_tools` (use `name` for an exact tool).

## Privacy and support

Tools send their arguments to `mcp.genfeed.ai`, backed by Genfeed's API and workers.
OAuth discovery identifies `api.genfeed.ai` as issuer. Social connections and media
jobs can contact the providers selected in Genfeed. This package installs no hooks,
local daemon, or telemetry. See the [privacy policy](https://genfeed.ai/privacy),
[terms](https://genfeed.ai/terms), and [support](https://genfeed.ai/contact).

## Distribution

[Submission pack](submissions/README.md) · [Contributing](CONTRIBUTING.md) ·
[Agent-executable setup](llms-install.md) · [Tool snapshot](skills/genfeed/references/tools.md).
`server.json` is an MCP Registry descriptor; committing it does not publish it.
Repository CI validates packaging and builds review artifacts, not authenticated
acceptance or directory approval. License: [MIT](LICENSE).

### Claude content connector

Claude, Claude Code and Cowork use the dedicated content connector at `https://mcp.genfeed.ai/mcp/claude` for brands, drafts, existing assets, scheduling and analytics. This connector does not generate media. This server restriction follows the OAuth grant and cannot be removed by changing toolsets or transports. The standalone skills-only package and other clients retain the full creative playbook; Claude users should install the dedicated Claude plugin.

The endpoint must be deployed and verified before submitting the directory listing. Public approval/publication is not claimed by this package.
