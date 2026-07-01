#!/usr/bin/env python3
"""
UK Beauty Picks — Daily Article Generator
Generates one new beauty product roundup article per day and pushes to GitHub.

Schedule (add to main crontab):
    0 8 * * *  cd /home/conor/jarvis && /usr/bin/python3 generate_daily.py

This script delegates to the main Jarvis content_agent with the ukbeautypicks
site slug. The site must be registered in /home/conor/jarvis/config/sites.json.

Run manually:
    python3 /home/conor/jarvis/sites/ukbeautypicks/generate_daily.py
"""

import os
import sys

# Run from the Jarvis root so .env and agent imports resolve correctly
JARVIS_DIR = "/home/conor/jarvis"
os.chdir(JARVIS_DIR)
sys.path.insert(0, JARVIS_DIR)

from generate_daily import load_env, log

SITE_SLUG = "ukbeautypicks"


def main():
    log("=" * 55)
    log(f"UK Beauty Picks — daily article generation")
    log("=" * 55)

    load_env()

    from agents import content_agent, pinterest_agent

    log(f"Generating article for: {SITE_SLUG}")

    try:
        result = content_agent.run(SITE_SLUG)

        if result.get("success"):
            data = result.get("data", {})
            log(f"Published: {data.get('title', '(no title)')}")

            # Auto-pin to Pinterest
            cfg = content_agent.load_sites_config()
            site = next((s for s in cfg.get("sites", []) if s["name"] == data.get("site", "")), None)
            if site:
                pin = pinterest_agent.run("pin", article_data=data, site=site)
                if pin.get("success"):
                    log(f"Pinned: {pin.get('pin_id')}")
                else:
                    log(f"Pinterest skipped: {pin.get('message','')[:60]}", "WARN")
        else:
            log(f"Generation failed: {result.get('message','')[:120]}", "ERROR")

    except Exception as exc:
        log(f"Exception: {exc}", "ERROR")

    log("Done.")


if __name__ == "__main__":
    main()
