#!/usr/bin/env python3
"""Hash identifier, version 1.

Looks at the length and format of a hash and lists the algorithms that
could have produced it. Length and format are only hints, so the result
is a list of candidates, not proof.

The tool never prints a full hash: it shows only the first characters, so
that real hashes do not end up in screenshots, logs or notes.

Use it only on hashes from your own labs or from systems you have written
permission to test.
"""

import argparse
import re
import sys

SHOWN_CHARS = 8

# Formats that start with a recognizable prefix. Checked first.
PREFIXED = [
    ("bcrypt", r"\$2[abxy]?\$\d{2}\$[./A-Za-z0-9]{53}"),
    ("SHA-512 crypt (Linux shadow, $6$)",
     r"\$6\$(?:rounds=\d+\$)?[^$]{0,16}\$[./A-Za-z0-9]{86}"),
    ("SHA-256 crypt (Linux shadow, $5$)",
     r"\$5\$(?:rounds=\d+\$)?[^$]{0,16}\$[./A-Za-z0-9]{43}"),
    ("MD5 crypt (Linux shadow, $1$)",
     r"\$1\$[^$]{0,8}\$[./A-Za-z0-9]{22}"),
    ("Apache MD5 ($apr1$)", r"\$apr1\$[^$]{0,8}\$[./A-Za-z0-9]{22}"),
    ("yescrypt (modern Linux shadow, $y$)", r"\$y\$[./A-Za-z0-9$]+"),
    ("Argon2", r"\$argon2(?:id|i|d)\$.+"),
    ("MySQL 4.1 and later", r"\*[0-9A-Fa-f]{40}"),
]

# Plain hexadecimal hashes, identified by their length. Most common first.
HEX_BY_LENGTH = {
    32: ["MD5", "NTLM", "MD4"],
    40: ["SHA-1", "RIPEMD-160"],
    56: ["SHA-224", "SHA3-224"],
    64: ["SHA-256", "SHA3-256", "BLAKE2s-256"],
    96: ["SHA-384", "SHA3-384"],
    128: ["SHA-512", "SHA3-512", "Whirlpool", "BLAKE2b-512"],
}


def identify(value):
    """Return a list of candidate algorithm names for one hash."""
    for name, pattern in PREFIXED:
        if re.fullmatch(pattern, value):
            return [name]
    if re.fullmatch(r"[0-9a-fA-F]+", value):
        return HEX_BY_LENGTH.get(len(value), [])
    return []


def read_values(args):
    """Collect hashes from the command line, a file, or standard input.

    For each line only the first word is used, so the output of
    sha256sum or md5sum can be piped in directly.
    """
    values = list(args.hashes)
    lines = []
    if args.file:
        try:
            with open(args.file, encoding="utf-8", errors="replace") as handle:
                lines = handle.read().splitlines()
        except OSError as err:
            sys.exit(f"cannot read the file: {err}")
    elif not values:
        lines = sys.stdin.read().splitlines()
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#"):
            values.append(line.split()[0])
    return values


def main():
    parser = argparse.ArgumentParser(
        description="List the algorithms that could have produced a hash. "
        "Never prints a full hash. Use only on your own lab hashes."
    )
    parser.add_argument(
        "hashes", nargs="*",
        help="hashes to identify (if none are given, read from standard input)",
    )
    parser.add_argument(
        "-f", "--file",
        help="text file with one hash per line",
    )
    args = parser.parse_args()

    values = read_values(args)
    if not values:
        sys.exit("no hashes given")

    for number, value in enumerate(values, start=1):
        start = value[:SHOWN_CHARS]
        print(f"[{number}] {len(value)} characters, starts with {start}...")
        candidates = identify(value)
        if candidates:
            print(f"    Possible: {', '.join(candidates)}")
            if len(candidates) > 1:
                print("    (length alone cannot tell these apart)")
        else:
            print("    No match: unknown length or format")


if __name__ == "__main__":
    main()