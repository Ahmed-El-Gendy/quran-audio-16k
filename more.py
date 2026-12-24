"""Adds recordings from IslamHouse.com to the adhkar pack. The 259 recordings of adhkar-16k-v1 stay byte for byte the same.

  python more.py <out folder>

more.txt: "<recording id> <url> <from s> <to s> [<url> <from s> <to s>]". With two parts (the morning words, then the
evening words of the same reader) there is 0.7 s of silence between them. Nothing else is changed: only cut and made smaller.
"""
import hashlib, os, subprocess, sys
from adhkar_tools import RATE, TAIL, pcm, run, stats

V1 = "https://github.com/Ahmed-El-Gendy/quran-audio-16k/releases/download/adhkar-16k-v1/"
out = sys.argv[1]
for d in ("src", "m4a", out): os.makedirs(d, exist_ok=True)

def source(url):
    path = "src/" + url.rsplit("/", 1)[1]
    if not os.path.exists(path): run(["curl", "-sSL", "--fail", "--retry", "5", "-A", "Mozilla/5.0", "-o", path, url])
    return path

def part(url, a, b):
    raw = pcm(source(url)); i, j = (int(float(t) * RATE) * 2 for t in (a, b))
    if j > len(raw): raise RuntimeError(f"{url}: ends before {b}")
    s = bytearray(raw[i:j])
    n = RATE * 30 // 1000  # 30 ms fade at both ends, in the pause: no click
    for k in range(n):
        for at in (2 * k, len(s) - 2 - 2 * k):
            v = int.from_bytes(s[at:at + 2], "little", signed=True) * k // n
            s[at:at + 2] = v.to_bytes(2, "little", signed=True)
    return bytes(s)

new = []
for line in open("more.txt"):
    f = line.split()
    if not f: continue
    raw = bytes(2 * int(RATE * .7)).join(part(*f[k:k + 3]) for k in range(1, len(f), 3))
    target = f"m4a/{f[0]}.m4a"
    run(["fdkaac", "-S", "-p", "5", "-b", "16000", "-G", "2", "--moov-before-mdat", "-R", "--raw-channels", "1", "--raw-rate", str(RATE),
         "--raw-format", "S16L", "-o", target, "-"], raw + TAIL)
    (s0, v0), (s1, v1) = stats(raw), stats(pcm(target))
    print(f[0], round(s0, 2), "s", os.path.getsize(target), "bytes, length", round(s1 - s0, 3), "loudness", round(v1 - v0, 2))
    if abs(s1 - s0) > .15 or abs(v1 - v0) > 2: sys.exit("to look at: " + f[0])
    new.append(f[0])

for n in ("adhkar.pack", "sizes.txt", "SHA256SUMS"): run(["curl", "-sSL", "--fail", "--retry", "5", "-o", "src/" + n, V1 + n])
old = open("src/adhkar.pack", "rb").read()
assert hashlib.sha256(old).hexdigest() == open("src/SHA256SUMS").read().split()[0]
data = old + b"".join(open(f"m4a/{n}.m4a", "rb").read() for n in new)
open(f"{out}/adhkar.pack", "wb").write(data)
open(f"{out}/sizes.txt", "w").write(open("src/sizes.txt").read() + "".join(f"{n}.m4a {os.path.getsize(f'm4a/{n}.m4a')}\n" for n in new))
open(f"{out}/SHA256SUMS", "w").write(f"{hashlib.sha256(data).hexdigest()}  adhkar.pack\n")
