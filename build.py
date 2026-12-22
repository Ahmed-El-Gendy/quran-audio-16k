"""Makes the 16 kbps packs of one recitation from its 64 kbps files, and checks every ayah.

  python build.py <zip with 001001.mp3 ...> <out folder>
"""
import os, re, subprocess, sys, zipfile, hashlib, array, math
from concurrent.futures import ThreadPoolExecutor

VERSES = [7,286,200,176,120,165,206,75,129,109,123,111,43,52,99,128,111,110,98,135,112,78,118,64,77,227,93,88,69,60,34,30,73,54,45,83,182,88,75,85,54,53,89,59,37,35,38,29,18,45,60,49,62,55,78,96,29,22,24,13,14,11,11,18,12,12,30,52,52,44,28,28,20,56,40,31,50,40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,4,5,6]
assert sum(VERSES) == 6236
src, out = sys.argv[1], sys.argv[2]
os.makedirs("mp3", exist_ok=True); os.makedirs("m4a", exist_ok=True); os.makedirs(out, exist_ok=True)
with zipfile.ZipFile(src) as z:
    for n in z.namelist():
        if re.fullmatch(r"(.*/)?\d{6}\.mp3", n):
            open("mp3/" + n.split("/")[-1], "wb").write(z.read(n))

RATE = 32000
# 60 ms of silence after each ayah, so that no decoder can cut its last sound
TAIL = bytes(2 * RATE * 60 // 1000)

def run(cmd, data=None):
    r = subprocess.run(cmd, input=data, capture_output=True)
    if r.returncode: raise RuntimeError(" ".join(cmd) + r.stderr.decode("utf-8", "replace")[-500:])
    return r.stdout

def pcm(path):
    return run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"])

def stats(raw):
    a = array.array("h", raw); step = a[::4]
    return len(a) / RATE, 10 * math.log10(sum(x * x for x in step) / max(len(step), 1) + 1)

def one(name):
    raw = pcm(f"mp3/{name}.mp3"); target = f"m4a/{name}.m4a"
    run(["fdkaac", "-S", "-p", "5", "-b", "16000", "-G", "2", "--moov-before-mdat", "-R", "--raw-channels", "1", "--raw-rate", str(RATE),
         "--raw-format", "S16L", "-o", target, "-"], raw + TAIL)
    s0, v0 = stats(raw); s1, v1 = stats(pcm(target))
    return name, os.path.getsize(target), s0, s1, v1 - v0

if len(sys.argv) > 3:  # try a few ayahs only
    for n in sys.argv[3:]: print(one(n))
    sys.exit()

names = [f"{s:03d}{a:03d}" for s, n in enumerate(VERSES, 1) for a in range(1, n + 1)]
with ThreadPoolExecutor(os.cpu_count()) as pool:
    rows = list(pool.map(one, names))

bad = [r for r in rows if abs(r[2] - r[3]) > 0.15 or abs(r[4]) > 2]
print("ayahs", len(rows), "hours", round(sum(r[2] for r in rows) / 3600, 2), "MB", round(sum(r[1] for r in rows) / 1e6, 1))
print("length difference max", max(abs(r[2] - r[3]) for r in rows), "loudness difference max", max(abs(r[4]) for r in rows))
print("to look at:", bad[:40])
if len(bad) > 20: sys.exit("too many files differ")

size = {r[0]: r[1] for r in rows}
sums = []
for s, n in enumerate(VERSES, 1):
    data = b"".join(open(f"m4a/{s:03d}{a:03d}.m4a", "rb").read() for a in range(1, n + 1))
    open(f"{out}/{s:03d}.pack", "wb").write(data)
    sums.append(f"{hashlib.sha256(data).hexdigest()}  {s:03d}.pack")
open(f"{out}/sizes.txt", "w").write("".join(f"{n}.m4a {size[n]}\n" for n in names))
open(f"{out}/SHA256SUMS", "w").write("\n".join(sums) + "\n")
