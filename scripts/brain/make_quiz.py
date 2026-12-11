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


def build(eid, d):
    think = d.get("think", 12 if d["kind"] == "fill" else 10)
    qs = d["qs"]
    sc = [{"type": "title", "text": d["title"], "size": 110 if len(d["title"]) <= 12 else 96,
           "sub": f"{d['sub']} {len(qs)}問", "voice": d["intro"].replace("{n}", str(len(qs)))}]
    for i, q in enumerate(qs, 1):
        q = shuffled(eid, i, q)
        base = {"type": "choice", "big": q["big"], "size": q.get("size", size_for(q["big"])),
                "options": q["opts"], "correct": q["ok"]}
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
            vq = f"第{i}問。" + q.get("vq", q["q"]).replace("？", "。").replace("「", "").replace("」", "")
            say = q.get("say", ans)
        vx = q.get("vx", q["note"])
        sc.append({**base, "text": f"第{i}問", "voice": vq})
        sc.append({**base, "text": f"第{i}問", "think": True, "seconds": q.get("think", think)})
        sc.append({**base, "text": f"第{i}問 答え", "reveal": True, "chime": True,
                   "voice": f"答えは、{say}。{vx}", "pad": 1.4, "caption": q["note"]})
        if q.get("origin"):
            sc.append({**base, "text": f"第{i}問 由来", "reveal": True, "caption": "由来：" + q["origin"],
                       "voice": q.get("vorigin", q["origin"]), "pad": 0.8, "origin_added": True})
    end = d.get("end", "何問わかりましたか？")
    sc.append({"type": "title", "text": end, "size": 100, "sub": "コメントで教えてください",
               "voice": f"{end}コメントで教えてください。毎日の頭の体操に、チャンネル登録もよろしくお願いします。"})
    return {"id": eid, "series": "頭の体操", "style": d["style"], "scenes": sc}


def check(eid, d):
    for i, q in enumerate(d["qs"], 1):
        assert len(q["opts"]) == 3 and 0 <= q["ok"] < 3, (eid, i)
        assert len(set(q["opts"])) == 3, (eid, i, "選択肢が重なっている")
        if q.get("kind", d["kind"]) == "fill":
            assert q["big"].replace("□" * len(q["hl"]), q["hl"]) == q["ans"], (eid, i, q["big"], q["ans"])
            assert q["opts"][q["ok"]] == q["hl"], (eid, i)
        for o in q["opts"]:
            assert len(o) <= 8, (eid, i, "選択肢が長い", o)
        assert len(q["note"]) <= 40, (eid, i, "字幕が長い", q["note"])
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
