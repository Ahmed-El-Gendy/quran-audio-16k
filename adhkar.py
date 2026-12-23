"""Makes the 16 kbps pack of the Hisn al-Muslim recordings from the site's MP3 files, and checks every one.

  python adhkar.py <out folder>

adhkar.txt lists the recordings: "<number> <bytes of the site's file>".
"""
import array, hashlib, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

SITE = "https://www.hisnmuslim.com/audio/ar/"
RATE = 32000
TAIL = bytes(2 * RATE * 60 // 1000)  # 60 ms of silence, so that no decoder can cut the last sound
out = sys.argv[1]
for d in ("mp3", "m4a", out): os.makedirs(d, exist_ok=True)

def run(cmd, data=None):
    r = subprocess.run(cmd, input=data, capture_output=True)
    if r.returncode: raise RuntimeError(" ".join(cmd) + r.stderr.decode("utf-8", "replace")[-500:])
    return r.stdout

def pcm(path):  # only the sound: the MP3 files also carry a cover picture
    return run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"])

def stats(raw):
    a = array.array("h", raw); step = a[::4]
    return len(a) / RATE, 10 * math.log10(sum(x * x for x in step) / max(len(step), 1) + 1)

def one(row):
    name, size = row; mp3, target = f"mp3/{name}.mp3", f"m4a/{name}.m4a"
    run(["curl", "-sS", "--fail", "--retry", "5", "-A", "Mozilla/5.0", "-o", mp3, f"{SITE}{name}.mp3"])
    if os.path.getsize(mp3) != size: raise RuntimeError(f"{name}: {os.path.getsize(mp3)} bytes, expected {size}")
    raw = pcm(mp3)
    run(["fdkaac", "-S", "-p", "5", "-b", "16000", "-G", "2", "--moov-before-mdat", "-R", "--raw-channels", "1", "--raw-rate", str(RATE),
         "--raw-format", "S16L", "-o", target, "-"], raw + TAIL)
    s0, v0 = stats(raw); s1, v1 = stats(pcm(target))
    return name, os.path.getsize(target), s0, s1, v1 - v0

rows = [(a, int(b)) for a, b in (l.split() for l in open("adhkar.txt"))]
with ThreadPoolExecutor(4) as pool: done = list(pool.map(one, rows))
print("recordings", len(done), "minutes", round(sum(r[2] for r in done) / 60, 1), "MB", round(sum(r[1] for r in done) / 1e6, 2))
print("length difference max", max(abs(r[2] - r[3]) for r in done), "loudness difference max", max(abs(r[4]) for r in done))
bad = [r for r in done if abs(r[2] - r[3]) > 0.15 or abs(r[4]) > 2]
if bad: sys.exit(f"to look at: {bad[:40]}")

data = b"".join(open(f"m4a/{r[0]}.m4a", "rb").read() for r in done)
open(f"{out}/adhkar.pack", "wb").write(data)
open(f"{out}/sizes.txt", "w").write("".join(f"{r[0]}.m4a {r[1]}\n" for r in done))
open(f"{out}/SHA256SUMS", "w").write(f"{hashlib.sha256(data).hexdigest()}  adhkar.pack\n")
