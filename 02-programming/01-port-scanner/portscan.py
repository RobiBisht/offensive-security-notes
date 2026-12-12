#!/usr/bin/env python3
"""Simple TCP connect port scanner, version 1.

For authorized testing only: scan your own machine or systems you have
written permission to test.
"""

import socket

TARGET = "127.0.0.1"
START_PORT = 1
END_PORT = 9000
TIMEOUT = 0.5


def scan_port(host, port):
    """Return True if a TCP connection to host:port succeeds."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(TIMEOUT)
        return s.connect_ex((host, port)) == 0


def main():
    print(f"Scanning {TARGET}, ports {START_PORT}-{END_PORT}")
    open_ports = []
    for port in range(START_PORT, END_PORT + 1):
        if scan_port(TARGET, port):
            print(f"Port {port} is open")
            open_ports.append(port)
    print(f"Done. Open ports: {open_ports}")


if __name__ == "__main__":
    main()