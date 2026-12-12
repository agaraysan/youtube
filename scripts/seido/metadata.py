#!/usr/bin/env python3
"""seido/<id>.json から、投稿用のタイトル・説明文・タグ（.txt）とサムネ（_thumb.png）を作る。
使い方: metadata.py seido/<id>.json 出力フォルダー
章の時刻は render_seido.py が出す <id>.chapters.json（同じ出力フォルダー）を使う。"""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import render_seido as R  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

YELLOW = (255, 210, 63)


def ts(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"


def description(ep, chapters):
    lines = []
    first = ep["scenes"][0].get("say", [])
    if first:
        lines.append("".join(R.V.shown(s) for s in first[:3]))
        lines.append("")
    if len(chapters) >= 2:
        lines.append("▼目次")
        lines.append("0:00 はじめに")
        for t, title in chapters:
            lines.append(f"{ts(t)} {title}")
        lines.append("")
    lines.append("▼出典（数字はすべて公的な資料などで確認しています）")
    for s in ep["sources"].values():
        lines.append(f"・{s['label']}")
        lines.append(f"  {s['url']}")
    lines.append("")
    if R.photo_path(ep, "t") or R.photo_path(ep, "s"):
        lines.append("※映像の中の写真は、AIで作ったイメージです（実際の場所や人物ではありません）。")
        lines.append("")
    lines.append("このチャンネルでは、AIで世界中の制度を調べてくらべ、日本の制度の穴を指摘していきます。")
    lines.append("特定の人や国を責めるのではなく、制度の作りそのものを問うチャンネルです。")
    lines.append("内容のまちがいに気づいたら、コメントで教えてください。確認して訂正します。")
    lines.append("")
    tags = ep["meta"].get("tags", [])
    lines.append(" ".join("#" + t for t in tags[:3] if t != "shorts"))
    return "\n".join(lines)


def thumb(ep, out):
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), R.INK + (255,))
    ph = R.photo_path(ep, "t")
    if ph:  # 写真を敷き、文字の出る左側を暗くする
        im = R._photo_cover(str(ph), W, H, 1.0).convert("RGBA")
        import numpy as np
        a = np.linspace(0.86, 0.30, W, dtype=np.float32)[None, :].repeat(H, 0)
        dark = Image.new("RGBA", (W, H), (10, 16, 30, 255))
        dark.putalpha(Image.fromarray((a * 255).astype(np.uint8), "L"))
        im.alpha_composite(dark)
    d = ImageDraw.Draw(im)
    d.rectangle((0, H - 16, W, H), fill=R.RED)
    ctx = R.Ctx(im, 99)
    d.ellipse((48, 44, 72, 68), fill=R.RED)
    ctx.text(86, 56, R.CHANNEL, 30, (220, 226, 236), "bold", "lm")
    lines = ep["thumb"]["lines"]
    y = 130
    for i, ln in enumerate(lines):
        size = R.fit(ln, 150 if i == 0 else 128, "black", W - 100, 60)
        sp = R.text_sprite(ln, size, R.WHITE, "black", YELLOW)
        ctx.paste(sp, 50, y)
        y += sp.height + 34
    flags = ep["thumb"].get("flags", [])
    x = W - 50
    for c in reversed(flags):
        x -= R.flag_sprite(c, 72).width
        ctx.flag(c, x, H - 60, 72, "lb")
        x -= 18
    im.convert("RGB").save(out, quality=92)


def main():
    spec = pathlib.Path(sys.argv[1])
    outdir = pathlib.Path(sys.argv[2])
    ep = json.loads(spec.read_text(encoding="utf-8"))
    chf = outdir / f"{ep['id']}.chapters.json"
    chapters = json.loads(chf.read_text()) if chf.exists() else []
    vertical = ep["size"][0] < ep["size"][1]
    photo = bool(R.photo_path(ep, "s" if vertical else "t") or (not vertical and R.photo_path(ep, "c1")))
    form = "ショート（縦長）" if vertical else "通常の動画（横長）"
    if not vertical:
        form += f"\nサムネイル：{ep['id']}_thumb.jpg"
    txt = (f"タイトル：\n{ep['meta']['title']}\n\n説明文：\n{description(ep, chapters)}\n\n"
           f"タグ：\n{', '.join(ep['meta'].get('tags', []))}\n\n形式：{form}\n"
           + ("アップロード時の設定：「改変または合成されたコンテンツ」は「はい」（AIで作った実写風のイメージ写真を使っているため）\n" if photo
              else "アップロード時の設定：「改変または合成されたコンテンツ」は「いいえ」（図表とAIの読み上げ音声のみで、実在の人物や出来事に見える合成映像はないため）\n"))
    (outdir / f"{ep['id']}.txt").write_text(txt, encoding="utf-8")
    if ep.get("thumb"):
        thumb(ep, outdir / f"{ep['id']}_thumb.jpg")
    print("wrote", ep["id"])


if __name__ == "__main__":
    main()
