"""English for the non-English lines heard in each reel (HY-MT on the local Ollama), cached in reels/line_en.json.

    cd source && python3 reels/translate_lines.py BUILT_HTML
Uses the same line split as build_reels.py, with the 4 lines before as context. Only new lines are translated.
"""
import json, os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "line_en.json")
OLLAMA = os.environ.get("POLYLANG_OLLAMA", "http://127.0.0.1:11434")
MODEL = os.environ.get("POLYLANG_MT", "hy-mt1.5:1.8b")
OPTIONS = {"top_k": 20, "top_p": 0.6, "repeat_penalty": 1.05, "temperature": 0.7, "num_ctx": 2048}

# reuse build_reels.py to get the lines, into a scratch folder
scratch = os.path.join(os.environ.get("TMPDIR", "/tmp"), "reels-lines")
subprocess.run([sys.executable, os.path.join(HERE, "build_reels.py"), sys.argv[1], scratch], check = True)
data = json.load(open(os.path.join(scratch, "data.json"), encoding = "utf-8"))
cache = json.load(open(CACHE, encoding = "utf-8")) if os.path.exists(CACHE) else {}


def ask(prompt):
    body = json.dumps({"model": MODEL, "stream": False, "keep_alive": "10m", "options": OPTIONS,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request(OLLAMA + "/api/chat", body, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(request, timeout = 120))["message"]["content"].strip()


HAN = re.compile("[\u3400-\u9fff]")
done = 0
for reel in data["reels"]:
    texts = [line["text"] for line in reel["lines"]]
    for k, text in enumerate(texts):
        chinese = HAN.search(text)
        if text in cache or (not chinese and reel["heard"] == "english") or not re.search(r"\w", text):
            continue
        earlier = texts[max(0, k - 4):k]
        if chinese:
            prompt = (("\n".join(earlier) + "\n参考上面的信息，把下面的文本翻译成英语，注意不需要翻译上文，也不要额外解释：\n" + text)
                      if earlier else "将以下文本翻译为英语，注意只需要输出翻译后的结果，不要额外解释：\n\n" + text)
        else:
            prompt = "Translate the following segment into English, without additional explanation.\n\n" + text
        try:
            cache[text] = ask(prompt)
        except Exception as error:
            print("failed:", text, error)
            continue
        done += 1
        if done % 50 == 0:
            json.dump(cache, open(CACHE, "w", encoding = "utf-8"), ensure_ascii = False, indent = 0)
            print(done, "lines", flush = True)
json.dump(cache, open(CACHE, "w", encoding = "utf-8"), ensure_ascii = False, indent = 0)
print("translated", done, "new lines; cache", len(cache))
