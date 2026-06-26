# Sentinel OS Controller

Welcome to the official code repository for **Sentinel OS Controller**, the self-hosted operations center featured in the book **[Build a DevOps Monitoring Dashboard with Python and Streamlit](https://sharanamshah.com/mymusings/the-weekend-developer-series-on-kindle/build-a-devops-monitoring-dashboard-with-python-and-streamlit/)**!

[![Buy on Kindle](https://img.shields.io/badge/Buy%20the%20Book-Kindle-FF9900?style=for-the-badge&logo=amazon&logoColor=white)](https://amzn.in/d/0dSq5Vj4)
[![Get it on Google Play](https://img.shields.io/badge/Get%20it%20on-Google%20Play-00B86B?style=for-the-badge&logo=googleplay&logoColor=white)](https://play.google.com/store/books/details?id=q4LuEQAAQBAJ)
[![Leave a Review](https://img.shields.io/badge/Leave%20a%20Review-Amazon-FF9900?style=for-the-badge&logo=amazon&logoColor=white)](https://www.amazon.in/review/create-review/?ie=UTF8&channel=glance-detail&asin=B0H6PMBFZV)
[![Weekend Developer Series](https://img.shields.io/badge/Weekend%20Developer%20Series-See%20All%20Titles%20on%20Kindle-1B3358?style=for-the-badge)](https://www.amazon.in/dp/B0H56RF778?binding=kindle_edition&qid=1781778249&sr=1-1&ref=dbs_dp_rwt_sb_pc_tkin)

---

## Why There's No Live Demo Link Here

Our first two titles in this series shipped with a public Streamlit Community Cloud demo you could click and try instantly. This one doesn't — on purpose.

Sentinel OS Controller's entire job is to watch **your** hardware, **your** domains, and **your** file system. A hosted version running on someone else's cloud server would only ever tell you about that server, which defeats the point. The proof here isn't a link — it's your own CPU graph rendering in real time on your own dashboard, the moment you finish Chapter 4.

## About the Book

Are you the person who finds out your server is down from an angry client email instead of a dashboard? This book fixes that.

*Build a DevOps Monitoring Dashboard with Python and Streamlit* walks you from a blank file to a permanent, self-starting operations center: a system health monitor, a network uptime and SSL certificate tracker, a file automation daemon, and a smartphone alert system, built from two Python processes that quietly run forever, surviving every reboot.

**[Grab your copy on Amazon Kindle →](https://amzn.in/d/0dSq5Vj4)**  ·  **[Get it on Google Play Books →](https://play.google.com/store/books/details?id=q4LuEQAAQBAJ)**

## Part of "The Weekend Developer Series"

The tech industry doesn't slow down — but your calendar does. The Weekend Developer Series is a tightly scoped, ruthlessly practical build guide engineered around one promise: **start Saturday morning, ship something real by Monday.**

**What every book delivers:**

* **Zero-fluff architecture** — no padding, no 40-page framework history. You're writing working code in Chapter 1.
* **Digital-first by design** — published natively on Kindle, so the book lives on your second monitor while you copy, paste, and run code in your IDE.
* **Portfolio-ready output** — a real, deployed system that belongs on a resume, not another contrived tutorial.
* **A smart bridge to fundamentals** — built for speed, with pointers to the right foundational resources when you're ready to go deeper.

This is **Book Three** in the series. **Book One**, *Build a GenAI Desktop Assistant Using Streamlit*, and **Book Two**, *Build a Secure PDF Toolkit Using Python and Streamlit*, share the same Saturday-to-Monday promise with completely different builds.

**[Browse the full series on our site →](https://sharanamshah.com/mymusings/the-weekend-developer-series-on-kindle/)**
**[See every Weekend Developer Series title on Kindle →](https://www.amazon.in/dp/B0H56RF778?binding=kindle_edition&qid=1781778249&sr=1-1&ref=dbs_dp_rwt_sb_pc_tkin)**

---

## What You Will Build (This Repo)

By following the book and using this repository, you will construct **Sentinel OS Controller** — a dual-process operations center, not a toy script:

* A polished Streamlit command-center dashboard with a sidebar configuration panel.
* A headless Python daemon that runs invisibly in the background, even after you close your laptop.
* Real-time CPU, RAM, and disk telemetry with a rolling sixty-point trend buffer.
* Network uptime pings and SSL certificate expiration tracking, fourteen days before a certificate dies.
* An event-driven file router that sorts your downloads the instant they land — no polling, zero idle CPU cost.
* A security log parser that catches failed login attempts and pushes a redacted alert straight to your phone via Discord or Slack.
* Permanent OS-level deployment via Windows Task Scheduler, systemd, or launchd — a service your operating system restarts for you, every single boot.

## Repository Structure

```
sentinel-os-controller/
├── .gitignore
├── app.py
├── daemon.py
└── requirements.txt
```

This is intentionally lean. `app.py` (the dashboard) and `daemon.py` (the background engine) are the only two processes in the entire system, and they never import from each other — they synchronize purely through two local JSON files, `config.json` and `status.json`, which are **deliberately excluded from version control** by `.gitignore`. Those files hold your private folder paths and live system state, so they're generated fresh on your own machine and never committed.

Your local copy will also have a `.venv/` virtual environment and a `.env` secrets vault, both git-ignored for the same reason.

## Getting Started

```bash
# Clone the repository
git clone <your-repo-url>
cd sentinel-os-controller

# Create an isolated environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the dashboard and the daemon in two separate terminals
streamlit run app.py
python daemon.py
```

**The step that makes this book different:** running both processes in two terminal windows is just for development. The real goal — covered in full in Chapter 8 — is making `daemon.py` start itself automatically, every time your machine boots, with no terminal open at all:

* **Windows** → registered as a Task Scheduler job
* **Linux** → registered as a `systemd` service (`sentinel.service`)
* **macOS** → registered as a `launchd` agent (`com.sentinel.daemon.plist`)

## Tech Stack

Python 3.14.5+, Streamlit, psutil, watchdog, requests, pandas, python-dotenv

---

## Get the Book

The full book walks through every line of code in this repository with real-world analogies, exact terminal commands, complete unredacted code, and a rigorous test plan for each chapter.

**[Buy on Amazon Kindle →](https://amzn.in/d/0dSq5Vj4)**  ·  **[Get it on Google Play Books →](https://play.google.com/store/books/details?id=q4LuEQAAQBAJ)**  ·  **[See full details on our site →](https://sharanamshah.com/mymusings/the-weekend-developer-series-on-kindle/build-a-devops-monitoring-dashboard-with-python-and-streamlit/)**

Already read it? A review takes two minutes and is what puts this book in front of the next developer staring at a daemon that won't survive a reboot.

**[Leave a review on Amazon →](https://www.amazon.in/review/create-review/?ie=UTF8&channel=glance-detail&asin=B0H6PMBFZV)**

---

## About the Authors

**Sharanam Shah**
*Lead Architect & AI Specialist | 23+ Years of IT Expertise*

Sharanam Shah ([www.sharanamshah.com](https://www.sharanamshah.com)) brings over 23 years of expertise as a Lead Architect and AI Specialist. Having transitioned from traditional enterprise systems to highly complex multimodal architectures, he bridges the gap between deterministic software logic and probabilistic AI — making the most complex engineering concepts accessible to every developer.

**Vaishali Shah**
*Technical Writer & Educational Designer*

Vaishali Shah is a seasoned Technical Writer specializing in educational design for AI and data science. Her expertise lies in deconstructing complex architectural concepts into intuitive, real-world analogies. With two decades of authorship across Python, enterprise systems, and distributed architectures, she transforms dense specifications into narratives that empower every developer.

Questions, feedback, or a framework you'd like to see covered next? Write to **enquiries@sharanamshah.com** — every message is read.

---

<div align="center">

**If this repository helped you, consider starring it — and leaving a review on Amazon helps the next developer find the book.**

</div>
