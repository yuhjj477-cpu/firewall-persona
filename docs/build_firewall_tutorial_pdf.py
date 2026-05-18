from __future__ import annotations

from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BUILD = DOCS / "pdf_build"
HTML_PATH = BUILD / "personal_firewall_easy_tutorial.html"
PDF_PATH = DOCS / "personal_firewall_easy_tutorial.pdf"


CSS = r"""
@page {
  size: Letter;
  margin: 0;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  background: #e9edf3;
  color: #17202c;
  font-family: Calibri, Arial, sans-serif;
  font-size: 10.7pt;
  line-height: 1.32;
}

.page {
  width: 8.5in;
  min-height: 11in;
  margin: 0 auto;
  padding: 0.68in 0.72in 0.62in;
  background: #ffffff;
  position: relative;
  page-break-after: always;
  overflow: hidden;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

.page:last-child {
  page-break-after: auto;
}

.header {
  display: flex;
  justify-content: space-between;
  gap: 0.2in;
  border-bottom: 1px solid #d8dee8;
  padding-bottom: 0.08in;
  margin-bottom: 0.22in;
  color: #667085;
  font-size: 8.7pt;
  letter-spacing: 0.02em;
  text-transform: uppercase;
}

.footer {
  position: absolute;
  left: 0.72in;
  right: 0.72in;
  bottom: 0.36in;
  display: flex;
  justify-content: space-between;
  border-top: 1px solid #e1e6ef;
  padding-top: 0.08in;
  color: #667085;
  font-size: 8.5pt;
}

h1, h2, h3, p {
  margin: 0;
}

h1 {
  color: #0b2545;
  font-size: 27pt;
  line-height: 1.05;
  margin: 0.12in 0 0.05in;
}

h2 {
  color: #2e74b5;
  font-size: 16pt;
  line-height: 1.12;
  margin: 0 0 0.12in;
}

h3 {
  color: #1f4d78;
  font-size: 12pt;
  margin: 0.16in 0 0.06in;
}

p {
  margin-bottom: 0.08in;
}

.subtitle {
  color: #58616d;
  font-size: 13pt;
  margin-bottom: 0.22in;
}

.kicker {
  color: #2e74b5;
  font-weight: 700;
  font-size: 9pt;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin-top: 0.18in;
}

.lead {
  font-size: 12pt;
  line-height: 1.38;
  margin: 0.12in 0 0.16in;
}

.note {
  border: 1px solid #e0b000;
  background: #fff4ce;
  padding: 0.1in 0.12in;
  margin: 0.12in 0;
  border-radius: 4px;
}

.note strong {
  color: #7a5a00;
}

.cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.13in;
  margin: 0.1in 0 0.18in;
}

.card {
  border: 1px solid #d9dee8;
  background: #f8fafc;
  border-radius: 6px;
  padding: 0.12in;
}

.card h3 {
  margin-top: 0;
}

ol, ul {
  margin: 0.04in 0 0.12in 0.28in;
  padding: 0;
}

li {
  margin-bottom: 0.045in;
  padding-left: 0.04in;
}

.code {
  background: #f3f5f8;
  border: 1px solid #d9dee8;
  border-radius: 4px;
  padding: 0.08in 0.1in;
  margin: 0.05in 0 0.12in;
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.7pt;
  line-height: 1.35;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.code.small {
  font-size: 8.2pt;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin: 0.1in 0 0.16in;
  table-layout: fixed;
}

th {
  background: #e8eef5;
  color: #1f4d78;
  font-weight: 700;
}

th, td {
  border: 1px solid #d9dee8;
  padding: 0.075in 0.09in;
  vertical-align: middle;
  text-align: left;
}

td.codecell {
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.4pt;
  overflow-wrap: anywhere;
}

.two-col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.18in;
}

.section-label {
  display: inline-block;
  background: #e8eef5;
  color: #1f4d78;
  border-radius: 4px;
  padding: 0.025in 0.08in;
  font-size: 8.5pt;
  font-weight: 700;
  margin-bottom: 0.09in;
}

.tight h3 {
  margin-top: 0.08in;
}

.mini {
  font-size: 9.4pt;
  color: #344054;
}
"""


def code(text: str, small: bool = False) -> str:
    cls = "code small" if small else "code"
    return f'<pre class="{cls}">{escape(text)}</pre>'


def list_items(items: list[str], ordered: bool = False) -> str:
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{escape(item)}</li>" for item in items) + f"</{tag}>"


def command_table(rows: list[tuple[str, str]]) -> str:
    body = "\n".join(
        f"<tr><td>{escape(goal)}</td><td class=\"codecell\">{escape(command)}</td></tr>"
        for goal, command in rows
    )
    return f"""
<table>
  <colgroup><col style="width: 34%"><col style="width: 66%"></colgroup>
  <thead><tr><th>Goal</th><th>Command</th></tr></thead>
  <tbody>{body}</tbody>
</table>
"""


def page(number: int, title: str, html: str) -> str:
    return f"""
<section class="page" id="page-{number}">
  <div class="header"><span>Personal Firewall Tool</span><span>{escape(title)}</span></div>
  {html}
  <div class="footer"><span>Beginner Windows + Linux Tutorial</span><span>Page {number}</span></div>
</section>
"""


PAGES = [
    (
        "Start Here",
        f"""
<p class="kicker">Beginner Guide</p>
<h1>Personal Firewall Tool</h1>
<p class="subtitle">A very easy tutorial for Windows and Linux</p>
<p class="lead">This guide shows how to install the tool, monitor connections, create rules, preview firewall commands, apply rules, verify policies, and undo changes.</p>
<div class="note"><strong>Safety first:</strong> Use dry-run before applying firewall rules. On Windows, real changes need an Administrator PowerShell. On Linux, real changes need root or sudo.</div>
<h2>Quick Command Map</h2>
{command_table([
    ("Check backend", "pfw backend --check-admin"),
    ("Monitor once", "pfw monitor --once"),
    ("List saved rules", "pfw rules list"),
    ("Preview saved rules", "pfw rules apply --dry-run"),
    ("Apply saved rules", "pfw rules apply"),
    ("Verify saved rules", "pfw rules list"),
])}
<h3>What this tool does</h3>
{list_items([
    "Shows active TCP and UDP connections on your computer.",
    "Lets you save allow/block rules in a JSON file.",
    "Turns saved rules into Windows netsh or Linux iptables commands.",
    "Lets you preview commands before changing the firewall.",
    "Helps you check whether saved policies are active and behaving correctly.",
])}
""",
    ),
    (
        "Install",
        f"""
<h2>1. Install the Tool</h2>
<p>Run these commands once from the project folder. The virtual environment keeps this tool separate from the rest of your computer.</p>
<div class="two-col">
  <div>
    <span class="section-label">Windows</span>
    <ol>
      <li>Open PowerShell.</li>
      <li>Go to the project folder.</li>
      <li>Create and activate a virtual environment.</li>
      <li>Install the tool.</li>
    </ol>
    {code('cd "D:\\WORK (W)\\PROJECTS\\firewall-self-made"\npython -m venv .venv\n.\\.venv\\Scripts\\Activate.ps1\npip install -e .', small=True)}
  </div>
  <div>
    <span class="section-label">Linux</span>
    <ol>
      <li>Open Terminal.</li>
      <li>Go to the project folder.</li>
      <li>Create and activate a virtual environment.</li>
      <li>Install the tool.</li>
    </ol>
    {code('cd /path/to/firewall-self-made\npython3 -m venv .venv\nsource .venv/bin/activate\npip install -e .', small=True)}
  </div>
</div>
<h3>Check that it works</h3>
{code('pfw backend --check-admin')}
<p>You should see one of these backend names:</p>
{list_items([
    "Windows: windows-netsh",
    "Linux: linux-iptables",
    "If current_shell_is_admin is False, monitoring still works. Applying rules needs elevation.",
])}
""",
    ),
    (
        "Monitor Traffic",
        f"""
<h2>2. Monitor Connections</h2>
<p>Monitoring is safe. It only reads active network connections and prints a table.</p>
<div class="cards">
  <div class="card">
    <h3>One snapshot</h3>
    <p>Use this when you want a quick look.</p>
    {code('pfw monitor --once')}
  </div>
  <div class="card">
    <h3>JSON output</h3>
    <p>Use this if another script will read the output.</p>
    {code('pfw monitor --once --json')}
  </div>
</div>
<h3>Live refresh</h3>
<p>This keeps refreshing every 3 seconds. Press Ctrl+C to stop.</p>
{code('pfw monitor --interval 3')}
<h3>What the columns mean</h3>
{command_table([
    ("Proto", "TCP or UDP"),
    ("Local", "Address and port on your computer"),
    ("Remote", "The other computer or service"),
    ("Status", "Connection state, such as LISTEN or ESTABLISHED"),
    ("PID / Process", "The program that owns the connection"),
    ("Rules", "Saved rule IDs that match the connection"),
])}
<div class="note"><strong>Tip:</strong> If process names are missing, try running the terminal as Administrator on Windows or with sudo/root permissions on Linux.</div>
""",
    ),
    (
        "Add Rules",
        f"""
<h2>3. Add Rules Safely</h2>
<p>The easiest habit is: preview the rule, read the command, then apply only when it looks correct.</p>
<h3>Example A: block outbound HTTPS to a test network</h3>
<p class="mini">203.0.113.0/24 is a documentation network. Replace it with the real remote IP or CIDR range you want to control.</p>
{code('pfw rules add --action block --direction out --protocol tcp --remote-ip 203.0.113.0/24 --remote-port 443 --dry-run', small=True)}
<p>When the preview looks right, save the same rule without <strong>--dry-run</strong>:</p>
{code('pfw rules add --action block --direction out --protocol tcp --remote-ip 203.0.113.0/24 --remote-port 443 --description "Block example HTTPS range"', small=True)}
<h3>Example B: block inbound MySQL on port 3306</h3>
{code('pfw rules add --action block --direction in --protocol tcp --local-port 3306 --description "Block inbound MySQL"', small=True)}
<h3>Example C: allow SSH from one trusted IP</h3>
{code('pfw rules add --action allow --direction in --protocol tcp --remote-ip 198.51.100.10 --local-port 22 --description "Allow SSH from trusted IP"', small=True)}
<h3>List saved rules</h3>
{code('pfw rules list')}
<div class="note"><strong>Important:</strong> Saving a rule does not change the OS firewall yet. Real changes happen only when you use --apply on a rule command or run pfw rules apply.</div>
""",
    ),
    (
        "Apply Rules",
        f"""
<h2>4. Apply Rules to the OS Firewall</h2>
<p>Applying rules changes your operating system firewall. Always run the dry-run command first.</p>
<div class="two-col">
  <div>
    <span class="section-label">Windows apply flow</span>
    {list_items([
        "Open PowerShell as Administrator.",
        "Go to the project folder.",
        "Activate the virtual environment.",
        "Preview, then apply.",
    ], ordered=True)}
    {code('cd "D:\\WORK (W)\\PROJECTS\\firewall-self-made"\n.\\.venv\\Scripts\\Activate.ps1\npfw rules apply --dry-run\npfw rules apply', small=True)}
  </div>
  <div>
    <span class="section-label">Linux apply flow</span>
    {list_items([
        "Open Terminal.",
        "Go to the project folder.",
        "Preview with sudo.",
        "Apply with sudo.",
    ], ordered=True)}
    {code('cd /path/to/firewall-self-made\nsudo .venv/bin/pfw rules apply --dry-run\nsudo .venv/bin/pfw rules apply', small=True)}
  </div>
</div>
<h3>Apply one rule immediately</h3>
<p>You can also apply a new rule at the same time you create it.</p>
{code('pfw rules add --action block --direction out --protocol tcp --remote-ip 203.0.113.0/24 --remote-port 443 --apply --dry-run', small=True)}
<p>After checking the preview, remove <strong>--dry-run</strong> to apply it for real.</p>
<div class="note"><strong>Linux note:</strong> This project uses iptables. Some newer Linux systems prefer nftables, but many still provide iptables compatibility.</div>
""",
    ),
    (
        "Verify Policies",
        f"""
<h2>5. Verify Policies Are Working</h2>
<p>Verification means checking three things: the rule is saved, the OS firewall has the rule, and a real connection behaves the way the policy says it should.</p>
<h3>Step 1: check the tool's saved policy</h3>
{code('pfw rules list\npfw rules apply --dry-run', small=True)}
<p>The list should show your rule, and the dry-run command should match the action, direction, protocol, IP, and port you intended.</p>
<div class="two-col">
  <div>
    <span class="section-label">Windows checks</span>
    <p class="mini">Run these in Administrator PowerShell after applying rules.</p>
    {code('Get-NetFirewallRule -DisplayName "PersonalFirewall*" | Format-Table DisplayName,Enabled,Direction,Action\nGet-NetFirewallRule -DisplayName "PersonalFirewall*" | Get-NetFirewallPortFilter\nGet-NetFirewallRule -DisplayName "PersonalFirewall*" | Get-NetFirewallAddressFilter', small=True)}
  </div>
  <div>
    <span class="section-label">Linux checks</span>
    <p class="mini">Run these after applying rules with sudo.</p>
    {code('sudo iptables -S | grep PersonalFirewall\nsudo iptables -L INPUT -n -v --line-numbers\nsudo iptables -L OUTPUT -n -v --line-numbers', small=True)}
  </div>
</div>
<h3>Step 2: test the traffic behavior</h3>
{command_table([
    ("Windows outbound", "Test-NetConnection REMOTE_IP -Port REMOTE_PORT"),
    ("Windows inbound", "From another PC: Test-NetConnection YOUR_PC_IP -Port LOCAL_PORT"),
    ("Linux outbound", "nc -vz REMOTE_IP REMOTE_PORT"),
    ("Linux inbound", "From another PC: nc -vz YOUR_PC_IP LOCAL_PORT"),
])}
<p>For a block rule, the test should fail or time out. For an allow rule, the test should succeed only if the remote service is actually running and no earlier rule blocks it.</p>
<h3>Step 3: compare with the monitor</h3>
{code('pfw monitor --once')}
<div class="note"><strong>Good test habit:</strong> Use a harmless rule first, such as blocking one known test IP or one non-critical port. Avoid testing by blocking DNS, your remote desktop session, or your main internet gateway.</div>
""",
    ),
    (
        "Undo and Troubleshoot",
        f"""
<h2>6. Remove Rules and Troubleshoot</h2>
<h3>Undo a rule</h3>
<p>First list rules and copy the rule ID. Then remove the saved rule. If it was already applied to the OS firewall, also use --apply.</p>
{code('pfw rules list\npfw rules remove RULE_ID\npfw rules remove RULE_ID --apply --dry-run\npfw rules remove RULE_ID --apply', small=True)}
<h3>Where saved rules live</h3>
{list_items([
    "Windows: %APPDATA%\\\\personal-firewall\\\\rules.json",
    "Linux: ~/.config/personal-firewall/rules.json",
    "Custom file: add --rules-file path/to/rules.json before or after the rules command.",
])}
{code('pfw --rules-file ".\\my-rules.json" rules list\npfw rules list --rules-file ".\\my-rules.json"', small=True)}
<h3>Common fixes</h3>
{command_table([
    ("pfw is not recognized", "Activate the virtual environment again."),
    ("Permission denied", "Use Administrator PowerShell or sudo/root."),
    ("Rule did not block", "Check direction, protocol, remote IP, and port."),
    ("Linux allow did not work", "iptables rule order matters; an earlier drop may win."),
    ("Process names are blank", "Run monitor with elevated permissions."),
])}
<h3>Mini glossary</h3>
{list_items([
    "Inbound: traffic coming into your computer.",
    "Outbound: traffic leaving your computer.",
    "Remote IP: the other computer or network.",
    "CIDR: a network range, such as 203.0.113.0/24.",
    "Dry-run: show the command without changing the firewall.",
])}
""",
    ),
]


def build_html() -> str:
    pages = "\n".join(page(i + 1, title, html) for i, (title, html) in enumerate(PAGES))
    return f"<!doctype html><html><head><meta charset=\"utf-8\"><style>{CSS}</style></head><body>{pages}</body></html>"


def write_files() -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    html = build_html()
    HTML_PATH.write_text(html, encoding="utf-8")

    for i, (title, body) in enumerate(PAGES, start=1):
        preview_path = BUILD / f"preview_page_{i}.html"
        preview_path.write_text(
            f"<!doctype html><html><head><meta charset=\"utf-8\"><style>{CSS}</style></head><body>{page(i, title, body)}</body></html>",
            encoding="utf-8",
        )
    print(HTML_PATH)
    print(PDF_PATH)


if __name__ == "__main__":
    write_files()
