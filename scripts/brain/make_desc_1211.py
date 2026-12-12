#!/usr/bin/env python3
"""12/11 分の投稿用テキスト（各 mp4 と同じ名前の .txt と 00_一覧.txt）を作る。
使い方: make_desc_1211.py <mp4 のあるフォルダ>"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
TAIL = "チャンネル登録で、毎日の脳トレをお届けします。\n\n声はAI音声です。BGM：YouTube オーディオライブラリ"
NOTE = "アップロード時の設定：「改変または合成されたコンテンツ」は「はい」"
KOTOBA = "表の中に、テーマの言葉がかくれています。となりのマスを右か下にたどって読みます。見つけた言葉の文字数がそのまま点数です。"
WS = "ひらがなの表の中に、テーマにそった言葉がたてか横にかくれています。右の言葉を全部さがしてみてください。"

WHAT = "12/11作成分：年末年始もの と 冬・ふだんの型"

# id: (題名, 説明の1行目, タグ, 出す時期)
LONG = {
 "brain_nenmatsu_001": ("年末の行事クイズ 全12問｜大掃除から大晦日まで", "大掃除・餅つき・除夜の鐘・紅白歌合戦など、年の暮れのならわしを3択で。", ["年末", "大晦日", "雑学"], "年末 12/26〜12/31"),
 "brain_shogatsu_trivia_001": ("お正月の雑学クイズ 全12問｜知っているとちょっと自慢できる", "お年玉・鏡開き・初夢・羽根つきなど、お正月のならわしの意外な意味を3択で。", ["お正月", "雑学"], "お正月 12/29〜1/7"),
 "brain_hatsumode_001": ("初詣と神社のクイズ 全12問｜お参りの作法、知っていますか？", "二礼二拍手一礼、手水の順番、狛犬、絵馬など、初詣で役立つ神社の雑学を3択で。", ["初詣", "神社", "お正月", "雑学"], "お正月 12/30〜1/7"),
 "brain_eto_proverb_001": ("干支の動物ことわざ 全12問｜□に入る動物はどれ？", "十二支の動物が出てくることわざ・言葉の穴うめ。答えのあとに意味と由来も紹介します。", ["ことわざ", "干支", "お正月"], "お正月 12/30〜1/7"),
 "brain_shogatsu_kanji_002": ("お正月の漢字 読めますか？ その2 全12問｜読めたらすごい！", "お正月にまつわる漢字の読み方を3択で。", ["漢字", "難読漢字", "お正月"], "お正月 12/29〜1/7"),
 "brain_zoni_001": ("全国お雑煮クイズ 全12問｜ところ変われば、お雑煮も変わる", "角餅か丸餅か、白みそか、あん餅か。全国のお雑煮のちがいを3択で。", ["お雑煮", "お正月", "ご当地", "雑学"], "お正月 12/30〜1/7"),
 "brain_nanakusa_001": ("春の七草クイズ 全10問｜せり・なずな…ぜんぶ読めますか？", "春の七草の漢字の読み方と、七草がゆの雑学を3択で。", ["春の七草", "七草がゆ", "漢字"], "1/4〜1/7（七草がゆは1/7）"),
 "brain_newyear_plant_kanji_001": ("冬とお正月の植物の漢字 全12問｜縁起のよい草木、読めますか？", "南天・千両・福寿草など、冬とお正月の草木の漢字を3択で。", ["漢字", "難読漢字", "植物", "お正月"], "12/26〜1月いっぱい"),
 "brain_newyear_yoji_001": ("新年の四字熟語 全12問｜□に入る漢字はどれ？", "謹賀新年・一陽来復・心機一転など、新年に使いたい四字熟語の穴うめ。意味と由来も紹介します。", ["四字熟語", "お正月"], "お正月 12/30〜1/10"),
 "brain_wordsearch_nenmatsu_001": ("ことば探し 年末編 全6問｜ひらがなの表から言葉をさがそう", WS, ["言葉探し", "ひらがな", "年末"], "年末 12/26〜12/31"),
 "brain_kotoba_ate_shogatsu_easy_002": ("かくれた言葉あて お正月編 かんたん その2 全10問｜ヒントをたよりに言葉をさがそう", KOTOBA, ["言葉探し", "お正月"], "お正月 12/29〜1/7"),
 "brain_kotoba_ate_shogatsu_hard_002": ("かくれた言葉あて お正月編 むずかしい その2 全10問｜ヒントをたよりに言葉をさがそう", KOTOBA, ["言葉探し", "お正月"], "お正月 12/29〜1/7"),
 "brain_ichigatsu_001": ("1月の行事クイズ 全12問｜成人の日、どんど焼き、大寒", "成人の日・十日えびす・どんど焼き・大寒など、1月のならわしを3択で。", ["1月", "行事", "雑学"], "1/4〜1/20"),
 "brain_setsubun_001": ("節分クイズ 全12問｜豆まき・恵方巻のひみつ", "2027年の恵方、柊鰯、鬼のパンツの理由など、節分の雑学を3択で。", ["節分", "恵方巻", "雑学"], "1/24〜2/3"),
 "brain_winter_kanji_002": ("冬の漢字 読めますか？ その2 全12問｜読めたらすごい！", "樹氷・風花・囲炉裏など、冬にまつわる漢字の読み方を3択で。", ["漢字", "難読漢字", "冬"], "1月〜2月"),
 "brain_winter_food_kanji_001": ("冬の味覚の漢字 全12問｜おいしいものほど読めない？", "牡蠣・河豚・公魚など、冬においしい食べものの漢字を3択で。", ["漢字", "難読漢字", "冬", "食べもの"], "1月〜2月"),
 "brain_proverb_004": ("ことわざ穴埋めクイズ 全12問 その4｜□に入る言葉を3つから選ぼう", "ことわざの□に入る言葉を3択で。答えのあとに意味と由来も紹介します。", ["ことわざ"], "いつでも"),
 "brain_mushikui_006": ("虫食い算 全10問 その6｜□に入る数はいくつ？", "□に入る数を3択で。", ["虫食い算", "計算"], "いつでも"),
 "brain_change_calc_005": ("おつり暗算クイズ 全8問 その5｜お買い物のおつりはいくら？", "お買い物のおつりを、紙を使わずに暗算で。", ["暗算", "計算"], "いつでも"),
 "brain_kanji_odd_005": ("漢字の仲間はずれ探し 全12問 その5｜1つだけちがう漢字をさがそう", "同じ漢字がならぶ中に、1つだけちがう漢字がまじっています。後半ほどむずかしくなります。", ["漢字", "間違い探し"], "いつでも"),
}


def short_title(sid, s):
    big, q = s.get("big", ""), s.get("q", "")
    if s.get("kind") == "words":
        return f"かくれている言葉は？テーマ「{s['theme']}」", f"表にかくれた「{s['theme']}」の言葉をさがそう。となりのマスを右か下にたどって読みます。"
    if s.get("kind") == "grid":
        return q, q
    tq = "□" in big or "読める" in q or "円" in big
    t = f"「{big}」{q}" if tq else q
    return t, t


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return round(float(r.stdout.strip() or 0))


def write(path, title, desc, tags, form):
    tags = list(dict.fromkeys(tags))
    sep = "\n" if "ショート" in form else "\n\n"
    body = (f"タイトル：\n{title}\n\n説明文：\n{desc}{sep}{TAIL}\n\n" + " ".join("#" + t for t in tags) +
            f"\n\nタグ：\n{', '.join(tags)}\n\n形式：{form}\n{NOTE}\n")
    path.write_text(body, encoding="utf-8")


def main(folder):
    folder = pathlib.Path(folder)
    rows = []
    for mp4 in sorted(folder.glob("*.mp4")):
        sid = mp4.stem
        mb = mp4.stat().st_size / 1e6
        if sid in LONG:
            t, first, tags, when = LONG[sid]
            title = f"【頭の体操】{t}"
            desc = f"{first}\n毎日の頭の体操に。考える時間のあいだ、一時停止してもOKです。\n何問わかったか、コメントで教えてください。"
            write(mp4.with_suffix(".txt"), title, desc, tags + ["脳トレ", "頭の体操"], "通常の動画（横長）")
            rows.append((sid, "横長", dur(mp4), mb, title, when))
        else:
            s = json.loads((ROOT / "brain" / "shorts" / f"{sid}.json").read_text(encoding="utf-8"))
            parent = sid.rsplit("_q", 1)[0] if "_q" in sid else sid.rsplit("_s", 1)[0]
            t, first = short_title(sid, s)
            title = f"{t}【頭の体操】 #Shorts"
            ptags = [x for x in LONG[parent][2] if x not in ("雑学",)][:2]
            if s.get("kind") == "words":
                tags = ["言葉探し"] + [x for x in ptags if x != "言葉探し"][:1]
            else:
                tags = ptags + ["クイズ"]
            desc = f"{first}\nわかったらコメントでどうぞ。"
            write(mp4.with_suffix(".txt"), title, desc, tags + ["脳トレ", "頭の体操", "Shorts"], "ショート（縦長）")
            rows.append((sid, "ショート", dur(mp4), mb, title, LONG[parent][3]))
    head = ("アップロード待ちの動画（頭の体操シリーズ、" + WHAT + "）\n"
            "各動画のタイトル・説明文・タグは、同じ名前の .txt にあります。\n"
            "アップロード時は「改変または合成されたコンテンツ」を「はい」にしてください。\n"
            "いちばん右の列が、おすすめの出す時期です。ショートは元の本編と同じ時期に。\n\n")
    lines = [f"{a}.mp4\t{b}\t{c}秒\t{d:.1f}MB\t{e}\t{f}" for a, b, c, d, e, f in rows]
    (folder / "00_一覧.txt").write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    print(len(rows), "本")


if __name__ == "__main__":
    main(sys.argv[1])
