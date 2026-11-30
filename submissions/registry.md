# MCP Registry

The root `server.json` describes `ai.genfeed/genfeed` as a hosted `streamable-http`
server. It is not an npm package and does not require publishing a local server binary.

The name is the one already live in the registry (versions 0.2.12 to 0.2.13-icons.1),
proved by the `v=MCPv1` TXT record on the apex of `genfeed.ai`, so a publish needs the
matching private key, not a GitHub login. The `io.github.genfeedai/genfeed` name that
this file used before was never published.

`version` follows the Genfeed server release, not the plugin. The registry picks the
latest version by semver comparison, so a lower number would be stored but never shown
as latest. The last published version is 0.2.13-icons.1; the next one must be greater.
`description` is limited to 100 characters.

Follow the official [remote-server publishing guide](https://github.com/modelcontextprotocol/registry/blob/main/docs/modelcontextprotocol-io/quickstart.mdx)
and the [publisher documentation](https://github.com/modelcontextprotocol/registry/tree/main/docs).
Use the official publisher, log in with `mcp-publisher login dns --domain genfeed.ai` (private key in `MCP_PRIVATE_KEY`),
then run `mcp-publisher publish`.
Do not invent registry credentials or a verification token. Record the returned
registry entry and published version; a committed descriptor is not publication.

Registry publication does not automatically publish Cursor, Claude, OpenAI or Grok
listings. It can proceed separately once its own ownership and endpoint checks pass.
