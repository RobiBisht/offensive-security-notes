# The CIA Triad and Risk

[Back to security basics](README.md)

The CIA triad is the first idea in security: protect confidentiality, integrity and availability. I did one small lab for each letter on Kali Linux (WSL2), using only my own files and my own services. Everything I ran is shown below.

## The three goals

- **Confidentiality:** only the right people can read the data.
- **Integrity:** the data has not been changed without anyone noticing.
- **Availability:** the data or service works when it is needed.

An attack usually breaks one of the three. Each control I tried below protects one of them.

## Lab 1: Confidentiality with encryption

I made a file with a fake secret, encrypted it with AES-256, looked at the stored bytes, and then decrypted it. The password is a made-up lab value.

```bash
mkdir -p ~/cia-lab && cd ~/cia-lab
echo "launch code: not-a-real-secret" > secret.txt
cat secret.txt
openssl enc -aes-256-cbc -pbkdf2 -in secret.txt -out secret.enc -pass pass:not-a-real-password
file secret.enc
od -A x -t x1z secret.enc | head -3
openssl enc -d -aes-256-cbc -pbkdf2 -in secret.enc -pass pass:not-a-real-password
openssl enc -d -aes-256-cbc -pbkdf2 -in secret.enc -pass pass:wrong-guess 2>&1 | head -1
```

![Encrypting and decrypting a file with OpenSSL](images/01-cia-confidentiality.png)

- `file` identified the result as `openssl enc'd data with salted password`.
- The hex dump starts with `Salted__`, which is the header OpenSSL adds, and the rest looks like random bytes. The secret text does not appear.
- The right password gave back `launch code: not-a-real-secret`.
- The wrong password printed `bad decrypt` and no secret.
- `xxd` was not installed on my Kali, so I used `od` to show the bytes.

## Lab 2: Integrity with a checksum

I saved a fingerprint of a file, checked it, changed the file, and checked again. I wrote the fingerprint to a file, so the hash itself was never printed.

```bash
echo "quarterly report: 100 units" > report.txt
sha256sum report.txt > report.sha256
sha256sum -c report.sha256
echo "quarterly report: 900 units" > report.txt
sha256sum -c report.sha256
```

![Checking a file with sha256sum before and after a change](images/01-cia-integrity.png)

- The first check printed `report.txt: OK`.
- After I changed 100 to 900, the check printed `report.txt: FAILED` and the warning `1 computed checksum did NOT match`.
- A checksum does not stop a change, but it shows that one happened. It only helps if the saved fingerprint cannot be changed too.

## Lab 3: Availability with my port scanner

I used the port scanner from my programming folder to check the SSH port while the service was running and after I stopped it.

```bash
S=/mnt/d/labs/offensive-security-notes/02-programming/01-port-scanner
sudo service ssh start
python3 $S/portscan_threaded.py -p 22
sudo service ssh stop
python3 $S/portscan_threaded.py -p 22
```

![Port 22 open and then closed after stopping SSH](images/01-cia-availability.png)

- With SSH running, the scanner printed `Port 22 is open`.
- After `sudo service ssh stop`, the result was `Open ports: []`, so the service was no longer available.
- A stopped service is an availability problem, whether the cause is an attack, a crash or a mistake.

## Risk

Risk is the chance that something bad happens, combined with how bad it would be. These are the words I use:

| Term | Meaning |
|---|---|
| Asset | something worth protecting, such as a file or a service |
| Threat | something that could cause harm |
| Vulnerability | a weakness that a threat can use |
| Likelihood | how probable the harm is |
| Impact | how bad the harm would be |
| Control | something that reduces risk |

Risk is the likelihood multiplied by the impact. A risk with low likelihood but high impact can still matter.

These are my own example ratings for the labs, not measurements:

| Asset | Threat | Likelihood | Impact | Control from the labs |
|---|---|---|---|---|
| secret.txt | someone reads the file | medium | high | encrypt it |
| report.txt | someone edits the numbers | low | high | keep a checksum |
| SSH service | the service stops | medium | medium | monitor the port and restart the service |

## What I learned

- Each letter of the triad has its own simple control: encryption, checksums and keeping the service running.
- Encryption protects confidentiality only while the password stays secret.
- A failed checksum tells me that something changed, but not who changed it or why.
- My own port scanner can check availability, so the tools from Phase 2 are useful here.

## Cleaning up

```bash
cd ~
rm -r ~/cia-lab
rm -rf $S/__pycache__
```