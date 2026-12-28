# Changelog

Versions are those of the Hermes plugin (`plugin.yaml`). The Claude Code and Grok editions under
`claude-plugin/` carry their own.

## 0.1.2

- The setup command, README and skills no longer say that reads always run unasked. Hermes 1.1.1
  asks before every call on a `trust: untrusted` server, reads included.
- The setup command refuses port 0. It used to drop it and print the address without a port.
- Corrected what is said about health screens: the skills tell the agent not to answer them, and
  nothing on the server or in the calculator can check who did.
- README: a Known limits section; the network disclosure names what the skills ask the agent to read.
- Added SECURITY.md, CI and tests for the disclosure.
