"""Build the Reels page data: each reel's cards placed on its timeline, plus what was said between them.

    cd source && python3 reels/build_reels.py BUILT_HTML OUT_FOLDER
Reads the built app (for PHRASES and TOPIC_VIDEO), reels/words/<id>.json (word-timed transcripts from
transcribe_reels.py) and reels/line_en.json (English for transcript lines, from translate_lines.py).
Writes OUT_FOLDER/data.json and copies reels/page.html to OUT_FOLDER/index.html.
"""
import json, os, re, shutil, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from romanize import jyutping, pinyin, convert, TS_C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
built, out = sys.argv[1], sys.argv[2]
html = open(built, encoding = "utf-8").read()
start = html.index("const PHRASES = ") + len("const PHRASES = ")
PHRASES = json.loads(html[start:html.index(";\n", start)])
video_at = html.index("TOPIC_VIDEO = {")
TOPIC_VIDEO = dict(re.findall(r'"([^"]+)":\s*"([^"]+)"', html[video_at:html.index("}", video_at)]))
icon_at = html.index('"Goodbyes": "wave"')
icon_block = html[html.rindex("{", 0, icon_at):html.index("}", icon_at)]
TOPIC_ICON = dict(re.findall(r'"([^"]+)":\s*"([a-z-]+)"', icon_block))


# same share-link slugs as the app (#p=...), and the app's line icons
SLUG, taken = {}, set()
for i, p in enumerate(PHRASES):
    base = re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", re.sub(r"['’]", "", p["en"].lower())))[:60] or "phrase"
    slug, n = base, 2
    while slug in taken:
        slug = f"{base}-{n}"; n += 1
    taken.add(slug); SLUG[i] = slug
icons_at = html.index("const ICON_PATHS = {")
ICONS = dict(re.findall(r'^\s*"?([a-zA-Z0-9_-]+)"?:\s*"([^"]+)",?$', html[icons_at:html.index("};", icons_at)], re.M))
ICONS.update(re.findall(r'ICON_PATHS\.([a-zA-Z0-9_]+) = "([^"]+)";', html))
CJK = re.compile(r"[㐀-鿿]")
LATIN = re.compile(r"[a-z0-9']+")


def units(text):
    """Comparable pieces of a text: one per Chinese character (simplified), one per Latin word."""
    text = convert(text.lower(), TS_C, {})
    found = []
    for m in re.finditer(r"[㐀-鿿]|[a-z0-9']+", text):
        found.append(m.group(0))
    return found


def transcript_units(words):
    """Units of a word-timed transcript, each with the time it was said."""
    seq = []
    for t0, t1, text in words:
        parts = units(text)
        for i, u in enumerate(parts):
            a = t0 + (t1 - t0) * i / max(len(parts), 1)
            b = t0 + (t1 - t0) * (i + 1) / max(len(parts), 1)
            seq.append((u, a, b))
    return seq


def local_align(card, seq, lo):
    """Smith-Waterman of card units against transcript units from index lo. Returns (score, matches[(ci, si)])."""
    n, m = len(card), len(seq) - lo
    if not n or m <= 0:
        return 0, []
    H = [[0] * (m + 1) for _ in range(n + 1)]
    best, at = 0, None
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = 2 if card[i - 1] == seq[lo + j - 1][0] else -1
            h = max(0, H[i - 1][j - 1] + s, H[i - 1][j] - 1, H[i][j - 1] - 1)
            H[i][j] = h
            if h > best:
                best, at = h, (i, j)
    matches = []
    i, j = at if at else (0, 0)
    while i > 0 and j > 0 and H[i][j] > 0:
        s = 2 if card[i - 1] == seq[lo + j - 1][0] else -1
        if H[i][j] == H[i - 1][j - 1] + s:
            if s > 0:
                matches.append((i - 1, lo + j - 1))
            i, j = i - 1, j - 1
        elif H[i][j] == H[i - 1][j] - 1:
            i -= 1
        else:
            j -= 1
    return best, matches[::-1]


# Whisper's language names -> the phrase field holding that language's line
HEARD_FIELD = {"english": "en", "spanish": "es", "french": "fr", "german": "de", "portuguese": "pt", "italian": "it",
               "tagalog": "tl", "vietnamese": "vi", "japanese": "ja", "turkish": "tr", "hebrew": "he", "persian": "fa",
               "arabic": "apc", "cantonese": "yue", "chinese": "cmn"}


def card_tokens(p, lang):
    """The card's line in one language as a token list (plain-string lines become one token)."""
    if lang == "en":
        return []
    line = p.get(lang)
    if isinstance(line, dict):
        return [{"hz": line.get("t", ""), "rom": line.get("r", "")}]
    return line or []


def place_card(p, seq, after, heard):
    """Best place in the transcript for card p: (quality, t0, t1, lang, chunk times or None, next index)."""
    langs = ["yue", "cmn"]
    field = HEARD_FIELD.get(heard)
    if field and field not in langs:
        langs.append(field)
    if heard == "arabic":
        langs += ["arz", "ar"]
    options = []
    for lang in langs:
        card, owner = [], []
        tokens = card_tokens(p, lang)
        for k, tok in enumerate(tokens):
            for u in units(tok["hz"]):
                card.append(u); owner.append(k)
        if card:
            options.append((lang, card, owner, len(tokens)))
    en = units(p["en"])
    if en:
        options.append(("en", en, None, 0))
    best = None
    for lang, card, owner, count in options:
        chinese = lang in ("yue", "cmn")
        for lo in ([after, 0] if after else [0]):
            score, matches = local_align(card, seq, lo)
            if not matches:
                continue
            quality = score / (2 * len(card))
            need = 0.55 if chinese else 0.6
            if quality < need or (not chinese and len(matches) < min(2, len(card))):
                continue
            if len(card) == 1 and chinese and len(seq) > 40:
                quality *= 0.9  # one character can turn up anywhere: trust it a little less
            if lo == 0 and after:
                quality -= 0.15  # prefer keeping the reel's order
            t0, t1 = seq[matches[0][1]][1], seq[matches[-1][1]][2]
            chunks = None
            if owner:
                chunks = [[None, None] for _ in range(count)]
                for ci, si in matches:
                    k = owner[ci]
                    a, b = seq[si][1], seq[si][2]
                    chunks[k][0] = a if chunks[k][0] is None else min(chunks[k][0], a)
                    chunks[k][1] = b if chunks[k][1] is None else max(chunks[k][1], b)
            if not best or quality > best[0]:
                best = (quality, t0, t1, lang, chunks, matches[-1][1] + 1)
    return best


def fill_chunks(chunks, t0, t1, count):
    """Give every token a time span: unmatched ones share the gaps around the matched ones."""
    if not chunks:
        step = (t1 - t0) / max(count, 1)
        return [[round(t0 + step * k, 2), round(t0 + step * (k + 1), 2)] for k in range(count)]
    k = 0
    while k < len(chunks):
        if chunks[k][0] is not None:
            k += 1
            continue
        e = k
        while e < len(chunks) and chunks[e][0] is None:
            e += 1
        a = chunks[k - 1][1] if k > 0 else t0
        b = chunks[e][0] if e < len(chunks) else t1
        if b < a:
            b = a
        step = (b - a) / (e - k)
        for x in range(k, e):
            chunks[x] = [a + step * (x - k), a + step * (x - k + 1)]
        k = e
    return [[round(a, 2), round(b, 2)] for a, b in chunks]


def transcript_lines(words, lang):
    """Group timed words into short lines (break at punctuation, pauses or length)."""
    lines, cur = [], []
    def flush():
        if cur:
            text = "".join(w[2] for w in cur).strip()
            if re.search(r"[\w㐀-鿿]", text):
                lines.append({"t0": cur[0][0], "t1": cur[-1][1], "text": text, "words": [list(w) for w in cur]})
        cur.clear()
    for w in words:
        if cur and (w[0] - cur[-1][1] > 0.8 or len("".join(x[2] for x in cur)) > 26):
            flush()
        cur.append(w)
        if re.search(r"[，。？！,.?!；;]\s*$", w[2]):
            flush()
    flush()
    for line in lines:
        line["words"] = [[round(a, 2), round(b, 2), t, rom_of(t, lang)] for a, b, t in line["words"]]
    return lines


def rom_of(text, lang):
    han = "".join(CJK.findall(text))
    if not han:
        return ""
    return (jyutping(han) if lang == "yue" else pinyin(han)) or ""


# hand timings (from on-screen captions) for reels in a language the matcher can't hear: {reel: {english: [t0, t1]}}
# a third item names the language spoken there ([t0, t1, "es"]) and makes the hand timing win over the matcher
cue_times = json.load(open(os.path.join(HERE, "cue_times.json"), encoding = "utf-8")) if os.path.exists(os.path.join(HERE, "cue_times.json")) else {}
line_en = json.load(open(os.path.join(HERE, "line_en.json"), encoding = "utf-8")) if os.path.exists(os.path.join(HERE, "line_en.json")) else {}
by_topic = {}
for idx, p in enumerate(PHRASES):
    by_topic.setdefault(p["cat"], []).append(idx)

reels, used = [], set()
for topic, link in TOPIC_VIDEO.items():
    reel_id = link.rstrip("/").split("/")[-1]
    cards = by_topic.get(topic, [])
    words_file = os.path.join(HERE, "words", reel_id + ".json")
    if not cards or not os.path.exists(words_file):
        continue
    heard = json.load(open(words_file, encoding = "utf-8"))
    words = [w for w in heard["words"] if w[2].strip()]
    yue_cards = sum(1 for i in cards if PHRASES[i].get("yue"))
    seq = transcript_units(words)
    cues, after = [], 0
    for i in cards:
        p = PHRASES[i]
        if len(cue_times.get(reel_id, {}).get(p["en"], [])) > 2:
            continue
        spot = place_card(p, seq, after, heard.get("lang"))
        if not spot:
            continue
        quality, t0, t1, said, chunks, nxt = spot
        after = nxt
        t1 = max(t1, t0 + 0.6)
        cue = {"p": i, "t0": round(t0, 2), "t1": round(t1, 2), "q": round(quality, 2), "lang": said}
        if said == "en":
            # English heard: the words themselves, timed, make the line
            cue["words"] = [[round(a, 2), round(b, 2), w.strip()] for a, b, w in words if a >= t0 - 0.05 and b <= t1 + 0.05]
        else:
            count = len(card_tokens(p, said))
            cue["chunks"] = fill_chunks(chunks if chunks and len(chunks) == count else None, t0, t1, count)
        cues.append(cue)
    placed = {c["p"] for c in cues}
    for i in cards:
        t = cue_times.get(reel_id, {}).get(PHRASES[i]["en"])
        if t and i not in placed:
            said = t[2] if len(t) > 2 else "yue"
            count = len(card_tokens(PHRASES[i], said))
            cues.append({"p": i, "t0": t[0], "t1": t[1], "q": 1.0, "lang": said, "chunks": fill_chunks(None, t[0], t[1], count)})
    cues.sort(key = lambda c: c["t0"])
    # the reel's Chinese: what Whisper heard, else whichever line matched more often, else Cantonese
    votes = [c["lang"] for c in cues if c["lang"] in ("yue", "cmn")]
    if heard.get("lang") == "cantonese":
        lang = "yue"
    elif heard.get("lang") == "chinese" and votes:
        lang = "yue" if votes.count("yue") > votes.count("cmn") else "cmn"
    elif heard.get("lang") == "chinese":
        lang = "cmn"
    elif votes:
        lang = "cmn" if votes.count("cmn") > votes.count("yue") else "yue"
    else:
        lang = "yue"
    lines = transcript_lines(words, lang)
    for line in lines:
        line["en"] = line_en.get(line["text"], "")
    for i in cards:
        used.add(i)
    reels.append({"id": reel_id, "topic": topic, "link": link, "icon": TOPIC_ICON.get(topic, ""), "lang": lang,
                  "heard": heard.get("lang"), "cards": cards, "cues": cues, "lines": lines})

KEEP = ("cat", "en", "gloss", "yue", "cmn", "tsn", "es", "fr", "de", "pt", "it", "tl", "vi", "ja", "tr", "he", "fa", "apc", "arz", "ar", "tip")
phrases = {i: {**{k: PHRASES[i][k] for k in KEEP if k in PHRASES[i]}, "slug": SLUG[i]} for i in sorted(used)}
icons = {r["icon"]: ICONS[r["icon"]] for r in reels if r["icon"] in ICONS}
os.makedirs(out, exist_ok = True)
reels.reverse()  # newest reels first
json.dump({"reels": reels, "phrases": phrases, "icons": icons}, open(os.path.join(out, "data.json"), "w", encoding = "utf-8"),
          ensure_ascii = False, separators = (",", ":"))
shutil.copy(os.path.join(HERE, "page.html"), os.path.join(out, "index.html"))
placed = sum(len(r["cues"]) for r in reels)
print(f"reels: {len(reels)}  cards placed on the timeline: {placed} of {sum(len(r['cards']) for r in reels)}")
