"""Shared by more.py: decoding and measuring sound."""
import array, math, subprocess

RATE = 32000
TAIL = bytes(2 * RATE * 60 // 1000)  # 60 ms of silence, so that no decoder can cut the last sound

def run(cmd, data=None):
    r = subprocess.run(cmd, input=data, capture_output=True)
    if r.returncode: raise RuntimeError(" ".join(cmd) + r.stderr.decode("utf-8", "replace")[-500:])
    return r.stdout

def pcm(path):  # only the sound: the MP3 files also carry a cover picture
    return run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"])

def stats(raw):
    a = array.array("h", raw); step = a[::4]
    return len(a) / RATE, 10 * math.log10(sum(x * x for x in step) / max(len(step), 1) + 1)
