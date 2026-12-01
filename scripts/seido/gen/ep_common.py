import json, os

RED = [196, 22, 48]
BLUE = [44, 92, 140]
GREY = [150, 156, 166]
OUT = "/home/claude/youtube/seido"

CLOSE = "このチャンネルでは、AIで世界中の制度を調べてくらべ、日本の制度の穴を指摘していきます。チャンネル登録も、よろしくお願いします。"


def save(ep):
    with open(os.path.join(OUT, ep["id"] + ".json"), "w", encoding="utf-8") as f:
        json.dump(ep, f, ensure_ascii=False, indent=1)
    n = sum(len(s.get("say", [])) for s in ep["scenes"])
    chars = sum(len(x.split("|")[-1]) for s in ep["scenes"] for x in s.get("say", []))
    print(ep["id"], len(ep["scenes"]), "scenes", n, "sentences", chars, "chars", f"~{chars / 5.1 / 60:.1f}min")


def main_ep(id, topic, bgm, sources, title, tags, thumb_lines, thumb_flags, scenes):
    return {"id": id, "size": [1920, 1080], "topic": topic, "bgm_track": bgm, "bgm_volume": 0.17, "voice": "nova",
            "sources": sources, "meta": {"title": title, "tags": tags + ["おかしい", "日本と世界", "制度くらべ"]},
            "thumb": {"lines": thumb_lines, "flags": thumb_flags}, "scenes": scenes}


def short_ep(id, short_title, bgm, sources, title, tags, scenes):
    return {"id": id, "size": [1080, 1920], "short_title": short_title, "bgm_track": bgm, "bgm_volume": 0.15,
            "voice": "nova", "sources": sources, "meta": {"title": title, "tags": tags + ["shorts"]}, "scenes": scenes}
