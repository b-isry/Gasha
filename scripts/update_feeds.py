"""Download a public phishing feed into the local list used by the link check.

Usage: python scripts/update_feeds.py [--url FEED_URL] [--out PATH]

The default feed is the OpenPhish community feed (one URL per line, free for
non-commercial use: check its terms). Only host names are kept. The file is written
atomically, so a failed download keeps the old list. The server re-reads the file when
it changes; no restart is needed.
"""

import argparse
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import settings  # noqa: E402

DEFAULT_FEED = "https://openphish.com/feed.txt"
MAX_BYTES = 20 * 1024 * 1024
MAX_HOSTS = 500_000


def hosts_from_feed(text: str) -> list[str]:
    hosts: set[str] = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            host = urlsplit(line if "://" in line else "http://" + line).hostname
        except ValueError:
            continue
        if host and "." in host and len(host) <= 253:
            hosts.add(host.rstrip("."))
        if len(hosts) >= MAX_HOSTS:
            break
    return sorted(hosts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default=DEFAULT_FEED)
    parser.add_argument("--out", default=settings.phishing_list_path)
    args = parser.parse_args()

    try:
        with httpx.stream("GET", args.url, timeout=30, follow_redirects=True) as resp:
            resp.raise_for_status()
            chunks, size = [], 0
            for chunk in resp.iter_bytes():
                size += len(chunk)
                if size > MAX_BYTES:
                    print("Feed too large; keeping the old list.")
                    return 1
                chunks.append(chunk)
    except httpx.HTTPError as exc:
        print(f"Download failed ({type(exc).__name__}); keeping the old list.")
        return 1

    hosts = hosts_from_feed(b"".join(chunks).decode("utf-8", errors="ignore"))
    if not hosts:
        print("Feed had no hosts; keeping the old list.")
        return 1
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")
    tmp.write_text(f"# source: {args.url}\n" + "\n".join(hosts) + "\n", encoding="utf-8")
    os.replace(tmp, out)
    print(f"Saved {len(hosts)} hosts to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
