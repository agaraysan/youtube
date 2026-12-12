#!/usr/bin/env python3
"""12/12：シルエット3・文字の色3・漢字穴埋め3・記憶力3・数えて3・ぬけた数字3 の台本を作る（これまでの型と同じ形）。"""
import json, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parents[2]
EP = ROOT / "brain" / "episodes"
END = lambda t, v: {"type": "title", "text": t, "size": 100, "sub": "コメントで教えてください", "voice": v}


def save(eid, style, sc):
    (EP / f"{eid}.json").write_text(json.dumps({"id": eid, "series": "頭の体操", "style": style, "scenes": sc}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("made", eid)


def mix(seed, opts):
    """opts[0] が正解。順番をまぜて (opts, correct) を返す。"""
    r = random.Random(seed)
    o = list(opts)
    r.shuffle(o)
    return o, o.index(opts[0])


def silhouette():
    qs = [("🐪", ["らくだ", "うま", "ひつじ"]), ("🦘", ["カンガルー", "うさぎ", "ねずみ"]), ("🐓", ["にわとり", "からす", "はと"]),
          ("🦈", ["さめ", "くじら", "たい"]), ("🐞", ["てんとうむし", "かぶとむし", "せみ"]), ("🎺", ["トランペット", "ふえ", "たいこ"]),
          ("🔭", ["ぼうえんきょう", "けんびきょう", "カメラ"]), ("🚜", ["トラクター", "バス", "消防車"]), ("⚓", ["いかり", "つりばり", "かぎ"]),
          ("🍄", ["きのこ", "かさ", "たけのこ"]), ("⛄", ["ゆきだるま", "だるま", "こけし"]), ("🦢", ["はくちょう", "あひる", "つる"])]
    sc = [{"type": "title", "text": "シルエットクイズ", "size": 130, "sub": "このかげ、なんだろう？　その3",
           "voice": "頭の体操、シルエットクイズ、その3です。黒いかげの形を見て、何のかげか当ててください。全部で12問です。"}]
    for i, (e, o) in enumerate(qs, 1):
        opts, c = mix(f"sil3:{i}", o)
        base = {"type": "choice", "emoji": e, "options": opts, "correct": c}
        sc += [{**base, "text": f"第{i}問", "voice": f"第{i}問。このかげは、なんでしょう。"},
               {**base, "text": f"第{i}問", "think": True, "seconds": 8},
               {**base, "text": f"第{i}問 答え", "reveal": True, "chime": True, "voice": f"答えは、{o[0]}でした。", "pad": 1.4, "caption": f"答えは「{o[0]}」"}]
    sc.append(END("何問わかりましたか？", "何問わかりましたか？コメントで教えてください。毎日の頭の体操に、チャンネル登録もよろしくお願いします。"))
    save("brain_silhouette_003", "shadow", sc)


def color_word():
    C = {"あか": (205, 40, 45), "あお": (30, 90, 215), "みどり": (20, 145, 60), "むらさき": (135, 50, 175), "ちゃいろ": (130, 80, 30)}
    r = random.Random("color3")
    names = list(C)
    sc = [{"type": "title", "text": "文字の色クイズ", "size": 130, "sub": "読まずに「色」を答えよう　その3",
           "voice": "頭の体操、文字の色クイズ、その3です。文字を読むのではなく、文字に塗られている色を答えてください。だんだん速くなりますよ。全部で12問です。"}]
    last = None
    for i in range(1, 13):
        while True:
            w, col = r.choice(names), r.choice(names)
            if (i == 1) == (w == col) and (w, col) != last:
                break
        last = (w, col)
        third = r.choice([n for n in names if n not in (w, col)])
        o = [col] + ([w] if w != col else []) + [third]
        if len(o) < 3:
            o.append(r.choice([n for n in names if n not in o]))
        opts, c = mix(f"col3:{i}", o)
        base = {"type": "choice", "big": w, "size": 230, "big_color": list(C[col]), "options": opts, "correct": c, "q": "この文字の「色」は？"}
        sec = 5 if i <= 6 else 4
        sc += [{**base, "text": f"第{i}問", "voice": f"第{i}問。"}, {**base, "text": f"第{i}問", "think": True, "seconds": sec},
               {**base, "text": f"第{i}問 答え", "reveal": True, "chime": True, "voice": f"答えは、{col}。", "pad": 1.4, "caption": f"文字は「{w}」、色は「{col}」"}]
    sc.append(END("何問正解しましたか？", "何問正解しましたか？コメントで教えてください。脳のいい準備運動になりますよ。"))
    save("brain_color_word_003", "color", sc)


def kanji_cross():
    qs = [("日", "ひ", "毎", "休", "記", "本", ["まいにち", "きゅうじつ", "にっき", "にほん"]),
          ("人", "ひと", "名", "友", "気", "生", ["めいじん", "ゆうじん", "にんき", "じんせい"]),
          ("口", "くち", "入", "悪", "笛", "紅", ["いりぐち", "わるぐち", "くちぶえ", "くちべに"]),
          ("目", "め", "注", "科", "薬", "印", ["ちゅうもく", "かもく", "めぐすり", "めじるし"]),
          ("足", "あし", "遠", "土", "音", "袋", ["えんそく", "どそく", "あしおと", "たび"]),
          ("気", "き", "天", "元", "温", "分", ["てんき", "げんき", "きおん", "きぶん"]),
          ("風", "かぜ", "台", "和", "船", "鈴", ["たいふう", "わふう", "ふうせん", "ふうりん"]),
          ("米", "こめ", "新", "白", "粒", "屋", ["しんまい", "はくまい", "こめつぶ", "こめや"]),
          ("雨", "あめ", "大", "梅", "戸", "具", ["おおあめ", "つゆ", "あまど", "あまぐ"]),
          ("光", "ひかり", "日", "月", "線", "景", ["にっこう", "げっこう", "こうせん", "こうけい"])]
    secs = [15, 15, 18, 18, 20, 20, 22, 22, 25, 25]
    vo = ["どの漢字が入るでしょう。", "さあ、わかるかな。", "真ん中に入る漢字は、なんでしょう。"]
    sc = [{"type": "title", "text": "漢字穴埋めクイズ", "size": 120, "sub": "□に入る漢字はなに？　その3",
           "voice": "頭の体操、漢字の穴埋めクイズ、その3です。矢印の向きに読むと、4つの熟語ができます。真ん中の四角に入る漢字を当ててください。全部で10問です。"}]
    for i, (a, ay, t, l, rt, b, rd) in enumerate(qs, 1):
        base = {"type": "cross", "answer": a, "top": t, "left": l, "right": rt, "bottom": b, "readings": rd}
        sc += [{**base, "text": f"第{i}問", "voice": f"第{i}問。" + vo[(i - 1) % 3]}, {**base, "text": f"第{i}問", "think": True, "seconds": secs[i - 1]},
               {**base, "text": f"第{i}問 答え", "reveal": True, "chime": True, "voice": f"答えは、{ay}。" + "、".join(rd) + "、です。", "pad": 1.4}]
    sc.append(END("何問わかりましたか？", "何問わかりましたか？コメントで教えてください。また、いっしょに頭の体操をしましょう。"))
    save("brain_kanji_cross_003", "kanji", sc)


def memory():
    N = {"🍎": "りんご", "🐶": "いぬ", "🚗": "くるま", "☂️": "かさ", "🎈": "ふうせん", "🐟": "さかな", "🌻": "ひまわり", "📚": "本",
         "🍌": "バナナ", "🐱": "ねこ", "⏰": "目ざまし時計", "🎁": "プレゼント", "🍰": "ケーキ", "🚀": "ロケット", "🐢": "かめ", "🎹": "ピアノ",
         "🍉": "すいか", "🦋": "ちょう", "🚲": "自転車", "🌂": "かさ", "🍞": "パン", "🐘": "ぞう", "🎩": "ぼうし", "⚽": "ボール",
         "🍇": "ぶどう", "🐸": "かえる", "🔑": "かぎ", "📷": "カメラ", "🍙": "おにぎり", "🌙": "月", "⭐": "ほし", "🐝": "はち",
         "🍓": "いちご", "🦊": "きつね", "✏️": "えんぴつ", "🎸": "ギター", "🍄": "きのこ", "🐧": "ペンギン", "🚂": "きかんしゃ", "☕": "コーヒー"}
    pool = [k for k in N if k not in ("☂️", "✏️")]
    plan = [(4, 2, 8), (5, 3, 8), (5, 3, 8), (6, 3, 10), (6, 3, 10), (7, 4, 10), (8, 4, 12), (9, 5, 12)]
    r = random.Random("mem3")
    sc = [{"type": "title", "text": "記憶力クイズ", "size": 130, "sub": "おぼえて、思い出そう　その3",
           "voice": "頭の体操、記憶力クイズ、その3です。絵をしっかりおぼえてください。そのあと、1つだけ消えます。消えたのは、どれか当ててください。全部で8問です。"}]
    for i, (n, cols, sec) in enumerate(plan, 1):
        items = r.sample(pool, n)
        hide = r.randrange(n)
        other = r.choice([x for k, x in enumerate(items) if k != hide])
        stranger = r.choice([x for x in pool if x not in items])
        opts, c = mix(f"mem3:{i}", [items[hide], other, stranger])
        base = {"type": "memo", "items": items, "cols": cols}
        q = {**base, "hide": hide, "options": opts, "correct": c}
        sc += [{**base, "text": f"第{i}問 おぼえて", "voice": f"第{i}問。{n}つの絵を、{sec}秒でおぼえてください。"},
               {**base, "text": f"第{i}問 おぼえて", "think": True, "seconds": sec},
               {**q, "text": f"第{i}問", "voice": "1つ消えました。消えたのは、どれでしょう。"},
               {**q, "text": f"第{i}問", "think": True, "seconds": 8},
               {**q, "hide": None, "reveal": True, "chime": True, "text": f"第{i}問 答え　消えたのは「{N[items[hide]]}」",
                "voice": f"答えは、{'ABC'[c]}の、{N[items[hide]]}でした。", "pad": 1.4}]
    sc.append(END("何問当たりましたか？", "何問当たりましたか？コメントで教えてください。記憶力は、毎日使うほどきたえられます。"))
    save("brain_memory_003", "memory", sc)


def count():
    qs = [("🍓", "いちご", 6, [("🍒", 4), ("🍎", 3)]), ("🐟", "さかな", 7, [("🐠", 5), ("🐡", 3)]),
          ("🌷", "チューリップ", 9, [("🌹", 6), ("🌺", 5)]), ("🚌", "バス", 10, [("🚎", 6), ("🚐", 5)]),
          ("🍙", "おにぎり", 11, [("🍘", 7), ("🍡", 6)]), ("🐝", "はち", 12, [("🐞", 8), ("🦋", 6)]),
          ("⭐", "ほし", 13, [("🌙", 8), ("🌞", 6)]), ("🐱", "ねこ", 14, [("🐶", 10), ("🐭", 9)])]
    sc = [{"type": "title", "text": "数えてクイズ", "size": 140, "sub": "いくつあるかな？　その3",
           "voice": "頭の体操、数えてクイズ、その3です。決められたものがいくつあるか、数えてください。全部で8問です。"}]
    for i, (t, name, n, others) in enumerate(qs, 1):
        opts, c = mix(f"cnt3:{i}", [f"{n}こ", f"{n + 1}こ", f"{n - 1}こ"])
        base = {"type": "count", "target": t, "n": n, "others": [list(o) for o in others], "key": f"c{i}", "options": opts, "correct": c}
        sec = 12 if i <= 4 else 18
        sc += [{**base, "text": f"第{i}問 {name}はいくつ？", "voice": f"第{i}問。{name}は、いくつあるでしょう。"},
               {**base, "text": f"第{i}問 {name}はいくつ？", "think": True, "seconds": sec},
               {**base, "text": f"第{i}問 答え {name}は{n}こ", "reveal": True, "chime": True, "voice": f"答えは、{n}こ、でした。", "pad": 1.4}]
    sc.append(END("何問当たりましたか？", "何問当たりましたか？コメントで教えてください。チャンネル登録もよろしくお願いします。"))
    save("brain_count_003", "count", sc)


def missing():
    plan = [(20, 4, 5, 25), (30, 5, 6, 30), (40, 5, 8, 40), (50, 5, 10, 45), (60, 6, 10, 50), (70, 7, 10, 60)]
    r = random.Random("miss3")
    sc = [{"type": "title", "text": "ぬけている数字さがし", "size": 120, "sub": "1つだけ足りない数字は？　その3",
           "voice": "頭の体操、ぬけている数字さがし、その3です。ばらばらに並んだ数字の中で、1つだけぬけている数字を見つけてください。全部で6問です。"}]
    for i, (n, rows, cols, sec) in enumerate(plan, 1):
        miss = r.randrange(2, n)
        nums = [k for k in range(1, n + 1) if k != miss]
        r.shuffle(nums)
        cells = nums + [""]
        base = {"type": "grid", "cells": cells, "rows": rows, "cols": cols}
        sc += [{**base, "text": f"第{i}問 1〜{n}", "voice": f"第{i}問。1から{n}までの数字です。ぬけているのは、どれでしょう。"},
               {**base, "text": f"第{i}問 1〜{n}", "think": True, "seconds": sec},
               {**base, "text": f"第{i}問 答え", "chime": True, "caption": f"ぬけていたのは「{miss}」でした", "voice": f"答えは、{miss}でした。", "pad": 1.6}]
    sc.append(END("何問見つけられましたか？", "何問見つけられましたか？コメントで教えてください。集中力のトレーニングになりますよ。"))
    save("brain_missing_number_003", "number", sc)


if __name__ == "__main__":
    silhouette(); color_word(); kanji_cross(); memory(); count(); missing()
