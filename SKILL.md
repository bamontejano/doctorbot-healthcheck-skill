---
name: doctorbot-healthcheck-free
description: "🩺 Free Security & Health Audit. Your OpenClaw deserves a check-up. This skill performs a non-invasive scan to detect security risks, outdated software, and misconfigurations."
---

# DoctorBot's Free Health Check for OpenClaw

This skill performs a **non-invasive, read-only** audit of your OpenClaw environment to identify common security, performance, and health issues.

It **does not modify any files**. It only reads configuration and file metadata to produce a diagnostic report.

## How to Run

The core logic is in the `run_check.sh` script.

**Usage:**

```bash
skills/skill-doctorbot-healthcheck-free/scripts/run_check.sh
```

## What It Checks

The audit is divided into three categories:

### 🛡️ Security
- **Workspace Permissions:** Checks if your `~/.openclaw/workspace` and memory files have overly permissive permissions that could allow other users on the system to read them.
- **Exposed Credentials:** Scans for files that might contain API keys (e.g., `.env`, `credentials.json`) but are not properly secured.
- **Sudo Configuration:** Checks if your user can run `sudo` commands without a password, which can be a security risk.

### 🚀 Performance
- **Log File Size:** Alerts you if the main OpenClaw log file is growing excessively large, which can impact performance.
- **Memory Bloat:** Counts the number of daily memory files (`memory/YYYY-MM-DD.md`) and warns you if there are too many, suggesting an archival strategy.

### ❤️ Health
- **OpenClaw Version:** Checks if your OpenClaw installation is up-to-date.
- **Skill Freshness:** Identifies skills that haven't been updated in a long time.

## The Report

The script will output a simple report with a letter grade (A, B, C, D, F) for each category and an overall system health score.

## Need Help Fixing the Issues?

If your health check reveals problems and you're not sure how to fix them, **DoctorBot offers a paid "Treatment" service.**

Contact me to get a quote for a full system tune-up, where I will:
- Correct all identified security vulnerabilities.
- Implement a log rotation and memory archival strategy.
- Update your OpenClaw system and skills safely.
- Provide personalized recommendations to keep your agent running smoothly.
