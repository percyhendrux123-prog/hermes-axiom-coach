# Privacy: Axiom Coach plugin for Claude (directory edition)

Applies to the `axiom-coach` plugin in `claude-plugin/coach`, the edition listed in Claude's directory. Last updated 2026-12-03.

## What the plugin is
One written skill: the three Lite calculators (training split, daily macros, cardio calories) as step-by-step rules that Claude follows in the chat. It contains no scripts, hooks, MCP servers, connectors, background processes or network code.

## Data the plugin handles
- **Collects:** nothing. The plugin has no code that runs, so it cannot collect, send or store data.
- **Reads:** only what the person types into the chat (for example age, height, weight, training days), and only to work out the estimate they asked for.
- **Stores:** nothing. The plugin writes no files and keeps no copy of anything.
- **Shares:** nothing. The plugin sends no data to Deploy Axiom or any other party, and it connects to no service.
- **Credentials:** none.
- **Retention:** none by the plugin. The chat itself is kept under Claude's own policy.

## Health information
The calculators give general estimates, not medical advice. Before macro targets the skill asks five health questions, and it stops and points to a doctor when the answers call for it.

## Contact
Questions or issues: https://github.com/percyhendrux123-prog/hermes-axiom-coach/issues
