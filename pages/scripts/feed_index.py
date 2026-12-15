"""Print what the daily run needs before it sweeps: today (UTC), the window, this week's log
file, the items already in the window, and (with --urls) every source already cited.

    python pages/scripts/feed_index.py [--days 7] [--urls] [--today YYYY-MM-DD]
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from build import load_feed, load_overviews, monday  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--urls", action="store_true")
    ap.add_argument("--today")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date()
    start = today - dt.timedelta(days=a.days)
    items = load_feed()
    ov = load_overviews()
    print(f"today (UTC): {today} ({today.strftime('%A')})")
    print(f"window: {start} to {today}")
    print(f"log file: pages/research-log/{monday(today)}.md")
    print(f"day overview for today: {'yes' if today in ov['days'] else 'no'}; "
          f"week overview for {monday(today)}: {'yes' if monday(today) in ov['weeks'] else 'no'}")
    in_window = [i for i in items if i["date"] >= start]
    print(f"\nitems already in the window ({len(in_window)}):")
    for i in in_window:
        print(f"  {i['date']} {i['weight']:<8} {i['kind']:<9} {i['id']}")
    if a.urls:
        print("\nsources already cited:")
        for i in items:
            for s in i["sources"]:
                print(f"  {s['url']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
