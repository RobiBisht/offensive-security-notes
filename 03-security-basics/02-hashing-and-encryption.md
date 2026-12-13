# Hashing, Encoding and Encryption

[Back to security basics](README.md)

Hashing, encoding and encryption look similar, because all three turn readable data into something that looks random. They do different jobs, and mixing them up is a common mistake. I ran one small lab for each on Kali Linux (WSL2), using only text that I made up. In every hash lab I show only the first 16 characters of each hash with `cut -c1-16`, so no full hash goes into this repository.

## The three ideas

| | Hashing | Encoding | Encryption |
|---|---|---|---|
| Can it be reversed? | No | Yes, by anyone | Yes, with the key |
| Does it need a key? | No | No | Yes |
| What it is for | checking data and storing passwords | making data fit a format | keeping data secret |
| What I used | `sha256sum` | `base64` | `openssl` with AES-256 |

I used encryption in my [CIA triad lab](01-cia-and-risk.md), where the file could only be read back with the right password. For public and private keys, I made an SSH key pair in my [Linux SSH notes](../01-foundations/01-linux/04-ssh-and-networking.md).

I also wrote a small tool that lists which hash algorithm a hash could come from, based on its length and format: [hash identifier](../02-programming/03-hash-identifier/README.md).

## Lab 1: What a hash does

I hashed the word `hello` twice, then a word with one letter changed, and then compared the length of three algorithms.

```bash
echo -n "hello" | sha256sum | cut -c1-16
echo -n "hello" | sha256sum | cut -c1-16
echo -n "hellp" | sha256sum | cut -c1-16
for a in md5sum sha1sum sha256sum; do echo -n "hello" | $a | awk -v n=$a '{print n, length($1), "hex characters"}'; done
```

![Hashing hello twice, hellp once, and comparing hash lengths](images/02-hash-properties.png)

- `echo -n` sends the text without a newline, so the hash is of exactly `hello`.
- The two hashes of `hello` were identical: the same input always gives the same hash.
- Changing one letter, from `hello` to `hellp`, gave a completely different hash. A tiny change in the input changes the whole output.
- MD5 gave 32 hex characters, SHA-1 gave 40 and SHA-256 gave 64.
- A hash cannot be turned back into the original text. The only way to find the input is to guess it and compare the hashes.

## Lab 2: Encoding is not encryption

I encoded a text with Base64 and decoded it again.

```bash
echo -n "launch code" | base64
echo -n "launch code" | base64 | base64 -d; echo
```

![Encoding and decoding with Base64](images/02-encoding-vs-encryption.png)

- `launch code` became `bGF1bmNoIGNvZGU=`, which is the same text written with letters and digits.
- `base64 -d` turned it back into `launch code`. I gave it no password or key.
- Base64 is only a way to write data, so it hides nothing. Anyone can decode it, which is the difference from the AES encryption in my CIA lab.

## Lab 3: Why passwords need a salt

I hashed the word `password` and then hashed it again with two different made-up prefixes.

```bash
echo -n "password" | sha256sum | cut -c1-16
echo -n "k3xpassword" | sha256sum | cut -c1-16
echo -n "m9zpassword" | sha256sum | cut -c1-16
```

![The same password hashed with no salt and with two different salts](images/02-salting.png)

- The plain word `password` always gives the same hash, so everyone who uses that password has the same stored value. An attacker can compare stolen hashes against a list of hashes of common passwords.
- With the prefix `k3x` and with the prefix `m9z`, the results were completely different from each other and from the plain hash.
- A random prefix like this is called a salt. With a different salt for every user, one precomputed list no longer works for everyone.
- I used salts that I made up for the lab. Real systems generate a random salt for each password and store it next to the hash.

## What I learned

- A hash checks data and cannot be reversed, encoding changes the format and can be reversed by anyone, and encryption hides data and needs a key to reverse.
- Seeing a Base64 string means the data is probably not protected at all.
- MD5 and SHA-1 are older algorithms that are no longer considered safe for security work, so I use SHA-256 for checksums.
- Hashing a password without a salt is weak, because identical passwords give identical hashes.