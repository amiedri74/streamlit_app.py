from __future__ import annotations

import argparse
import logging


from permit_monitor.config import load_config
from permit_monitor.monitor import run_once

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Monitor permit portals for CSLB license activity.")
    parser.add_argument("--config", default="config.yaml", help="Path to config.yaml")
    parser.add_argument("--once", action="store_true", help="Run one check and exit")
    args = parser.parse_args()

    if args.once:
        new_permits = run_once(args.config)
        print(f"New permits found: {len(new_permits)}")
        return

    config = load_config(args.config)
    hour, minute = str(config.get("run_time", "06:00")).split(":", maxsplit=1)
    from apscheduler.schedulers.blocking import BlockingScheduler

    scheduler = BlockingScheduler()
    scheduler.add_job(run_once, "cron", hour=int(hour), minute=int(minute), args=[args.config])
    logging.info("Permit monitor scheduled daily at %s", config.get("run_time", "06:00"))
    scheduler.start()


if __name__ == "__main__":
    main()
