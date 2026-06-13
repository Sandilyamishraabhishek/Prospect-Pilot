# 🚀 Automated Cold-Outreach Pipeline

A Python CLI tool that automates the full cold-outreach workflow — from finding lookalike companies to sourcing verified decision-maker emails and sending personalized campaigns.

## Pipeline Overview

```
Seed Domain
    │
    ▼
[Stage 1] Ocean.io        → Lookalike companies (by domain)
    │
    ▼
[Stage 2] Prospeo         → Decision makers (CEO/VP/Founder) with LinkedIn URLs
    │
    ▼
[Stage 3] Eazyreach       → Resolve LinkedIn → verified work email
    │
    ▼
[Stage 4] Brevo           → Send personalized HTML email campaigns
```

---

## Prerequisites

- Python 3.9+
- API keys for: **Ocean.io**, **Prospeo**, **Eazyreach**, **Brevo**

---

## Setup

### 1. Clone / download the project

```bash
cd sde
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

```bash
cp .env.example .env
```

Then open `.env` and fill in your credentials:

```env
OCEAN_IO_API_KEY=your_ocean_io_api_key_here
PROSPEO_API_KEY=your_prospeo_api_key_here
EAZYREACH_API_KEY=your_eazyreach_api_key_here
BREVO_API_KEY=your_brevo_api_key_here

SENDER_NAME="Jane Smith"
SENDER_EMAIL="jane@yourcompany.com"
```

---

## Usage

### Basic run

```bash
python main.py example.com
```

### Options

| Flag | Description | Default |
|------|-------------|---------|
| `domain` | Seed company domain (required) | — |
| `--lookalikes N` | Number of lookalike companies to source | `5` |
| `--dry-run` | Run full pipeline but skip sending emails | off |

### Examples

```bash
# Standard run for stripe.com
python main.py stripe.com

# Source 10 lookalikes, dry-run only (no emails sent)
python main.py stripe.com --lookalikes 10 --dry-run
```

---

## Safety Checkpoint

Before any emails are sent, the pipeline will:

1. Display a formatted table of all prospects found
2. Save a `prospects_<domain>_<timestamp>.csv` file to the current directory
3. Ask for explicit confirmation before sending

You can always answer **No** to abort without sending any emails.

---

## Output

- **Console**: Rich-formatted progress, per-domain breakdown, and final summary
- **CSV file**: `prospects_<domain>_<timestamp>.csv` with columns: `company, name, title, linkedin, email`

---

## Project Structure

```
sde/
├── main.py          # CLI entrypoint & pipeline orchestration
├── pipeline.py      # API client classes (Ocean.io, Prospeo, Eazyreach, Brevo)
├── requirements.txt # Python dependencies
├── .env             # Your API credentials (DO NOT commit to git)
└── .env.example     # Template for credentials
```

---

## API References

| Service | Docs |
|---------|------|
| Ocean.io | https://docs.ocean.io |
| Prospeo | https://prospeo.io/api |
| Eazyreach | https://eazyreach.app/api-docs |
| Brevo | https://developers.brevo.com/reference/sendtransacemail |
