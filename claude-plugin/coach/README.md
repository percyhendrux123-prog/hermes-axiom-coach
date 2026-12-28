# Axiom Coach for Claude

Axiom Coach gives Claude the three calculators from the open Lite app, written out as step-by-step rules: a training split, daily macro targets, and a cardio calorie estimate. Before macro targets, Claude asks five health questions and stops when the answers call for a doctor. The split and cardio rules don't ask them. No account, no network, nothing saved.

Built by Deploy Axiom.

## What it adds

One skill. Claude loads it when the task matches.

| Skill | What it does |
|---|---|
| `axiom-coach:lite` | The training split, macro and cardio rules, with five health questions before macro targets |

## Try it

Ask Claude, with the plugin on:

1. "Build me a 4-day training split. I train at home with dumbbells and have a sore lower back."
2. "Work out my daily macros for fat loss. Female, 34, 5 ft 6 in, 160 lb, lightly active."
3. "How many calories did I burn on the treadmill: 40 minutes at 3.5 mph, 6 percent incline, 190 lb?"

## Limits

- Results are estimates for general education, not medical advice. Every result carries that line.
- Claude does the arithmetic itself from the written rules, so it shows each step for the person to check.
- Nothing is saved and nothing syncs across devices.
- The skill tells Claude never to answer anyone's health screen or confirm a doctor's clearance. That is an instruction, not a lock: answer the questions yourself.

## This edition and the full one

This is the edition listed in Claude's directory. It holds only the Lite rules. The same repository also has a fuller Claude Code plugin for people who run their own copy of the open coach app, and a separate plugin that runs the calculators as local tools. Those are installed from the repository's own marketplace, not from the directory; see the [repository README](https://github.com/percyhendrux123-prog/hermes-axiom-coach#claude-code) for what they do and how to install them.

## Before you install

- **Files it reads:** its own skill files when Claude loads one. **Files it writes:** none.
- **Network:** none. **Connectors or MCP servers:** none.
- **Scripts, hooks, subprocesses, background work, model calls:** none. Stored credentials, telemetry: none.

## Check it yourself

```
claude plugin validate --strict --profile directory claude-plugin/coach
python3 -m unittest discover -s claude-plugin/tests
```

## Works with

- The open Lite app: <https://github.com/percyhendrux123-prog/pkfit-lite-open>

## Licence and names

Code: MIT, see `LICENSE`. Names and marks are not licensed: "Axiom", "Deploy Axiom", "Axiom Coach", "PKFIT", "PKFIT SYSTEM", "PKFIT LITE", "Operate Fitness", their logos, and Percy Keith's name and likeness. You may say your project is based on this one. You may not use those names or marks for your own product, service or hosted copy, or in a way that suggests we run or endorse it. This plugin is not affiliated with or endorsed by Anthropic.

## How it was made

I designed it, set the rules for what it may say and refuse, and tested it on my own system. AI agents wrote the files under my spec and review.

Deploy Axiom. MIT license.

## Grok Build (Terminal UI)

**On Grok:** Written Lite rules only. No process, connector, network or file access. Install this or Coach Full to avoid two Lite rule skills.

No Claude hooks; shared `lite` skill.

Use `grok inspect --json` with the plugin root to verify discovery and trust before relying on this port.
