# Legal Basics and Ethics

[Back to security basics](README.md)

I am a student and not a lawyer. These are my study notes, they are not legal advice, and laws change, so before any paid or real work I would get a written contract and ask a lawyer. I read the points below in December 2026 from the text of the Information Technology Act, 2000 and from news and guides that quote it. I live in India, so I looked at Indian law.

## The one idea that decides everything

Almost everything a penetration tester does would be a crime without permission. Port scanning, guessing paths and reading files are the same actions that an attacker takes. The difference is written permission from the owner of the system. That is why my [pentest methodology note](03-pentest-methodology.md) starts with a scope file.

## What the IT Act says, as I understand it

- **Section 43** lists acts done "without permission of the owner or any other person who is in charge" of a computer, computer system or computer network. They include accessing it, downloading data from it, introducing a virus, damaging it, disrupting it and denying an authorized person access. The person who does this is liable to pay compensation to the person affected. This is a civil section.
- **Section 66** makes the same acts a crime when they are done dishonestly or fraudulently. The punishment is up to three years in prison, a fine of up to five lakh rupees, or both.
- **Section 70** covers systems that the government declares protected, such as critical infrastructure. One guide says that unauthorized access to a protected system can bring up to ten years in prison. I did not check the exact text of this one, so I treat it as a reminder that some systems are far more serious than others.
- Other laws can apply as well. For example, the Bharatiya Nyaya Sanhita, which replaced the Indian Penal Code, covers related offences such as theft and criminal trespass.
- Sections 43 and 66 both depend on permission. With written permission from the owner, the same actions are a test and not an offence. This is a simple reading and not a legal opinion.

## What counts as permission

- Permission is written, and it comes from a person who has the authority over the system. A friend saying "go ahead" about a company server is not permission.
- It names what may be tested, what may not, and when.
- Systems on a cloud or hosting service can also have rules from the provider, so I would check those too.
- Practice platforms such as OverTheWire, TryHackMe and retired Hack The Box machines are built for practice, and they give permission through their rules.
- My own lab on my own machine is mine, so I can give myself permission. I still write it down, to build the habit.

## Ethics in practice

- Stay inside the scope. If a target turns out to be out of scope, stop.
- Take only what is needed to prove a finding, and handle any data I see with care.
- Do not cause damage. Do not do denial of service unless the owner has agreed to it in writing.
- Report to the owner only, and give them time to fix the problem before anything is shared.
- Never publish real flags, passwords or customer data. This repository follows that rule, and every secret in my notes is made up.
- A bug bounty program is permission only inside its own rules, so I must read them first.

## Templates

I made two reusable templates and filled in one version for my own lab.

- [Permission to test](templates/permission-to-test.md): who owns the systems, what is in and out of scope, the rules and the reporting.
- [Rules of engagement checklist](templates/rules-of-engagement-checklist.md): what to confirm before, during and after a test.

This is the permission for my lab, in the shape of the template:

| Field | My lab |
|---|---|
| Owner and tester | me, on my own machine |
| In scope | `127.0.0.0/24` and the web server on port 8000 |
| Out of scope | `127.0.0.2` and every other machine and network |
| Not allowed | denial of service, and anything that leaves my machine |
| Data | made-up lab data only |
| Report | the notes in this repository |

## Lab: a tool that checks the scope

A written scope only protects me if I follow it, so I built a small tool that checks it. It is described in the [scope checker README](../02-programming/04-scope-check/README.md). I run it before a scan, and the scan starts only if the target is in scope.

```bash
python3 scopecheck.py 127.0.0.1 -s ~/scope.txt && python3 $P/01-port-scanner/portscan_threaded.py 127.0.0.1 -p 22,8000
python3 scopecheck.py 8.8.8.8 -s ~/scope.txt && python3 $P/01-port-scanner/portscan_threaded.py 8.8.8.8 -p 22,8000
```

![The scanner runs for an in-scope target and is blocked for an out-of-scope one](../02-programming/04-scope-check/images/02-scopecheck-chain.png)

- For `127.0.0.1` the checker said `IN SCOPE` and the scanner ran.
- For `8.8.8.8` it said `OUT OF SCOPE` and the scanner never started, so nothing was sent to that address.
- The scope check looks only at the address, so it never contacts the target itself.

## What I learned

- The law around hacking depends on permission, and permission has to be written and clear.
- A scope is useful only if I follow it, so it helps to have a tool that checks it for me.
- The same skill can be a crime or a job, and the difference is in the paperwork and the rules I keep.
- I should ask a lawyer before doing paid work, because these notes are not enough on their own.
