"""Free acting-voice test. Runs on a GitHub machine (this workspace cannot download the model).
Model: Chatterbox by Resemble AI, MIT licence, open weights, no account and no payment.
Makes the same five lines in several settings so Julien can compare by ear."""
import sys, time, torch, numpy as np, soundfile as sf
out = sys.argv[1]
LINES = [
 ("scared",  "Adam? He's supposed to be in Chicago.",                              "[gasp] Adam? He's... he's supposed to be in Chicago."),
 ("shaken",  "How... how do you know that?",                                        "How... [gasp] how do you know that?"),
 ("urgent",  "Listen to me. Whatever he says, don't get in the car. Please, Nora.", "Listen to me. Whatever he says, don't get in the car. Please, Nora."),
 ("in love", "You came all this way just to see me? Oh, I missed you so much.",     "You came all this way just to see me? [laugh] Oh, I missed you so much."),
 ("sad",     "I waited all night. You never called.",                               "[sigh] I waited all night. You never called."),
]
REF = "series/voices/nora_ref.wav"
def join(parts, sr):
    gap = np.zeros(int(sr * 0.7), np.float32); o = []
    for p in parts: o += [p, gap]
    return np.concatenate(o)
def run(name, gen, sr, col):
    t = time.time(); parts = []
    for L in LINES:
        torch.manual_seed(7); w = gen(L[col]); w = w.squeeze().cpu().numpy().astype(np.float32); parts.append(w / (np.abs(w).max() + 1e-9) * 0.8)
    sf.write(f"{out}/{name}.wav", join(parts, sr), sr); print(name, "done in", round(time.time() - t), "s", flush=True)
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device="cpu")
run("A_normal",      lambda x: m.generate(x, audio_prompt_path=REF, exaggeration=0.5, cfg_weight=0.5), m.sr, 1)
run("B_more_feeling", lambda x: m.generate(x, audio_prompt_path=REF, exaggeration=0.8, cfg_weight=0.35), m.sr, 1)
run("C_strong",      lambda x: m.generate(x, audio_prompt_path=REF, exaggeration=1.1, cfg_weight=0.3), m.sr, 1)
del m
try:
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    mt = ChatterboxTurboTTS.from_pretrained(device="cpu")
    run("D_turbo_with_sounds", lambda x: mt.generate(x, audio_prompt_path=REF), mt.sr, 2)
except Exception as e:
    print("turbo failed:", repr(e), flush=True)
