<div align="center">
  <h1>✈️ ProspectPilot</h1>
  <p><strong>Autopilot for Cold Outreach. Seed a domain, land in inboxes.</strong></p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python Version" />
    <img src="https://img.shields.io/badge/Status-Active-success.svg" alt="Status" />
    <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License" />
  </p>
</div>

---

**Drop a domain. Get a full cold-outreach campaign. ProspectPilot flies the entire pipeline — lookalike companies → decision makers → verified emails → sent campaigns. Fully automated. Zero manual effort.**

Most sales teams spend hours hunting for contacts. **ProspectPilot** does it in seconds — automatically finding lookalike companies, sourcing C-suite decision makers, resolving verified work emails, and firing personalized campaigns on autopilot.

---

## 🚀 The Pipeline Engine

ProspectPilot operates in four distinct, automated stages:

1. 🌍 **Ocean.io (Company Intelligence):** Sources highly relevant lookalike competitors based on a single seed domain.
2. 👤 **Prospeo (Decision Maker Discovery):** Extracts C-suite executives, Founders, and VPs from those target companies.
3. 📧 **Eazyreach (Email Resolution):** Enriches LinkedIn profiles into verified, deliverable work email addresses.
4. 📨 **Brevo (Campaign Delivery):** Sends highly personalized, transactional HTML emails right to their inbox.

---

## 🛠️ Technologies Used

- **[Python 3](https://www.python.org/):** The core engine running the automation pipeline.
- **[Rich](https://rich.readthedocs.io/):** For beautiful, interactive, and colorful terminal outputs (spinners, tables, and progress bars).
- **[Requests](https://requests.readthedocs.io/):** For robust HTTP API interactions, complete with exponential backoff and retry logic.
- **[Dotenv](https://saurabh-kumar.com/python-dotenv/):** Secure environment variable management for sensitive API keys.
- **HTML/CSS/JS:** Used to craft the interactive `demo.html` visualizer.

---

## 📂 Project Architecture

```text
prospect-pilot/
├── 🚀 main.py              # CLI entrypoint & pipeline orchestration
├── ⚙️ pipeline.py          # API client classes (Ocean.io, Prospeo, Eazyreach, Brevo)
├── 🎥 demo.py              # Terminal demo with realistic mock data (no API keys needed)
├── 🌐 demo.html            # Interactive browser-based visual demo
├── 📦 requirements.txt     # Python dependencies
├── 🔑 .env.example         # Template for your API credentials
└── 📄 README.md            # You are here!
```

---

## ⚡ Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/Sandilyamishraabhishek/Prospect-Pilot.git
cd Prospect-Pilot

# Create and activate a virtual environment
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Credentials

```bash
cp .env.example .env
```
Open `.env` and add your API keys:
```env
OCEAN_IO_API_KEY=your_key
PROSPEO_API_KEY=your_key
EAZYREACH_API_KEY=your_key
BREVO_API_KEY=your_key

SENDER_NAME="Your Name"
SENDER_EMAIL="you@yourdomain.com"
```

---

## 🎯 Usage

Launch ProspectPilot by providing a seed domain:

```bash
# Standard run
python main.py stripe.com

# Target 10 lookalike companies, but dry-run (don't send real emails)
python main.py stripe.com --lookalikes 10 --dry-run
```

**Options:**
| Flag | Description | Default |
|------|-------------|---------|
| `domain` | Seed company domain (required) | — |
| `--lookalikes N` | Number of lookalike companies to source | `5` |
| `--dry-run` | Run full pipeline but skip sending emails | off |

---

## 🛡️ Safety Checkpoint

ProspectPilot plays it safe. Before any emails leave your outbox, the pipeline will:
1. Display a formatted terminal table of all discovered prospects.
2. Automatically save a `prospects_<domain>_<timestamp>.csv` backup to your directory.
3. Prompt for explicit **Y/N** confirmation before launching the Brevo campaign.

---

## 🎮 Try the Demo!

Don't have API keys yet? No problem! ProspectPilot includes two zero-setup demo modes:

1. **Terminal Demo:** Run `python demo.py stripe.com` to watch the pipeline execute with realistic mock data.
2. **Visual Web Demo:** Open `demo.html` in your web browser for an interactive, animated visualization of the outreach process!

---
<div align="center">
  <i>Built with ❤️ for automated growth.</i>
</div>
