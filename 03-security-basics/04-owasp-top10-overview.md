# OWASP Top 10 Overview

[Back to security basics](README.md)

The OWASP Top 10 is a list of the ten most critical risks to web applications, written by the Open Worldwide Application Security Project. It is an awareness document and not a full checklist, but pentesters and developers use its names as a common language. I used the 2025 edition from [owasp.org/Top10/2025](https://owasp.org/Top10/2025/), because the older 2021 list in many tutorials has changed. I ran labs for three of the ten categories on my own lab website, and I only read about the other seven.

## The 2025 list

| Rank | Category | What it means, in my words | My lab |
|---|---|---|---|
| A01 | Broken Access Control | users can do things they should not be allowed to do. OWASP now includes SSRF here | Lab 1 |
| A02 | Security Misconfiguration | insecure settings, defaults or extra files left on a system | Lab 2 |
| A03 | Software Supply Chain Failures | risk from the libraries, tools and build steps that an application depends on | reading only |
| A04 | Cryptographic Failures | sensitive data is not protected well enough when stored or sent | reading only |
| A05 | Injection | untrusted input is run as part of a command or a query | reading only |
| A06 | Insecure Design | security was missing from the design, so it is not just a coding mistake | reading only |
| A07 | Authentication Failures | weak login, session or password handling lets someone pose as another user | reading only |
| A08 | Software or Data Integrity Failures | code or data is trusted without checking that it was not changed | reading only |
| A09 | Security Logging and Alerting Failures | events are not logged, or are logged but nobody is alerted | Lab 3 |
| A10 | Mishandling of Exceptional Conditions | errors and unusual situations are handled badly | reading only |

- A03 and A10 are new categories in 2025.
- A04 connects to my [hashing and encryption note](02-hashing-and-encryption.md), and A08 connects to the checksum lab in my [CIA note](01-cia-and-risk.md).
- The exposed `config.txt` file and the version banners in my [pentest methodology note](03-pentest-methodology.md) are also examples of A02.

## Setup

I made a fake website with a fake backup file in the `backup` folder. The password in it is a made-up value.

```bash
mkdir -p ~/lab-web/admin ~/lab-web/images ~/lab-web/backup
echo "admin area" > ~/lab-web/admin/index.html
echo "login page" > ~/lab-web/login.html
echo "my notes" > ~/lab-web/notes.txt
echo "User-agent: *" > ~/lab-web/robots.txt
printf 'db_user=admin\ndb_password=not-a-real-password\n' > ~/lab-web/backup/old-config.bak
ls -R ~/lab-web
```

## Lab 1: A01 Broken Access Control

I started the web server with its log going to a file, and asked for the admin page without logging in.

```bash
P=/mnt/d/labs/offensive-security-notes/02-programming
python3 -m http.server 8000 --bind 127.0.0.1 --directory ~/lab-web > ~/server.log 2>&1 &
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8000/admin/
curl -s http://127.0.0.1:8000/admin/
```

![Reading the admin page without logging in](images/04-owasp-a01-access.png)

- The first `curl` printed only the status code, `200`, which means the page was served.
- The second `curl` printed the page, `admin area`.
- I never logged in, and the server never asked me to. Anyone who knows or guesses the address can open the admin page.
- A fix is to check on the server, for every request, that the user is logged in and allowed to see the page.

## Lab 2: A02 Security Misconfiguration

I asked for the `backup` folder, and the server showed me what was in it.

```bash
curl -s http://127.0.0.1:8000/backup/ | grep -o 'href="[^"]*"'
curl -s http://127.0.0.1:8000/backup/old-config.bak
```

![The backup folder listing and the file inside it](images/04-owasp-a02-misconfig.png)

- The folder has no index page, so the server listed its contents. The first command found one file: `old-config.bak`.
- Reading the file printed `db_user=admin` and `db_password=not-a-real-password`.
- Two mistakes together caused this: the file listing is switched on, and a backup file sits in the folder that the server publishes.
- A fix is to turn off folder listings, keep backups and configuration outside the published folder, and change any password that was exposed.

## Lab 3: A09 Logging and Alerting Failures

I emptied the server log, ran my directory brute-forcer against the server, and looked at what the log recorded.

```bash
: > ~/server.log
python3 $P/02-dir-bruteforcer/dirbust.py http://127.0.0.1:8000 $P/02-dir-bruteforcer/wordlist-small.txt | tail -1
wc -l < ~/server.log
grep -c '" 404 ' ~/server.log
tail -3 ~/server.log
if [ "$(grep -c '" 404 ' ~/server.log)" -gt 10 ]; then echo "ALERT: many 404 answers in the server log"; fi
```

![The server log after a brute-force run, and a small alert](images/04-owasp-a09-logging.png)

- The brute-forcer finished in 0.05 seconds and found 4 paths.
- The log had 59 lines. Each missing page adds two lines: the request line, and a line with `code 404, message File not found`.
- 27 requests were answered with `404`, so the whole attack is in the log, with its time and the address it came from.
- The server only writes these lines to a file. Nothing warned me while they were written.
- The last command is a check that I wrote myself: if there are more than 10 `404` answers, it prints `ALERT: many 404 answers in the server log`. It printed the alert.
- A log is only useful if someone reads it, so real systems send these events to a monitoring tool that alerts a person.

## What I learned

- A page that is hidden or hard to guess is not protected, because my brute-forcer found the paths and the server served them to anyone.
- Several small mistakes can add up to one finding, such as a folder listing plus a backup file.
- Logs record an attack well, but without an alert nobody notices it in time.
- I only tested three of the ten categories. The other seven I know from reading, and I will test them when I have a suitable lab.

## Cleaning up

```bash
jobs
kill %1
rm -r ~/lab-web ~/server.log
rm -rf $P/*/__pycache__
```
