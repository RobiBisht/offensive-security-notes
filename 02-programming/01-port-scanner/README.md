# Port Scanner in Python

[Back to programming index](../README.md)

My first security tool: a TCP connect port scanner. I wrote and tested it on Kali Linux (WSL2), against `127.0.0.1` and against my own Windows host. For authorized testing only: I scan my own machines or systems I have written permission to test.

## Files

| File | What it is |
|---|---|
| `portscan.py` | Version 1: scans ports 1 to 9000 on `127.0.0.1`, one port at a time |
| `portscan_threaded.py` | Version 2: command-line options and a thread pool, so many ports are checked at once |

## How it works

- The scanner tries a full TCP connection to each port with `socket.connect_ex()`.
- `connect_ex()` returns `0` when the connection succeeds, so the port is open. Any other number means closed or filtered.
- A timeout stops one silent port from blocking the scan. Version 1 uses 0.5 seconds.
- Version 2 uses `ThreadPoolExecutor` to run many `scan_port()` calls at the same time, and `argparse` for the options.

| Option | Meaning | Default |
|---|---|---|
| `target` | host name or IPv4 address | `127.0.0.1` |
| `-p`, `--ports` | ports such as `22,80,8000-8100` | `1-1024` |
| `-t`, `--timeout` | seconds to wait for each port | `0.5` |
| `-w`, `--workers` | number of threads | `100` |

## Running both versions on localhost

I started the SSH server and a Python web server, then ran version 1 and version 2.

```bash
sudo service ssh start
python3 -m http.server 8000 --bind 127.0.0.1 > /dev/null 2>&1 &
python3 portscan.py
python3 portscan_threaded.py -p 1-9000
```

![Version 1 and version 2 scanning localhost](images/01-scanner-localhost.png)

- Both versions found ports 22 and 8000 open. These are the SSH server and the web server I had just started.
- Version 2 printed the time it took: 2.78 seconds for 9000 ports with 100 threads.
- On localhost, closed ports answer at once with a refusal, so there is little waiting for threads to save.

## Speed test against my Windows host

From WSL, the default gateway is my Windows host. I scanned ports 1 to 100 with one thread and then with 100 threads.

```bash
GW=$(ip route | awk '/default/ {print $3}'); echo $GW
python3 portscan_threaded.py $GW -p 1-100 -w 1
python3 portscan_threaded.py $GW -p 1-100 -w 100
```

![One thread against 100 threads on my Windows host](images/02-scanner-speed-comparison.png)

- The gateway address was `172.18.224.1`, a private address.
- No ports from 1 to 100 were open.
- With one thread, the scan took 50.18 seconds. With 100 threads, it took 0.56 seconds.
- 100 ports times the 0.5-second timeout is 50 seconds, so every port waited for its full timeout. The host did not answer, which suggests the firewall drops these connections silently.
- Threads help when many ports are silent, because the waiting happens in parallel.

## Input checks

I gave the scanner bad input to check the error messages.

```bash
python3 portscan_threaded.py -p 0-10
python3 portscan_threaded.py -p abc
python3 portscan_threaded.py no-such-host.invalid
```

- `-p 0-10` printed `ports must be between 1 and 65535`.
- `-p abc` printed `invalid literal for int() with base 10: 'abc'`.
- A host name that does not exist printed `cannot resolve target: no-such-host.invalid`.
- None of them printed a Python traceback.

## What I learned

- A connect scan only shows whether a TCP connection works, so it says nothing about the service behind the port.
- Threads make a big difference when the target drops packets, and almost none when closed ports refuse at once.
- The timeout is a trade-off. A low value is fast, but it can miss a slow host.

## Next steps

- Version 3: read a banner from each open port to identify the service.

## Cleaning up

```bash
jobs
kill %1
sudo service ssh stop
rm -rf __pycache__
```

`jobs` first, because `%1` is the web server only if no other background job is running in that terminal.