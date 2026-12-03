"""Makes the acted voice lines of one part with the free Chatterbox Turbo model (MIT). Runs on a GitHub machine.
usage: python make_lines.py series/307/ep2/acting.json out   -> out/<id>_t1.wav, _t2.wav, _t3.wav (three takes per line)"""
import sys, json, torch, numpy as np, soundfile as sf
from chatterbox.tts_turbo import ChatterboxTurboTTS
S = json.load(open(sys.argv[1])); out = sys.argv[2]
m = ChatterboxTurboTTS.from_pretrained(device="cpu")
for L in S["lines"]:
    for take, seed in enumerate((7, 21, 99), 1):
        torch.manual_seed(seed)
        w = m.generate(L["say"], audio_prompt_path=f"series/voices/{L['ref']}.wav").squeeze().cpu().numpy().astype(np.float32)
        sf.write(f"{out}/{L['id']}_t{take}.wav", w / (np.abs(w).max() + 1e-9) * 0.8, m.sr); print(L["id"], take, round(len(w) / m.sr, 2), "s", flush=True)
