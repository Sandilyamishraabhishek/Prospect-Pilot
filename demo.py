"""
demo.py — Runs the full pipeline with realistic mock data.
Use this to see the pipeline flow without real API keys.
Run: python demo.py stripe.com
"""
import sys
import csv
import time
import argparse
from datetime import datetime
from unittest.mock import patch
from rich.console import Console
from rich.table import Table
from rich.prompt import Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn

# ── Realistic mock responses ──────────────────────────────────────────────────

MOCK_LOOKALIKES = {
    "stripe.com":   ["braintreepayments.com", "adyen.com", "square.com", "mollie.com", "paddle.com"],
    "notion.so":    ["coda.io", "airtable.com", "clickup.com", "monday.com", "craft.do"],
    "default":      ["acme-corp.com", "globex.io", "initech.com", "umbrella-co.com", "soylent.com"],
}

MOCK_PEOPLE = [
    {"name": "Sarah Chen",     "title": "CEO",              "linkedin_url": "https://linkedin.com/in/sarahchen"},
    {"name": "Marcus Rivera",  "title": "VP of Sales",      "linkedin_url": "https://linkedin.com/in/marcusrivera"},
    {"name": "Priya Nair",     "title": "Founder & CTO",    "linkedin_url": "https://linkedin.com/in/priyanair"},
    {"name": "Tom Whitfield",  "title": "Head of Growth",   "linkedin_url": "https://linkedin.com/in/tomwhitfield"},
    {"name": "Lena Bauer",     "title": "Director of Ops",  "linkedin_url": "https://linkedin.com/in/lenabauer"},
    {"name": "James Okoro",    "title": "CEO",              "linkedin_url": "https://linkedin.com/in/jamesokoro"},
    {"name": "Aiko Tanaka",    "title": "VP Engineering",   "linkedin_url": "https://linkedin.com/in/aikotanaka"},
    {"name": "Felix Dupont",   "title": "Founder",          "linkedin_url": "https://linkedin.com/in/felixdupont"},
]

MOCK_EMAILS = {
    "sarahchen":    "s.chen@braintreepayments.com",
    "marcusrivera": "m.rivera@adyen.com",
    "priyanair":    "priya@square.com",
    "tomwhitfield": "t.whitfield@mollie.com",
    "lenabauer":    "lena.bauer@paddle.com",
    "jamesokoro":   "j.okoro@coda.io",
    "aikotanaka":   "a.tanaka@airtable.com",
    "felixdupont":  "felix@clickup.com",
}

# ─────────────────────────────────────────────────────────────────────────────

console = Console()

def fake_sleep(t):
    """Replace time.sleep with a fast fake for demo."""
    time.sleep(min(t, 0.05))

def save_results_to_csv(prospects, seed_domain):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"prospects_{seed_domain.replace('.', '_')}_{timestamp}.csv"
    fieldnames = ["company", "name", "title", "linkedin", "email"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(prospects)
    return filename

def run_demo(seed_domain: str, lookalike_count: int = 5):
    console.rule("[bold blue]>> Cold-Outreach Pipeline -- DEMO MODE[/]")
    console.print(f"  Seed domain : [bold cyan]{seed_domain}[/]")
    console.print(f"  Lookalikes  : [bold]{lookalike_count}[/]")
    console.print(f"  [dim](All API calls are simulated with realistic mock data)[/]\n")
    time.sleep(0.5)

    # ── Stage 1: Lookalike Companies ─────────────────────────────────────────
    console.print("[bold green]Stage 1:[/] Sourcing lookalike companies via Ocean.io…")
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), transient=True) as p:
        t = p.add_task("[cyan]Querying Ocean.io lookalike endpoint…")
        time.sleep(1.2)
        p.remove_task(t)

    lookalikes = (MOCK_LOOKALIKES.get(seed_domain) or MOCK_LOOKALIKES["default"])[:lookalike_count]
    console.print(f"  [+] Found [bold]{len(lookalikes)}[/] lookalike domains:")
    for d in lookalikes:
        console.print(f"    • [cyan]{d}[/]")

    # ── Stage 2 & 3: Decision Makers + Emails ────────────────────────────────
    console.print("\n[bold green]Stage 2 & 3:[/] Enriching decision makers via Prospeo + Eazyreach…")
    prospects = []
    people_pool = list(enumerate(MOCK_PEOPLE))

    with Progress(SpinnerColumn(), TextColumn("{task.description}"), transient=True) as p:
        for i, domain in enumerate(lookalikes):
            t = p.add_task(f"[cyan]Processing {domain}…")

            # Pick 1-2 people per domain from the pool, cycling
            dm_count = 1 + (i % 2)
            dms_for_domain = [MOCK_PEOPLE[(i * 2 + j) % len(MOCK_PEOPLE)] for j in range(dm_count)]

            time.sleep(0.4)
            p.remove_task(t)

            console.print(f"\n  [cyan]{domain}[/] — {len(dms_for_domain)} decision maker(s):")
            for dm in dms_for_domain:
                slug = dm["linkedin_url"].split("/in/")[-1]
                email = MOCK_EMAILS.get(slug, f"{slug}@{domain}")
                prospects.append({
                    "company":  domain,
                    "name":     dm["name"],
                    "title":    dm["title"],
                    "linkedin": dm["linkedin_url"],
                    "email":    email,
                })
                time.sleep(0.2)
                console.print(f"    [+] [white]{dm['name']}[/] ({dm['title']}) -> [green]{email}[/]")

    # ── Save CSV ──────────────────────────────────────────────────────────────
    csv_file = save_results_to_csv(prospects, seed_domain)
    console.print(f"\n  [*] Prospect list saved to: [bold]{csv_file}[/]")

    # ── Safety Checkpoint ─────────────────────────────────────────────────────
    console.print("\n[bold yellow]─── Safety Checkpoint ───[/]")
    table = Table(show_header=True, header_style="bold magenta", show_lines=True)
    table.add_column("Company",  style="cyan",  no_wrap=True)
    table.add_column("Name",     style="white")
    table.add_column("Title",    style="dim white")
    table.add_column("Email",    style="green")
    for p in prospects:
        table.add_row(p["company"], p["name"], p["title"], p["email"])
    console.print(table)

    confirm = Confirm.ask(f"\nReady to send [bold]{len(prospects)}[/] emails via Brevo? [dim](demo — no real emails)[/]")
    if not confirm:
        console.print("[yellow]Pipeline aborted. No emails were sent.[/]")
        return

    # ── Stage 4: Send Emails ──────────────────────────────────────────────────
    console.print("\n[bold green]Stage 4:[/] Sending outreach emails via Brevo…")
    success_count = 0
    for p in prospects:
        time.sleep(0.25)
        console.print(f"  [green][SENT][/] -> {p['name']} <{p['email']}>")
        success_count += 1

    # ── Final Summary ─────────────────────────────────────────────────────────
    console.print(f"\n[bold blue][DONE] Pipeline Complete![/]")
    console.print(f"  Emails sent : [green]{success_count}[/] / {len(prospects)}")
    console.print(f"  Results CSV : [dim]{csv_file}[/]")
    console.rule()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Demo run of the Cold-Outreach Pipeline (no real API keys needed)")
    parser.add_argument("domain", nargs="?", default="stripe.com", help="Seed domain (default: stripe.com)")
    parser.add_argument("--lookalikes", type=int, default=5, help="Number of lookalikes (default: 5)")
    args = parser.parse_args()
    run_demo(args.domain, args.lookalikes)
