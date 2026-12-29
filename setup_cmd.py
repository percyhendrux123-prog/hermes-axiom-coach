"""`hermes axiom-coach setup` and `/axiom-coach`: print the connector steps for one site. Writes nothing.

The plugin never edits Hermes config, never stores a token and makes no network call. It prints
the commands (or the equivalent config block) for the person to run or paste themselves.
"""
import ipaddress
import re
import shlex
from urllib.parse import urlsplit

DEFAULT_NAME = "axiom-coach"
_NAME_RE = re.compile(r"[a-z0-9][a-z0-9_-]{0,39}")
_LABEL_RE = re.compile(r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?")
_SAFE_TEXT_RE = re.compile(r"[A-Za-z0-9.:/\[\]_-]+")
_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def _valid_host(host):
    """A DNS name made of plain labels, or an IP address. Anything else is refused."""
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass
    labels = host.split(".")
    return len(host) <= 253 and len(labels) >= 1 and all(_LABEL_RE.fullmatch(label) for label in labels) \
        and (len(labels) >= 2 or host == "localhost")

USAGE = ("Usage: hermes axiom-coach setup <your app address> [--name <server name>]\n"
         "   or: /axiom-coach <your app address>\n"
         "Example: hermes axiom-coach setup https://your-coach-app.netlify.app\n"
         "Prints the steps to connect Hermes to your copy of the coach app. Writes nothing.")


def normalise_site(raw):
    """Return the site origin (scheme://host[:port]) or raise ValueError with a plain reason."""
    text = str(raw or "").strip()
    if not text:
        raise ValueError("Give the address of your running coach app, for example https://your-coach-app.netlify.app")
    if "://" not in text:
        text = "https://" + text
    parts = urlsplit(text)
    host = (parts.hostname or "").lower()
    if not host or any(ord(c) < 33 or ord(c) > 126 for c in text) or not _valid_host(host):
        raise ValueError("That does not look like a web address.")
    # The marks themselves count: an empty login, query or fragment reads as absent.
    if "@" in parts.netloc or "?" in text or "#" in text:
        raise ValueError("Use the plain site address, with no login, ? or # parts.")
    if parts.scheme == "http" and host not in _LOCAL_HOSTS:
        raise ValueError("Use https. Plain http is only accepted for a copy running on this computer (localhost).")
    if parts.scheme not in ("https", "http"):
        raise ValueError("Use an https:// address.")
    try:
        port = parts.port
    except ValueError:
        raise ValueError("That port number is not valid.") from None
    if port == 0:
        raise ValueError("That port number is not valid.")
    netloc = f"[{host}]" if ":" in host else host
    if port:
        netloc += f":{port}"
    origin = f"{parts.scheme}://{netloc}"
    if not _SAFE_TEXT_RE.fullmatch(origin):  # belt and braces: nothing a shell would treat specially
        raise ValueError("That does not look like a web address.")
    return origin


def render(site, name=DEFAULT_NAME):
    origin = normalise_site(site)
    if not isinstance(name, str) or not _NAME_RE.fullmatch(name):
        raise ValueError("Server name: lowercase letters, numbers, - or _, up to 40 characters.")
    url = f"{origin}/mcp"
    return f"""Axiom Coach: connect Hermes to {origin}
This prints steps only. Nothing was written to your Hermes config.

1. Add the server and mark it untrusted, so writes ask you first:
   hermes mcp add {name} --url {shlex.quote(url)} --auth oauth
   hermes config set mcp_servers.{name}.trust untrusted
   (hermes mcp add may open the sign-in page straight away; that is step 2.)

   Same thing as a config block, if you prefer to paste:
   mcp_servers:
     {name}:
       url: {url}
       auth: oauth
       trust: untrusted

2. Sign in:
   hermes mcp login {name}
   Your browser opens your app's "Connect your AI" page. Either sign in with your app email and
   the code it emails you, then choose what the agent may do (Read-only, or Full control on a
   self-serve plan), or paste a connector code you made in the app (coach: the AI tab in the
   coach console; self-serve: "Connect your own AI" in your app). A code is shown once.
   Hermes keeps the sign-in in its own token store (~/.hermes/mcp-tokens/); this plugin never sees it.

3. Restart Hermes (or start a new session). The app's tools appear as mcp__{name.replace('-', '_')}__*.
   A write (a message, a logged set, a program change) waits for your yes, and in unattended runs
   (cron, hermes chat -q) it is refused, not run. Some Hermes versions (1.1.1 is one) ask before
   reads too, and then unattended reads are refused as well. Exceptions you choose: an answer of
   Session or Always for one tool, /yolo, or approvals.mode: off skip that question.

Open the app: {origin}/
Put it on your Home Screen:
   iPhone: open it in Safari, tap Share, then Add to Home Screen.
   Android: open it in Chrome, tap the menu, then Add to Home screen (or Install app).
The home-screen app, a browser tab and a connected agent all read the same account.

Skills: hermes-axiom-coach:coach-desk, hermes-axiom-coach:my-plan, hermes-axiom-coach:deploy,
hermes-axiom-coach:lite. The Lite calculators (axiom_lite_split, axiom_lite_macros,
axiom_lite_cardio) run locally and need no app."""


def parse_args(raw):
    tokens = str(raw or "").split()
    if tokens and tokens[0] == "setup":
        tokens = tokens[1:]
    name, site = DEFAULT_NAME, None
    i = 0
    while i < len(tokens):
        if tokens[i] == "--name" and i + 1 < len(tokens):
            name = tokens[i + 1]
            i += 2
            continue
        if site is None:
            site = tokens[i]
        else:
            raise ValueError("Give one app address.")
        i += 1
    return site, name


def slash(raw=""):
    try:
        site, name = parse_args(raw)
        if not site or site in ("help", "-h", "--help"):
            return USAGE
        return render(site, name)
    except ValueError as exc:
        return f"{exc}\n\n{USAGE}"


def setup_cli(parser):
    sub = parser.add_subparsers(dest="axiom_coach_action")
    run = sub.add_parser("setup", help="Print the steps to connect Hermes to your coach app (writes nothing)")
    run.add_argument("site", nargs="?", help="Your app address, for example https://your-coach-app.netlify.app")
    run.add_argument("--name", default=DEFAULT_NAME, help="MCP server name to use in the printed steps")


def run_cli(args):
    if getattr(args, "axiom_coach_action", None) != "setup" or not getattr(args, "site", None):
        print(USAGE)
        return 0 if getattr(args, "axiom_coach_action", None) is None else 2
    try:
        print(render(args.site, args.name))
        return 0
    except ValueError as exc:
        print(f"{exc}\n\n{USAGE}")
        return 2
