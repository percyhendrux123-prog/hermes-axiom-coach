---
name: connect
description: 'Give owner-run steps to connect Grok to an existing coach app.'
disable-model-invocation: true
---

# Connect Grok to your coach app

This is read-only guidance. Never run these commands, change settings, request a token, handle a code, or sign in for the owner.

1. Ask for the app origin. Accept HTTPS; plain HTTP is for `localhost`, `127.0.0.1` or `[::1]` only. Refuse embedded credentials, other paths (except an existing `/mcp` suffix), query, fragment, whitespace or shell metacharacters. Do not guess an address. If they don't have a running app, offer `axiom-coach-full:deploy` for guidance only.
2. Show the owner `grok mcp add --transport http axiom-coach <origin>/mcp` with the validated origin. They sign in themselves through Grok's `/mcps` tab, select the server and press `i` for OAuth. Choose the least app scope they need. If a sign-in flow fails, stop; don't suggest pasting secrets here.
3. They can verify with `grok mcp list` or `/mcps`. The expected prefix is `axiom-coach__`. Grok and the app's own rules both apply. Read before writing and get the owner's explicit approval for each write, even if Grok does not prompt.
4. Owner-run removal: `grok mcp remove axiom-coach` and revoke app access in the app if desired.
