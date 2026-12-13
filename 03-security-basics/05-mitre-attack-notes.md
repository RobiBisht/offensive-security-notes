# MITRE ATT&CK Notes

[Back to security basics](README.md)

MITRE ATT&CK is a public knowledge base of how real attackers work. It gives each behavior a name and an ID, so security teams, testers and reports can describe the same thing in the same words. I checked the names and IDs below on [attack.mitre.org](https://attack.mitre.org/). The current version is v20, released in October 2026, and its Enterprise matrix has 15 tactics.

## How it is organized

- A **tactic** is the goal of an attacker at one step, for example Reconnaissance or Credential Access. Tactic IDs look like `TA0043`.
- A **technique** is a way to reach that goal, for example Active Scanning. Technique IDs look like `T1595`.
- A **sub-technique** is a more specific version of a technique, for example Wordlist Scanning is `T1595.003`.

I used these tactics in this note:

| Tactic | ID | What the attacker wants |
|---|---|---|
| Reconnaissance | `TA0043` | gather information to plan the attack |
| Credential Access | `TA0006` | steal account names and passwords |
| Discovery | `TA0007` | learn about the system or network after getting in |

## Mapping my mini pentest to ATT&CK

In my [pentest methodology note](03-pentest-methodology.md) I tested my own lab with my own tools. Here I wrote down each step as an ATT&CK technique and printed the result as a table.

```bash
cat > ~/attack-map.csv <<'EOF'
step,what I ran,tactic,id,technique
1,curl -sI (server headers),Reconnaissance,T1592.002,Gather Victim Host Information: Software
2,portscan_banner.py (open ports),Reconnaissance,T1595,Active Scanning
3,portscan_banner.py -b (banners),Reconnaissance,T1592.002,Gather Victim Host Information: Software
4,dirbust.py (wordlist),Reconnaissance,T1595.003,Wordlist Scanning
5,curl config.txt (password in a file),Credential Access,T1552.001,Unsecured Credentials: Credentials In Files
EOF
awk -F, '{printf "%-5s %-40s %-18s %-11s %s\n", $1, $2, $3, $4, $5}' ~/attack-map.csv
cut -d, -f4 ~/attack-map.csv | tail -n +2 | sort | uniq -c
cut -d, -f3 ~/attack-map.csv | tail -n +2 | sort | uniq -c
```

![My five test steps mapped to ATT&CK techniques](images/05-attack-mapping.png)

- The `awk` line printed the file as an aligned table with the step, the command, the tactic, the ID and the technique name.
- `T1592.002` appeared twice, because both the web server headers and the scanner banners reveal software and versions.
- Four steps belong to Reconnaissance and one belongs to Credential Access.

## Why I chose each technique

- **Server headers and banners, `T1592.002` (Gather Victim Host Information: Software):** the `Server:` line and the SSH banner told me which software and versions run on the target. ATT&CK describes this technique as gathering information about the software on a host, including versions.
- **Port scan, `T1595` (Active Scanning):** my scanner probed the target to find open ports. ATT&CK lists Scanning IP Blocks (`T1595.001`) for sweeping address ranges, and I scanned one machine, so I used the parent technique.
- **Directory brute-forcer, `T1595.003` (Wordlist Scanning):** it tries many likely names from a wordlist to find pages and folders.
- **Password in `config.txt`, `T1552.001` (Unsecured Credentials: Credentials In Files):** a password was stored in a plain file. ATT&CK describes attackers searching file systems and shares for such files, and mine was served over the web, so this is the closest match and not a perfect one.

## Two things I learned about the names

- **My brute-forcer is not "Brute Force".** The tool has "brute-forcer" in its name, but ATT&CK has a separate technique, Brute Force (`T1110`), in Credential Access, for guessing passwords. MITRE says Wordlist Scanning aims at finding content and infrastructure and not valid credentials. My tool guesses paths, so Wordlist Scanning is the right match.
- **The same scan can be a different technique.** An attacker who scans from outside, before getting in, is doing Active Scanning (`T1595`). An attacker who is already inside a network and scans it for services is doing Network Service Discovery (`T1046`) in the Discovery tactic. I scanned my own machine, so choosing `T1595` was my judgment.

## Detection

The ATT&CK page for Wordlist Scanning suggests defenders watch for large numbers of requests coming from one source. The alert I wrote in my [OWASP note](04-owasp-top10-overview.md) uses the same idea in a tiny form: it counts the `404` answers in the server log and prints a warning when there are more than 10. Real tools do this at a larger scale, but the logic is similar.

## What I learned

- ATT&CK gives names and IDs to what I do in a test, so I can describe it in a report in a standard way.
- A technique can look like another one. The tool name "brute-forcer" misled me, and the definition on the ATT&CK page settled it.
- The framework describes behaviors for both sides: a tester uses it to explain what was done, and a defender uses it to decide what to detect.
- I mapped only the steps from my own lab. I have not used the other tactics, such as Execution or Persistence, in any lab.

## Cleaning up

```bash
rm ~/attack-map.csv
```
