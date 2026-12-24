"""Writes down what a recording says, with the time of each word. Two models that do not know the expected text."""
import json, os, subprocess, sys
import numpy as np
name, url = sys.argv[1:3]
if os.path.exists(url): os.replace(url, "in.mp3")
else: subprocess.run(["curl", "-sS", "--fail", "--retry", "5", "-A", "Mozilla/5.0", "-o", "in.mp3", url], check=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "in.mp3", "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
sound = np.frombuffer(raw, np.float32)
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(sound, language="ar", beam_size=5, word_timestamps=True, condition_on_previous_text=False, vad_filter=True)
words = [[round(w.start, 2), round(w.end, 2), w.word.strip(), round(w.probability, 2)] for s in segs for w in s.words]
json.dump({"seconds": len(sound) / 16000, "whisper": words}, open(name + ".json", "w"), ensure_ascii=False)
print("whisper", len(words), flush=True)
del m
import torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M = "jonatasgrosman/wav2vec2-large-xlsr-53-arabic"
p, w = Wav2Vec2Processor.from_pretrained(M), Wav2Vec2ForCTC.from_pretrained(M).eval()
ctc, step, pad = [], 20 * 16000, 2 * 16000
for a in range(0, len(sound), step):
    lo = max(0, a - pad); x = sound[lo:a + step + pad]
    if len(x) < 1600: break
    with torch.no_grad(): ids = w(p(x, sampling_rate=16000, return_tensors="pt").input_values).logits.argmax(-1)
    for o in p.decode(ids[0], output_word_offsets=True).word_offsets:
        t = lo / 16000 + o["start_offset"] * 0.02
        if a / 16000 <= t < (a + step) / 16000: ctc.append([round(t, 2), round(lo / 16000 + o["end_offset"] * 0.02, 2), o["word"]])
json.dump({"seconds": len(sound) / 16000, "whisper": words, "ctc": ctc}, open(name + ".json", "w"), ensure_ascii=False)
print("ctc", len(ctc))
