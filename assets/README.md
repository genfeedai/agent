# Brand assets

Existing Genfeed artwork, reused without modification:

- `logo.jpg`: the Genfeed app tile as a 500 × 500 JPEG, white G at 59% of the width on plain `#000000`. Rendered from `genfeedai/genfeed.ai`, `scripts/brand/app-tile.svg`, source commit `1d9186da15`, like the two PNGs below.
- `../plugins/claude/.claude-plugin/icon.png`: the Genfeed mark as a 512 × 512 PNG, white G on a plain full-bleed black square with no rounded corners. Same file as `icon-512.png`.
- `logo.svg`: Genfeed mark from `genfeedai/genfeed.ai`, `apps/app/public/logo.svg`, source commit `206ed91757`.

Use the JPEG where a portal accepts 500 × 500 images, the bundled PNG for the Claude plugin, and the SVG for Cursor. Confirm each portal's current size/format requirements before upload; no UI screenshots are supplied because this package has no custom MCP UI. Do not represent these logos as screenshots or review evidence.

`icon-512.png` is the same full-bleed black 512 × 512 PNG (Codex `logo` and `composerIcon`; the ChatGPT/Codex plugin directory expects a square PNG). Registry and MCP `serverInfo` icons are served by the MCP server at `https://mcp.genfeed.ai/icons/`.
