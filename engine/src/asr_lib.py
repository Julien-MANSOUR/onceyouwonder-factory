"""Speech recognition helper (sherpa-onnx + NeMo Parakeet TDT 0.6b v2) returning words with start times."""
import numpy as np
from scipy import signal

def load(model_dir, threads=2):
    import sherpa_onnx
    return sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=f"{model_dir}/encoder.int8.onnx", decoder=f"{model_dir}/decoder.int8.onnx",
        joiner=f"{model_dir}/joiner.int8.onnx", tokens=f"{model_dir}/tokens.txt",
        num_threads=threads, sample_rate=16000, feature_dim=80,
        decoding_method="greedy_search", model_type="nemo_transducer")

def transcribe(rec, x, sr):
    """Returns (text, [(word, start_s)])."""
    if sr != 16000:
        x = signal.resample_poly(x, 16000, sr)
    st = rec.create_stream()
    st.accept_waveform(16000, np.asarray(x, dtype=np.float32))
    rec.decode_stream(st)
    r = st.result
    words, cur, t0 = [], "", None
    for tok, ts in zip(r.tokens, r.timestamps):
        if tok.startswith(" ") or tok.startswith("▁") or cur == "":
            if cur.strip():
                words.append((cur.strip(), t0))
            cur, t0 = tok.replace("▁", " "), ts
        else:
            cur += tok
    if cur.strip():
        words.append((cur.strip(), t0))
    return r.text, words
