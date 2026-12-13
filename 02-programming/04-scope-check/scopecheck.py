#!/usr/bin/env python3
"""Scope checker, version 1.

Answers one question before a scan: is this target in my written scope?
Run it first, and run the scan only if it says IN SCOPE.

The scope file has one entry per line:

    # lines that start with # are comments
    in: 127.0.0.0/24
    in: lab.local
    out: 127.0.0.2

Rules: an "out:" entry always wins. A target that matches no entry is
out of scope. Entries are IP addresses, networks (CIDR) or host names.

Exit codes: 0 = in scope, 1 = out of scope, 2 = error.
"""

import argparse
import ipaddress
import socket
import sys
from urllib.parse import urlparse


def parse_scope(path):
    """Read the scope file. Return two lists: in-scope and out-of-scope."""
    ins, outs = [], []
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            kind, sep, value = line.partition(":")
            kind, value = kind.strip().lower(), value.strip().lower()
            if not sep or kind not in ("in", "out") or not value:
                raise ValueError(f"line {number}: expected 'in: VALUE' "
                                 f"or 'out: VALUE'")
            try:
                entry = ipaddress.ip_network(value, strict=False)
            except ValueError:
                entry = value
            (ins if kind == "in" else outs).append((value, entry))
    return ins, outs


def target_host(text):
    """Get the host name or IP address out of a URL, host:port or host."""
    text = text.strip()
    try:
        return str(ipaddress.ip_address(text))
    except ValueError:
        pass
    parsed = urlparse(text if "://" in text else "//" + text)
    if not parsed.hostname:
        raise ValueError(f"cannot find a host in: {text}")
    return parsed.hostname.lower()


def addresses_of(host):
    """Return the IP addresses that a host name or address stands for."""
    try:
        return [ipaddress.ip_address(host)]
    except ValueError:
        pass
    found = []
    try:
        for info in socket.getaddrinfo(host, None):
            found.append(ipaddress.ip_address(info[4][0]))
    except (socket.gaierror, ValueError):
        pass
    return found


def matches(entry, host, addresses):
    """Check one scope entry against the target."""
    if isinstance(entry, str):
        return host == entry
    return any(address in entry for address in addresses)


def check(target, ins, outs):
    """Return (in_scope, reason)."""
    host = target_host(target)
    addresses = addresses_of(host)
    for value, entry in outs:
        if matches(entry, host, addresses):
            return False, f"matches 'out: {value}'"
    for value, entry in ins:
        if matches(entry, host, addresses):
            return True, f"matches 'in: {value}'"
    return False, "matches no entry in the scope file"


def main():
    parser = argparse.ArgumentParser(
        description="Check whether a target is in the written scope. "
        "Exit code 0 means in scope."
    )
    parser.add_argument("target", help="IP address, host name, host:port or URL")
    parser.add_argument(
        "-s", "--scope", default="scope.txt",
        help="scope file (default: scope.txt)",
    )
    args = parser.parse_args()

    try:
        ins, outs = parse_scope(args.scope)
    except OSError as err:
        print(f"cannot read the scope file: {err}", file=sys.stderr)
        sys.exit(2)
    except ValueError as err:
        print(f"bad scope file, {err}", file=sys.stderr)
        sys.exit(2)
    if not ins:
        print("the scope file has no 'in:' entries", file=sys.stderr)
        sys.exit(2)

    try:
        in_scope, reason = check(args.target, ins, outs)
    except ValueError as err:
        print(err, file=sys.stderr)
        sys.exit(2)

    label = "IN SCOPE" if in_scope else "OUT OF SCOPE"
    print(f"{label}: {args.target} ({reason})")
    sys.exit(0 if in_scope else 1)


if __name__ == "__main__":
    main()