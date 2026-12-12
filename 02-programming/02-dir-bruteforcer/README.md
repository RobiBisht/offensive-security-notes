# Directory Brute-Forcer in Python

[Back to programming index](../README.md)

My second security tool: a script that tries many common names as paths on a web server and reports which ones exist. I wrote and tested it on Kali Linux (WSL2), against a small web server that I built myself on `127.0.0.1`. For authorized testing only: I use it on my own lab or on systems I have written permission to test.

## Files

| File | What it is |
|---|---|
| `dirbust.py` | The brute-forcer. It uses only the Python standard library |
| `wordlist-small.txt` | A small practice wordlist of common directory and file names |

## How it works

- The script reads the wordlist and sends one `HEAD` request for every word. A `HEAD` request returns only the status code and headers, not the page.
- It does not follow redirects, so a `301` answer stays visible, together with the address it points to.
- It shows only the status codes that matter: `200`, `204`, `301`, `302`, `307`, `401` and `403`. A `404` means the path does not exist.
- It checks that the target answers before it starts, and it stops with a message if it does not.
- Many requests run at the same time with `ThreadPoolExecutor`, the same idea as in my port scanner.

| Option | Meaning | Default |
|---|---|---|
| `url` | base URL, for example `http://127.0.0.1:8000` | required |
| `wordlist` | text file with one word per line | required |
| `-x`, `--extensions` | extra extensions to try for every word, for example `html,txt` | none |
| `-s`, `--status` | status codes to show | `200,204,301,302,307,401,403` |
| `-t`, `--threads` | number of threads | `10` |
| `--timeout` | seconds to wait for each request | `3` |

## My test web server

I made a small fake website with three directories and three files. The wordlist contains all six names, so the script has something to find. I served it on `127.0.0.1` with Python's built-in web server.

```bash
mkdir -p ~/lab-web/admin ~/lab-web/images ~/lab-web/backup
echo "admin area" > ~/lab-web/admin/index.html
echo "login page" > ~/lab-web/login.html
echo "my notes" > ~/lab-web/notes.txt
echo "User-agent: *" > ~/lab-web/robots.txt
ls -R ~/lab-web
python3 -m http.server 8000 --bind 127.0.0.1 --directory ~/lab-web > /dev/null 2>&1 &
```

![Creating the test website and starting the web server](images/01-dirbust-lab-setup.png)

- `admin`, `images` and `backup` are directories. `backup` and `images` are empty, and `admin` holds one file.
- `login.html`, `notes.txt` and `robots.txt` are files in the top directory.
- The last command starts the web server in the background, and the job number appears in square brackets.

## Running the brute-forcer

I ran it three times: with the wordlist alone, with extensions, and against a port where nothing listens.

```bash
python3 dirbust.py http://127.0.0.1:8000 wordlist-small.txt
python3 dirbust.py http://127.0.0.1:8000 wordlist-small.txt -x html,txt -t 20
python3 dirbust.py http://127.0.0.1:9 wordlist-small.txt
```

![Three runs of the directory brute-forcer](images/02-dirbust-runs.png)

- The first run tried 31 words and found `/admin`, `/backup` and `/images` as `301` redirects, and `/robots.txt` as `200` with a size of 14 bytes. It took 1.06 seconds.
- The `301` lines show where the redirect points: `/admin -> /admin/`. The web server redirects a directory to the same name with a slash at the end.
- The second run added the extensions `html` and `txt`, so it tried 93 paths in 1.09 seconds. It found the same four paths plus `/login.html` and `/notes.txt`.
- The third run stopped at once with `Cannot reach http://127.0.0.1:9. Is the web server running?`, because nothing listens on port 9.

## What I learned

- The empty `backup` directory still showed up, so the script shows what exists, not whether it holds anything useful.
- The extension option found two files that the plain wordlist could not find.
- A brute-forcer only finds names that are in its wordlist, so the quality of the wordlist matters.
- Not following redirects shows what the server really answers, and the redirect target tells me the real path.

## Cleaning up

```bash
jobs
kill %1
rm -r ~/lab-web
rm -rf __pycache__
```

`jobs` first, because `%1` is the web server only if no other background job is running in that terminal.