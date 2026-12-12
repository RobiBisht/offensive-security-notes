#!/usr/bin/env python3
"""TCP connect port scanner with banner grabbing, version 3.

Builds on portscan_threaded.py (it reuses parse_ports from that file, so
keep both files in the same folder). With -b, the scanner also tries to
read a banner from every open port to identify the service.

For authorized testing only: scan your own machine or systems you have
written permission to test.
"""

import argparse
import socket
import time
from concurrent.futures import ThreadPoolExecutor

from portscan_threaded import parse_ports


def clean(text, limit=80):
    """Keep printable ASCII only and cut the text to a safe length."""
    text = "".join(c if 32 <= ord(c) < 127 else "." for c in text)
    return text[:limit]


def grab_banner(sock, host):
    """Try to read a banner from an open connection.

    Many services (SSH, FTP, SMTP) speak first, so listen briefly.
    If nothing arrives, send a small HTTP request and read the answer.
    """
    data = b""
    try:
        data = sock.recv(1024)
    except OSError:
        pass
    if not data:
        try:
            request = f"HEAD / HTTP/1.0\r\nHost: {host}\r\n\r\n"
            sock.sendall(request.encode("ascii"))
            data = sock.recv(1024)
        except OSError:
            data = b""
    if not data:
        return ""

    lines = data.decode("ascii", errors="replace").splitlines()
    first = lines[0] if lines else ""
    server = next((l for l in lines if l.lower().startswith("server:")), "")
    banner = f"{first} ({server})" if server else first
    return clean(banner)


def check_port(host, port, timeout, want_banner):
    """Return None if the port is closed, or the banner text ('' if none)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        if s.connect_ex((host, port)) != 0:
            return None
        if want_banner:
            return grab_banner(s, host)
        return ""


def main():
    parser = argparse.ArgumentParser(
        description="Threaded TCP connect port scanner with optional "
        "banner grabbing. Authorized testing only."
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
    parser.add_argument(
        "-b", "--banner", action="store_true",
        help="try to read a banner from each open port",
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
          f"{args.workers} threads, banners: {'on' if args.banner else 'off'}")
    start = time.time()

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(
            lambda p: check_port(host, p, args.timeout, args.banner), ports))

    found = [(p, b) for p, b in zip(ports, results) if b is not None]
    for port, banner in found:
        line = f"Port {port} is open"
        if banner:
            line += f" - {banner}"
        print(line)
    print(f"Done in {time.time() - start:.2f} seconds. "
          f"Open ports: {[p for p, _ in found]}")


if __name__ == "__main__":
    main()