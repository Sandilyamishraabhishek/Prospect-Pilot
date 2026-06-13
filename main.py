import os
import sys
import csv
import argparse
from datetime import datetime
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.prompt import Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
from pipeline import OceanIOClient, ProspeoClient, EazyreachClient, BrevoClient

# Load environment variables
load_dotenv()

console = Console()


def save_results_to_csv(prospects: list, seed_domain: str) -> str:
    """Saves the prospect list to a timestamped CSV file and returns the filename."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"prospects_{seed_domain.replace('.', '_')}_{timestamp}.csv"
    fieldnames = ["company", "name", "title", "linkedin", "email"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(prospects)
    return filename


def main():
    parser = argparse.ArgumentParser(
        description="Automated Cold-Outreach Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py example.com
  python main.py stripe.com --lookalikes 10
        """
    )
    parser.add_argument("domain", help="The seed company domain (e.g., example.com)")
    parser.add_argument(
        "--lookalikes", type=int, default=5,
        help="Number of lookalike companies to source (default: 5)"
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Run the full pipeline but skip sending emails (for testing)"
    )
    args = parser.parse_args()
    seed_domain = args.domain

    # ─────────────────────────────────────────────
    # Validate environment / API keys
    # ─────────────────────────────────────────────
    ocean_api_key    = os.getenv("OCEAN_IO_API_KEY")
    prospeo_api_key  = os.getenv("PROSPEO_API_KEY")
    eazyreach_api_key = os.getenv("EAZYREACH_API_KEY")
    brevo_api_key    = os.getenv("BREVO_API_KEY")
    sender_name      = os.getenv("SENDER_NAME", "Sales Rep")
    sender_email     = os.getenv("SENDER_EMAIL", f"hello@{seed_domain}")

    missing_keys = [name for name, val in [
        ("OCEAN_IO_API_KEY", ocean_api_key),
        ("PROSPEO_API_KEY", prospeo_api_key),
        ("EAZYREACH_API_KEY", eazyreach_api_key),
        ("BREVO_API_KEY", brevo_api_key),
    ] if not val or val.startswith("your_")]

    if missing_keys:
        console.print("[bold red]Error:[/] The following API keys are not configured in your .env file:")
        for k in missing_keys:
            console.print(f"  • [yellow]{k}[/]")
        console.print("\nCopy [bold].env.example[/] to [bold].env[/] and fill in your credentials.")
        sys.exit(1)

    # ─────────────────────────────────────────────
    # Initialize Clients
    # ─────────────────────────────────────────────
    ocean     = OceanIOClient(ocean_api_key)
    prospeo   = ProspeoClient(prospeo_api_key)
    eazyreach = EazyreachClient(eazyreach_api_key)
    brevo     = BrevoClient(brevo_api_key, sender_name, sender_email)

    console.print(f"\n[bold blue]🚀 Cold-Outreach Pipeline[/] — Seed domain: [bold]{seed_domain}[/]")
    if args.dry_run:
        console.print("[bold yellow]⚠  DRY-RUN mode active — emails will NOT be sent.[/]")

    # ─────────────────────────────────────────────
    # STAGE 1: Ocean.io — Lookalike Companies
    # ─────────────────────────────────────────────
    console.print("\n[bold green]Stage 1:[/] Sourcing lookalike companies via Ocean.io…")
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), transient=True) as progress:
        task = progress.add_task("Fetching lookalikes…")
        lookalike_domains = ocean.get_lookalike_domains(seed_domain, limit=args.lookalikes)
        progress.remove_task(task)

    if not lookalike_domains:
        console.print("[red]No lookalike domains found. Exiting.[/]")
        sys.exit(0)

    console.print(f"  ✔ Found [bold]{len(lookalike_domains)}[/] domains: {', '.join(lookalike_domains)}")

    # ─────────────────────────────────────────────
    # STAGE 2 & 3: Prospeo + Eazyreach — Contacts & Emails
    # ─────────────────────────────────────────────
    console.print("\n[bold green]Stage 2 & 3:[/] Enriching decision makers via Prospeo + Eazyreach…")
    prospects = []

    with Progress(SpinnerColumn(), TextColumn("{task.description}"), transient=True) as progress:
        for domain in lookalike_domains:
            task = progress.add_task(f"Processing {domain}…")

            decision_makers = prospeo.find_decision_makers(domain)
            console.print(f"  • [cyan]{domain}[/] → {len(decision_makers)} decision maker(s) found")

            for dm in decision_makers:
                linkedin_url = dm.get("linkedin_url")
                if not linkedin_url:
                    continue

                email = eazyreach.resolve_email(linkedin_url)
                if email:
                    prospects.append({
                        "company": domain,
                        "name":    dm.get("name", "Unknown"),
                        "title":   dm.get("title", "Unknown"),
                        "linkedin": linkedin_url,
                        "email":   email
                    })
                    console.print(f"    ✔ {dm.get('name')} <{email}>")
                else:
                    console.print(f"    ✗ {dm.get('name')} — email not resolved")

            progress.remove_task(task)

    if not prospects:
        console.print("\n[red]No verified contacts found. Exiting.[/]")
        sys.exit(0)

    # ─────────────────────────────────────────────
    # Save prospects to CSV
    # ─────────────────────────────────────────────
    csv_file = save_results_to_csv(prospects, seed_domain)
    console.print(f"\n[dim]📄 Prospect list saved to:[/] [bold]{csv_file}[/]")

    # ─────────────────────────────────────────────
    # SAFETY CHECKPOINT
    # ─────────────────────────────────────────────
    console.print("\n[bold yellow]─── Safety Checkpoint ───[/]")
    table = Table(show_header=True, header_style="bold magenta", show_lines=True)
    table.add_column("Company",  style="cyan", no_wrap=True)
    table.add_column("Name",     style="white")
    table.add_column("Title",    style="dim white")
    table.add_column("Email",    style="green")

    for p in prospects:
        table.add_row(p["company"], p["name"], p["title"], p["email"])

    console.print(table)

    if args.dry_run:
        console.print(f"\n[bold yellow]Dry-run complete.[/] Would have sent {len(prospects)} emails. No emails sent.")
        sys.exit(0)

    confirm = Confirm.ask(f"\nReady to send [bold]{len(prospects)}[/] emails via Brevo?")
    if not confirm:
        console.print("[yellow]Pipeline aborted by user. No emails were sent.[/]")
        sys.exit(0)

    # ─────────────────────────────────────────────
    # STAGE 4: Brevo — Send Outreach Emails
    # ─────────────────────────────────────────────
    console.print("\n[bold green]Stage 4:[/] Sending outreach emails via Brevo…")
    success_count = 0
    failed = []

    for p in prospects:
        subject = f"Quick question for {p['name']} at {p['company']}"
        content = f"""
        <p>Hi {p['name']},</p>
        <p>I came across <strong>{p['company']}</strong> and was impressed by what you're building.
        As {p['title']}, I thought you might be interested in how we help companies like yours
        automate their outreach and land more qualified meetings — without the manual effort.</p>
        <p>Would you be open to a quick 15-minute call this week?</p>
        <p>Best,<br><strong>{sender_name}</strong></p>
        """
        success = brevo.send_email(p["email"], p["name"], subject, content)
        if success:
            success_count += 1
            console.print(f"  [green]✔ Sent[/] → {p['name']} <{p['email']}>")
        else:
            failed.append(p["email"])
            console.print(f"  [red]✗ Failed[/] → {p['email']}")

    # ─────────────────────────────────────────────
    # Final Summary
    # ─────────────────────────────────────────────
    console.print(f"\n[bold blue]✅ Pipeline Complete![/]")
    console.print(f"  Emails sent:  [green]{success_count}[/] / {len(prospects)}")
    if failed:
        console.print(f"  Failed sends: [red]{', '.join(failed)}[/]")
    console.print(f"  Results CSV:  [dim]{csv_file}[/]")


if __name__ == "__main__":
    main()
