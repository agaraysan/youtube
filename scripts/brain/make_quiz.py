#!/usr/bin/env python3
"""3択クイズの台本（brain/episodes/*.json）を、問題の一覧から作る。
使い方: make_quiz.py <データのファイル> [<episode_id> ...]
データのファイルは Python で、EPISODES = {id: {...}} を持つ（例: scripts/brain/quiz_1211.py）。

1本のデータ:
  title, sub, intro（声）, style, kind（"read"=漢字の読み / "fill"=□うめ / "trivia"=雑学）, think（考える秒数）
  qs: 問題のリスト。各問題は dict:
    big（大きく見せる文字）, opts（3つ）, ok（正解の番号 0〜2）, note（字幕の説明）
    read:   ruby（読み）
    fill:   ans（□をうめた全文）, hl（□に入る字）, ruby（全文の読み）, origin（由来。字幕と声）
    trivia: q（問題文）, vq（問題文の声。省略時は q）
    say（答えの声。省略時は正解の文字）, vx（説明の声。省略時は note）
"""
import importlib.util, json, pathlib, random, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
EP = ROOT / "brain" / "episodes"


def size_for(big):
    n = len(big)
    return 230 if n <= 3 else 190 if n <= 5 else 150


def shuffled(eid, i, q):
    """正解がいつも同じ場所にならないよう、選択肢の順番をまぜる（毎回同じ結果になるよう id で決める）。"""
    rnd = random.Random(f"{eid}:{i}")
    order = list(range(3))
    rnd.shuffle(order)
    return {**q, "opts": [q["opts"][k] for k in order], "ok": order.index(q["ok"])}


GRID = [(5, 9, 15), (5, 10, 15), (6, 10, 18), (6, 11, 18), (6, 12, 20), (7, 12, 20), (7, 13, 22), (7, 13, 22), (7, 14, 25), (8, 14, 25), (8, 15, 30), (8, 15, 30)]
GRID_VOICE = ["この中に、1つだけちがう漢字があります。さがしてみてください。", "どこにちがう漢字があるでしょう。",
              "1つだけ、ちがう漢字がまじっています。", "さあ、見つけられるかな。"]


def build_grid(eid, d):
    """漢字の仲間はずれ探し（brain_kanji_odd と同じ形）。qs: [(base, odd, 字幕), ...]"""
    sc = [{"type": "title", "text": d["title"], "size": 110, "sub": d["sub"], "voice": d["intro"].replace("{n}", str(len(d["qs"])))}]
    for i, (b, o, note) in enumerate(d["qs"], 1):
        r, c, sec = GRID[i - 1]
        base = {"type": "grid", "base": b, "odd": o, "rows": r, "cols": c}
        sc.append({**base, "text": f"第{i}問", "voice": f"第{i}問。" + GRID_VOICE[(i - 1) % 4]})
        sc.append({**base, "text": f"第{i}問", "think": True, "seconds": sec})
        sc.append({**base, "text": f"第{i}問 答え", "reveal": True, "chime": True, "caption": note, "voice": "ここでした。", "pad": 2.4})
    sc.append({"type": "title", "text": "何問わかりましたか？", "size": 100, "sub": "コメントで教えてください",
               "voice": "何問わかりましたか？よかったらコメントで教えてください。毎日の頭の体操に、チャンネル登録もしていただけるとうれしいです。"})
    return {"id": eid, "series": "頭の体操", "style": d["style"], "scenes": sc}


def build(eid, d):
    if d["kind"] == "grid":
        return build_grid(eid, d)
    think = d.get("think", 12 if d["kind"] == "fill" else 10)
    qs = d["qs"]
    sc = [{"type": "title", "text": d["title"], "size": 110 if len(d["title"]) <= 12 else 96,
           "sub": f"{d['sub']} {len(qs)}問", "voice": d["intro"].replace("{n}", str(len(qs)))}]
    for i, q in enumerate(qs, 1):
        q = shuffled(eid, i, q)
        base = {"type": "choice", "options": q["opts"], "correct": q["ok"]}
        if q.get("image"):  # 絵の問題（Codex の絵。assets/generated/<id> のフォルダ）
            base["image"] = "assets/generated/" + q["image"]
        else:
            base.update(big=q["big"], size=q.get("size", size_for(q["big"])))
        ans = q["opts"][q["ok"]]
        kind = q.get("kind", d["kind"])
        if kind == "read":
            base.update(ruby=q["ruby"], q=d.get("q", "この漢字、なんと読む？"))
            vq = f"第{i}問。この漢字は、なんと読むでしょう。"
            say = q.get("say", q["ruby"])
        elif kind == "fill":
            base.update(big_answer=q["ans"], hl=q["hl"], ruby=q["ruby"], q=d.get("q", "□に入る言葉は？"))
            vq = f"第{i}問。" + q.get("vq", d.get("vq", "四角に入る言葉は、どれでしょう。"))
            say = q.get("say", q["ruby"])
        else:
            base.update(q=q["q"])
            v = q.get("vq") or (q["q"][:-1] + "、なんでしょう。" if q["q"].endswith("は？") else q["q"])
            vq = f"第{i}問。" + v.replace("「", "").replace("」", "")
            say = q.get("say", ans)
        vx = q.get("vx", q["note"])
        if q.get("big_answer"):
            base["big_answer"] = q["big_answer"]
        sc.append({**base, "text": f"第{i}問", "voice": vq})
        sc.append({**base, "text": f"第{i}問", "think": True, "seconds": q.get("think", think)})
        sc.append({**base, "text": f"第{i}問 答え", "reveal": True, "chime": True,
                   "voice": f"答えは、{say}{q.get('unit', '')}。{vx}", "pad": 1.4, "caption": q["note"]})
        if q.get("origin"):
            sc.append({**base, "text": f"第{i}問 由来", "reveal": True, "caption": "由来：" + q["origin"],
                       "voice": q.get("vorigin", q["origin"]), "pad": 0.8, "origin_added": True})
    end = d.get("end", "何問わかりましたか？")
    sc.append({"type": "title", "text": end, "size": 100, "sub": "コメントで教えてください",
               "voice": f"{end}コメントで教えてください。毎日の頭の体操に、チャンネル登録もよろしくお願いします。"})
    return {"id": eid, "series": "頭の体操", "style": d["style"], "scenes": sc}


def check(eid, d):
    if d["kind"] == "grid":
        assert len(d["qs"]) == 12
        return
    for i, q in enumerate(d["qs"], 1):
        assert len(q["opts"]) == 3 and 0 <= q["ok"] < 3, (eid, i)
        assert len(set(q["opts"])) == 3, (eid, i, "選択肢が重なっている")
        if q.get("kind", d["kind"]) == "fill":
            assert q["big"].replace("□" * len(q["hl"]), q["hl"]) == q["ans"], (eid, i, q["big"], q["ans"])
            assert q["opts"][q["ok"]] == q["hl"], (eid, i)
        for o in q["opts"]:
            assert len(o) <= 8, (eid, i, "選択肢が長い", o)
        assert len(q["note"]) <= 46, (eid, i, "字幕が長い", q["note"])
        assert len(q.get("q", "")) <= 26, (eid, i, "問題文が長い", q.get("q"))


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("data", sys.argv[1])
    data = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(data)
    want = sys.argv[2:] or list(data.EPISODES)
    for eid in want:
        d = data.EPISODES[eid]
        check(eid, d)
        (EP / f"{eid}.json").write_text(json.dumps(build(eid, d), ensure_ascii=False, indent=1), encoding="utf-8")
        print("made", eid, len(d["qs"]), "問")
