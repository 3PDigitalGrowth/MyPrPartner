#!/usr/bin/env python3
"""Make an article hero image on the Higgsfield plan and save it as a JPEG.

usage: hero.py "<prompt>" public/images/articles/<slug>.jpg

Goes through the hf-image proxy in the hermes container (pm2 `hf-image`,
G.Ads-Agent tools/hf_image), the same route the SEO agent uses, so it spends
plan credits, not API money. Saves 1344x752 like the other article heroes.
"""
import io
import urllib.error
import json
import os
import sys
import urllib.request
from pathlib import Path

from PIL import Image


def token() -> str:
    for f in ("/opt/data/.env", "/opt/data/.hermes/.env"):
        try:
            for line in Path(f).read_text().splitlines():
                if line.startswith("HF_IMAGE_PROXY_TOKEN="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
        except OSError:
            pass
    return os.environ.get("HF_IMAGE_PROXY_TOKEN", "")


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    prompt, out = sys.argv[1], Path(sys.argv[2])
    body = json.dumps({"prompt": prompt, "aspect_ratio": "16:9", "resolution": "1k", "quality": "medium",
                       "tag": f"mpp-article-{out.stem}"}).encode()
    req = urllib.request.Request("http://127.0.0.1:4007/hf-image/generate", data=body, method="POST",
                                 headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=660) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        print(f"image service error {exc.code}: {exc.read()[:400]!r}")
        return 1
    if not data.get("ok") or not data.get("url"):
        print(f"image service gave no image: {str(data)[:400]}")
        return 1
    with urllib.request.urlopen(data["url"], timeout=120) as resp:
        im = Image.open(io.BytesIO(resp.read())).convert("RGB")
    w, h = 1344, 752
    scale = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    left, top = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((left, top, left + w, top + h))
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, "JPEG", quality=84, optimize=True, progressive=True)
    print(f"saved {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
