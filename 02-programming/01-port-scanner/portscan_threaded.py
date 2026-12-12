#!/usr/bin/env python3
"""Threaded TCP connect port scanner, version 2.

Adds command-line options (argparse) and a thread pool so that many
ports are checked at the same time.

For authorized testing only: scan your own machine or systems you have
written permission to test.
"""

import argparse
import socket
import time
from concurrent.futures import ThreadPoolExecutor


def parse_ports(text):
    """Turn '22,80,8000-8100' into a sorted list of port numbers."""
    ports = set()
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = part.split("-", 1)
            start, end = int(start), int(end)
            if start > end:
                raise ValueError(f"bad range: {part}")
            ports.update(range(start, end + 1))
        else:
            ports.add(int(part))
    if not ports:
        raise ValueError("no ports given")
    if min(ports) < 1 or max(ports) > 65535:
        raise ValueError("ports must be between 1 and 65535")
    return sorted(ports)


def scan_port(host, port, timeout):
    """Return True if a TCP connection to host:port succeeds."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        return s.connect_ex((host, port)) == 0


def main():
    parser = argparse.ArgumentParser(
        description="Threaded TCP connect port scanner. "
        "Authorized testing only."
    )
    parser.add_argument(
        "target", nargs="?", default="127.0.0.1",
        help="host name or IPv4 address (default: 127.0.0.1)",
    )
    parser.add_argument(
        "-p", "--ports", default="1-1024",
        help="ports to scan, for example 22,80,8000-8100 (default: 1-1024)",
    )
    parser.add_argument(
        "-t", "--timeout", type=float, default=0.5,
        help="seconds to wait for each port (default: 0.5)",
    )
    parser.add_argument(
        "-w", "--workers", type=int, default=100,
        help="number of threads (default: 100)",
    )
    args = parser.parse_args()

    try:
        ports = parse_ports(args.ports)
    except ValueError as err:
        parser.error(str(err))

    try:
        host = socket.gethostbyname(args.target)
    except socket.gaierror:
        parser.error(f"cannot resolve target: {args.target}")

    print(f"Scanning {args.target} ({host}), {len(ports)} ports, "
          f"{args.workers} threads")
    start = time.time()

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = pool.map(lambda p: scan_port(host, p, args.timeout), ports)
        open_ports = [p for p, is_open in zip(ports, results) if is_open]

    for port in open_ports:
        print(f"Port {port} is open")
    print(f"Done in {time.time() - start:.2f} seconds. "
          f"Open ports: {open_ports}")


if __name__ == "__main__":
    main()