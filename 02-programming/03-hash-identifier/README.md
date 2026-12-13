# Hash Identifier in Python

[Back to programming index](../README.md)

My third security tool: a script that looks at a hash and lists the algorithms that could have produced it. It uses the length and the format of the hash. I wrote and tested it on Kali Linux (WSL2), using hashes that I made from made-up text. Use it only on hashes from your own lab or from systems you have written permission to test.

## Files

| File | What it is |
|---|---|
| `hashid.py` | The identifier. It uses only the Python standard library |

## How it works

- The script first checks for formats that start with a recognizable prefix, such as `$6$` for SHA-512 crypt, which is used for Linux password hashes.
- If there is no prefix and the text is all hexadecimal, it uses the length. For example, 32 characters could be MD5, NTLM or MD4, and 64 characters could be SHA-256, SHA3-256 or BLAKE2s-256.
- Length and format are only hints, so the result is a list of candidates and not proof. When several algorithms share a length, the tool says that the length alone cannot tell them apart.
- It never prints a full hash. It shows the length and the first 8 characters, so real hashes do not end up in screenshots, logs or notes.
- For each line it reads only the first word, so the output of `md5sum`, `sha1sum` or `sha256sum` can be piped in directly.

| Input | How to give it |
|---|---|
| one or more hashes | as arguments: `python3 hashid.py HASH` |
| a file with one hash per line | `python3 hashid.py -f FILE`. Blank lines and lines that start with `#` are skipped |
| a pipe | `... \| python3 hashid.py` when no arguments and no file are given |

The formats in the script are plain hex (32, 40, 56, 64, 96 and 128 characters), SHA-512 crypt, SHA-256 crypt, MD5 crypt, Apache MD5, bcrypt, yescrypt, Argon2 and MySQL 4.1 and later.

## Hex hashes

I made the hashes of the made-up word `hello` and piped them straight into the tool, so the full hash never appeared on screen.

```bash
echo -n hello | md5sum | python3 hashid.py
echo -n hello | sha1sum | python3 hashid.py
echo -n hello | sha256sum | python3 hashid.py
```

![Identifying MD5, SHA-1 and SHA-256 hashes](images/01-hashid-hex.png)

- The MD5 hash had 32 characters and the tool listed MD5, NTLM and MD4.
- The SHA-1 hash had 40 characters and the tool listed SHA-1 and RIPEMD-160.
- The SHA-256 hash had 64 characters and the tool listed SHA-256, SHA3-256 and BLAKE2s-256.
- All three results ended with `length alone cannot tell these apart`, because several algorithms share the same length.

## Password hash formats and bad input

I made Linux-style password hashes from a dummy password with `openssl passwd`, and then gave the tool something that is not a hash.

```bash
openssl passwd -6 -salt labsalt not-a-real-password | python3 hashid.py
openssl passwd -1 -salt labsalt not-a-real-password | python3 hashid.py
echo "not-a-hash" | python3 hashid.py
```

![Identifying SHA-512 crypt and MD5 crypt hashes, and a non-hash](images/02-hashid-formats.png)

- The first hash had 97 characters and started with `$6$labsa`. The tool identified it as SHA-512 crypt, the format used for Linux passwords.
- The second hash had 33 characters and started with `$1$labsa`. The tool identified it as MD5 crypt.
- A format with a prefix gives one clear answer, unlike a plain hex hash.
- `not-a-hash` printed `No match: unknown length or format`.

## File mode and an error

I built a file with a comment line and three hashes, and ran the tool on it. I did not print the file, because that would show the full hashes.

```bash
printf '# my lab hashes\n' > ~/lab-hashes.txt
echo -n a | md5sum >> ~/lab-hashes.txt
echo -n a | sha1sum >> ~/lab-hashes.txt
echo -n a | sha256sum >> ~/lab-hashes.txt
python3 hashid.py -f ~/lab-hashes.txt
python3 hashid.py -f /no/such/file
```

![Identifying three hashes from a file, and a missing file](images/03-hashid-file.png)

- The tool skipped the comment line and numbered the three hashes `[1]`, `[2]` and `[3]`: MD5, SHA-1 and SHA-256 candidates.
- A file that does not exist printed `cannot read the file: [Errno 2] No such file or directory` and no Python traceback.

## What I learned

- A plain hex hash tells me only its length, and several algorithms share each length, so I can get a list of candidates and not an answer.
- A prefix such as `$6$` or `$1$` identifies the format at once.
- Printing only the first 8 characters is enough to tell hashes apart in the output, and it keeps full hashes out of my notes.

## Not tested yet

- The script also knows bcrypt, yescrypt, Argon2, Apache MD5 and MySQL hashes. I have not tested these with real examples yet, so I only rely on what the screenshots show.

## Cleaning up

```bash
rm ~/lab-hashes.txt
rm -rf __pycache__
```