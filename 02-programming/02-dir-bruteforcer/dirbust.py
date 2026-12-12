#!/usr/bin/env python3
"""Directory and file brute-forcer for web servers, version 1.

Tries every word from a wordlist as a path on the target web server and
reports the paths that exist (HTTP status codes such as 200, 301 or 403).

For authorized testing only: use it on your own lab or on systems you
have written permission to test.
"""

import argparse
import socket
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

USER_AGENT = "dirbust-learning/1.0"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Do not follow redirects, so that 301 and 302 answers are visible."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def load_words(path, extensions):
    """Read the wordlist and add one entry per extension for each word."""
    words = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            word = line.strip().lstrip("/")
            if not word or word.startswith("#"):
                continue
            words.append(word)
            for ext in extensions:
                words.append(f"{word}.{ext}")
    return list(dict.fromkeys(words))


def check(base_url, path, timeout):
    """Send a HEAD request. Return (status, size, location) or None on error."""
    request = urllib.request.Request(
        base_url + "/" + path, method="HEAD",
        headers={"User-Agent": USER_AGENT},
    )
    try:
        with OPENER.open(request, timeout=timeout) as response:
            return (response.status,
                    response.headers.get("Content-Length", ""), "")
    except urllib.error.HTTPError as err:
        return (err.code,
                err.headers.get("Content-Length", ""),
                err.headers.get("Location", ""))
    except (urllib.error.URLError, socket.timeout, ConnectionError, OSError):
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Directory and file brute-forcer. "
        "Authorized testing only."
    )
    parser.add_argument("url", help="base URL, for example http://127.0.0.1:8000")
    parser.add_argument("wordlist", help="text file with one word per line")
    parser.add_argument(
        "-x", "--extensions", default="",
        help="extra extensions to try for every word, for example html,txt",
    )
    parser.add_argument(
        "-s", "--status", default="200,204,301,302,307,401,403",
        help="status codes to show (default: 200,204,301,302,307,401,403)",
    )
    parser.add_argument(
        "-t", "--threads", type=int, default=10,
        help="number of threads (default: 10)",
    )
    parser.add_argument(
        "--timeout", type=float, default=3.0,
        help="seconds to wait for each request (default: 3)",
    )
    args = parser.parse_args()

    if not args.url.startswith(("http://", "https://")):
        parser.error("the URL must start with http:// or https://")
    base_url = args.url.rstrip("/")

    try:
        shown = {int(code) for code in args.status.split(",") if code.strip()}
    except ValueError:
        parser.error("status codes must be numbers, for example 200,301")

    extensions = [e.strip().lstrip(".") for e in args.extensions.split(",")
                  if e.strip()]
    try:
        words = load_words(args.wordlist, extensions)
    except OSError as err:
        parser.error(f"cannot read the wordlist: {err}")
    if not words:
        parser.error("the wordlist has no usable words")

    if check(base_url, "", args.timeout) is None:
        sys.exit(f"Cannot reach {base_url}. Is the web server running?")

    print(f"Target: {base_url}")
    print(f"Words: {len(words)}, threads: {args.threads}, "
          f"showing status codes: {sorted(shown)}")
    start = time.time()

    with ThreadPoolExecutor(max_workers=args.threads) as pool:
        results = list(pool.map(
            lambda w: check(base_url, w, args.timeout), words))

    found = 0
    for word, result in sorted(zip(words, results)):
        if result is None or result[0] not in shown:
            continue
        status, size, location = result
        line = f"[{status}] /{word}"
        if location:
            line += f" -> {location}"
        elif size:
            line += f" (size {size})"
        print(line)
        found += 1

    errors = sum(1 for r in results if r is None)
    print(f"Done in {time.time() - start:.2f} seconds. "
          f"Found {found} paths, {errors} requests failed.")


if __name__ == "__main__":
    main()