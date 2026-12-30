# Brand assets

Existing Genfeed artwork, reused without modification:

- `logo.jpg`: the owner-approved 500 × 500 JPEG, the same file as the Claude plugin icon.
- `../plugins/claude/.claude-plugin/icon.jpg`: the icon the Claude directory approved with plugin 0.1.9. Keep it byte for byte: the directory scan refuses a changed icon.
- `logo.svg`: Genfeed mark from `genfeedai/genfeed.ai`, `apps/app/public/logo.svg`, source commit `206ed91757`.

Use the JPEG where a portal accepts 500 × 500 images, the bundled `icon.jpg` for the Claude plugin, and the SVG for Cursor. Confirm each portal's current size/format requirements before upload; no UI screenshots are supplied because this package has no custom MCP UI. Do not represent these logos as screenshots or review evidence.

`icon-512.png` is the Genfeed app tile as a full-bleed black 512 × 512 PNG, rendered from `genfeedai/genfeed.ai`, `scripts/brand/app-tile.svg`, source commit `1d9186da15` (Codex `logo` and `composerIcon`; the ChatGPT/Codex plugin directory expects a square PNG). Registry and MCP `serverInfo` icons are served by the MCP server at `https://mcp.genfeed.ai/icons/`.
