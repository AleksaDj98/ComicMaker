"""OPCIONI API BACKEND za generisanje kadrova (ŠABLON, nije testiran bez API ključa).

    python generate_images.py panels.json [--config comic.config.json] [--only T02-K1 T03-K1] [--limit 10] [--dry-run] [--yes]

Čita prompte iz panels.json (isti kao build_prompts.py), preskače kadrove koji već postoje u kadrovi/,
i za svaki poziva API. Bez `--yes` samo ispiše plan i broj poziva (nema troška).

comic.config.json:
{
  "image_source": "api",
  "api": {"provider": "openai", "model": "gpt-image-1", "env_key": "OPENAI_API_KEY",
          "quality": "high", "sizes": {"w": "1536x1024", "p": "1024x1536", "x": "1536x1024"}}
}
Ključ se čita ISKLJUČIVO iz env varijable. Model i veličine proveri u dokumentaciji provajdera pre prvog poziva
(nazivi i dozvoljene veličine se menjaju). Poziv se naplaćuje; skripta nikad automatski ne ponavlja neuspeh.
Podržan provajder: openai (images/generations, a sa referencama images/edits). Dodaj nove u PROVIDERS.
"""
import base64, json, mimetypes, os, sys, urllib.request, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
import re
from build_prompts import build


def norm(n):
    n = os.path.splitext(n)[0].lower().replace(" ", "-")
    return re.sub(r"(?<=[tk])0+(?=\d)", "", n)


def _post_json(url, key, payload):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def _post_multipart(url, key, fields, files):
    b = uuid.uuid4().hex
    body = b""
    for k, v in fields.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for name, path in files:
        ct = mimetypes.guess_type(path)[0] or "application/octet-stream"
        body += (f'--{b}\r\nContent-Disposition: form-data; name="{name}"; filename="{os.path.basename(path)}"\r\n'
                 f'Content-Type: {ct}\r\n\r\n').encode() + open(path, "rb").read() + b"\r\n"
    body += f"--{b}--\r\n".encode()
    req = urllib.request.Request(url, body, {"Authorization": f"Bearer {key}", "Content-Type": f"multipart/form-data; boundary={b}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def openai(prompt, refs, size, key, api):
    model = api.get("model", "gpt-image-1")
    if refs:
        data = _post_multipart("https://api.openai.com/v1/images/edits", key,
                               {"model": model, "prompt": prompt, "size": size, "quality": api.get("quality", "high")},
                               [("image[]", r) for r in refs])
    else:
        data = _post_json("https://api.openai.com/v1/images/generations", key,
                          {"model": model, "prompt": prompt, "size": size, "quality": api.get("quality", "high"), "n": 1})
    return base64.b64decode(data["data"][0]["b64_json"])


PROVIDERS = {"openai": openai}


def main():
    argv = sys.argv[1:]
    cfg = json.load(open(argv[0], encoding="utf-8-sig"))
    cpath = argv[argv.index("--config") + 1] if "--config" in argv else "comic.config.json"
    conf = json.load(open(cpath, encoding="utf-8-sig")) if os.path.exists(cpath) else {}
    api = conf.get("api", {})
    only = argv[argv.index("--only") + 1:] if "--only" in argv else None
    if only:
        only = [a for a in only if not a.startswith("--")]
    limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else None
    sizes = api.get("sizes", {"w": "1536x1024", "p": "1024x1536", "x": "1536x1024"})
    out_dir = "kadrovi"
    os.makedirs(out_dir, exist_ok=True)
    existing = {norm(f) for f in os.listdir(out_dir)}
    todo = [p for p in cfg["panels"] if norm(p["id"]) not in existing and p["id"] not in cfg.get("done", [])
            and (not only or p["id"] in only)]
    if limit:
        todo = todo[:limit]
    print(f"Za generisanje: {len(todo)} kadrova (provajder: {api.get('provider', '?')}, model: {api.get('model', '?')}).")
    if "--dry-run" in argv or "--yes" not in argv:
        for p in todo:
            print(" -", p["id"], sizes.get(p["ratio"]))
        print("Nema poziva (dodaj --yes da pokreneš; svaki poziv se naplaćuje).")
        return
    key = os.environ.get(api.get("env_key", "OPENAI_API_KEY"))
    if not key:
        sys.exit(f"Nema env varijable {api.get('env_key', 'OPENAI_API_KEY')}.")
    fn = PROVIDERS[api.get("provider", "openai")]
    for p in todo:
        refs, prompt = build(p, cfg)
        refs = [r for r in refs if os.path.exists(r)]
        try:
            png = fn(prompt, refs, sizes.get(p["ratio"], "1536x1024"), key, api)
        except Exception as e:                      # bez automatskog ponavljanja (trošak)
            print("GREŠKA", p["id"], e); continue
        path = os.path.join(out_dir, p["id"] + ".png")
        open(path, "wb").write(png)
        print("OK", p["id"], "->", path)


if __name__ == "__main__":
    main()
