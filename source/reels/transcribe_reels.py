"""Word-timed transcripts of the downloaded reels (faster-whisper large-v3, words with start/end).

Runs inside the server's container, which has faster-whisper and CUDA:
    apptainer exec --nv --bind /mnt/storage/hf-cache:/hf:ro --bind RAW:/raw:ro --bind OUT:/out --bind source/reels:/code:ro \
        server/container/polylang.sif python3 /code/transcribe_reels.py /raw /out
Writes OUT/<id>.json = {"lang": Whisper's language name, "words": [[start, end, text], ...]}; skips ones already done.
"""
import json, os, sys
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import _LANGUAGE_CODES  # noqa: F401  (codes are checked against this list)

NAMES = {"zh": "chinese", "yue": "cantonese", "en": "english", "es": "spanish", "fr": "french", "de": "german",
         "pt": "portuguese", "it": "italian", "tl": "tagalog", "vi": "vietnamese", "ja": "japanese", "tr": "turkish",
         "he": "hebrew", "fa": "persian", "ar": "arabic", "ko": "korean", "ru": "russian", "th": "thai", "ms": "malay"}
raw, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok = True)
model = WhisperModel("large-v3", device = os.environ.get("REELS_DEVICE", "cuda"), compute_type = os.environ.get("REELS_COMPUTE", "int8_float16"), download_root = os.environ.get("HF_HOME", "/hf") + "/hub")

for name in sorted(os.listdir(raw)):
    if not name.endswith(".mp4"):
        continue
    reel_id = name[:-4]
    target = os.path.join(out, reel_id + ".json")
    if os.path.exists(target):
        continue
    try:
        segments, info = model.transcribe(os.path.join(raw, name), word_timestamps = True, beam_size = 5,
                                          condition_on_previous_text = False)
        words = [[round(w.start, 2), round(w.end, 2), w.word] for s in segments for w in (s.words or [])]
    except Exception as error:
        print(reel_id, "failed:", str(error)[:200], flush = True)
        continue
    json.dump({"lang": NAMES.get(info.language, info.language), "words": words},
              open(target, "w", encoding = "utf-8"), ensure_ascii = False)
    print(reel_id, info.language, len(words), "words", flush = True)
