# Scope Checker in Python

[Back to programming index](../README.md)

My fourth security tool: a script that answers one question before a scan: is this target in my written scope? It reads a scope file, compares the target with it and exits with a code that tells the next command whether to continue. I wrote and tested it on Kali Linux (WSL2). It never contacts the target, it only compares addresses with the scope file. The idea comes from my [legal and ethics note](../../03-security-basics/06-legal-and-ethics.md): a tester should be able to show what was in scope, and a tool should refuse to go beyond it.

## Files

| File | What it is |
|---|---|
| `scopecheck.py` | The checker. It uses only the Python standard library |

## How it works

- The scope file has one entry per line: `in: VALUE` or `out: VALUE`. Lines that start with `#` are comments.
- A value can be an IP address, a network such as `127.0.0.0/24`, or a host name.
- An `out:` entry always wins over an `in:` entry.
- A target that matches no entry is out of scope.
- The target can be an IP address, a host name, `host:port` or a full URL. The script extracts the host.
- If the target is a host name, the script also looks up its IP addresses, so a name can match a network entry.
- The exit code is `0` for in scope, `1` for out of scope and `2` for an error. Because of this, `&&` can start a scan only when the target is in scope.

| Option | Meaning | Default |
|---|---|---|
| `target` | IP address, host name, `host:port` or URL | required |
| `-s`, `--scope` | the scope file | `scope.txt` |

## Checking targets

I wrote a small scope file for my lab: the whole `127.0.0.0/24` range, except `127.0.0.2`. Then I checked five targets.

```bash
cat > ~/scope.txt <<'EOF'
# my lab scope
in: 127.0.0.0/24
out: 127.0.0.2
EOF
python3 scopecheck.py 127.0.0.1 -s ~/scope.txt
python3 scopecheck.py 127.0.0.2 -s ~/scope.txt
python3 scopecheck.py 8.8.8.8 -s ~/scope.txt
python3 scopecheck.py http://127.0.0.1:8000/admin/ -s ~/scope.txt
python3 scopecheck.py localhost -s ~/scope.txt
```

![Five targets checked against the scope file](images/01-scopecheck-checks.png)

- `127.0.0.1` was in scope, because it matches the range `127.0.0.0/24`.
- `127.0.0.2` was out of scope, because the `out:` entry beats the wider range.
- `8.8.8.8` was out of scope, because it is not in the file at all.
- The URL was in scope. The script took the host `127.0.0.1` out of it.
- `localhost` was in scope, because it points to `127.0.0.1`.

## Stopping a scan that is out of scope

I put the checker in front of my port scanner with `&&`, once for a target in scope and once for a target out of scope.

```bash
P=/mnt/d/labs/offensive-security-notes/02-programming
python3 scopecheck.py 127.0.0.1 -s ~/scope.txt && python3 $P/01-port-scanner/portscan_threaded.py 127.0.0.1 -p 22,8000
python3 scopecheck.py 8.8.8.8 -s ~/scope.txt && python3 $P/01-port-scanner/portscan_threaded.py 8.8.8.8 -p 22,8000
echo "exit code: $?"
```

![The scanner runs for an in-scope target and is blocked for an out-of-scope one](images/02-scopecheck-chain.png)

- For `127.0.0.1` the checker printed `IN SCOPE` and the scanner ran. No ports were open, because I had not started any services.
- For `8.8.8.8` the checker printed `OUT OF SCOPE` and stopped. The scanner never started, so nothing was sent to that address.
- The exit code of the second line was `1`.

## Errors

I gave it a scope file that does not exist, and a scope file with a line it cannot read.

```bash
python3 scopecheck.py 127.0.0.1 -s /no/such/file; echo "exit code: $?"
printf 'nonsense line\n' > ~/bad-scope.txt
python3 scopecheck.py 127.0.0.1 -s ~/bad-scope.txt; echo "exit code: $?"
```

![Errors for a missing scope file and a bad line](images/03-scopecheck-errors.png)

- A missing file printed `cannot read the scope file` and exit code `2`.
- The bad line printed `bad scope file, line 1: expected 'in: VALUE' or 'out: VALUE'` and exit code `2`.
- Exit code `2` is not `0`, so an error also stops a chained scan.

## What I learned

- A written scope is only useful if something checks it, and the exit code lets any command in a chain do that.
- An explicit `out:` entry is safer than relying on the order of entries, because it always wins.
- The checker is only as good as the scope file, and it does not stop a scan that I start without it.

## Not tested yet

- I did not test host-name entries such as `in: lab.local`, IPv6 addresses, or a scope file with several `in:` entries. The script supports the first two, but I have not run them.

## Cleaning up

```bash
rm ~/scope.txt ~/bad-scope.txt
rm -rf __pycache__
```