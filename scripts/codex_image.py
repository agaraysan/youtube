#!/usr/bin/env python3
"""未処理の依頼書を、Codex CLI に1件ずつ渡す。画像はCodexだけで作る（OpenAIのAPIキーは音声専用）。"""
import json, pathlib, subprocess, sys, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
import os
REQ = ROOT / os.environ.get("REQ_DIR", "requests/images")
SHARD, NSHARD = int(os.environ.get("SHARD", 0)), int(os.environ.get("NSHARD", 1))  # 何台かで手分けするとき
OUT = ROOT / "assets" / "generated"
MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
sys.path.insert(0, str(ROOT / "scripts" / "render"))


def pending():
    for k, p in enumerate(sorted(REQ.glob("*.json"))):
        if k % NSHARD != SHARD:
            continue
        r = json.loads(p.read_text(encoding="utf-8"))
        if not (OUT / r["id"] / "result.json").exists():
            yield r


def run_codex(r, out, feedback=""):
    task = feedback + (
        f"次の依頼どおりに{'動くGIF' if r.get('kind') == 'gif' else '画像'}を作成し、"
        f"ファイルを {out} に保存してください。ほかのファイルは変更しないでください。\n"
        f"依頼: {json.dumps(r, ensure_ascii=False)}"
    )
    cmd = ["codex", "exec", "--sandbox", "workspace-write", "--skip-git-repo-check", task]
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=1800)
    (out / "codex.log").write_text(p.stdout[-20000:] + "\n--- stderr ---\n" + p.stderr[-20000:], encoding="utf-8")
    return p.returncode


def main():
    done = 0
    for r in pending():
        out = OUT / r["id"]
        out.mkdir(parents=True, exist_ok=True)
        rc = run_codex(r, out)
        files = [f.name for f in out.iterdir() if f.suffix.lower() in MEDIA]
        via = "codex"
        status = "ok" if files else "failed"
        check = None
        if status == "ok" and (r.get("base_image") or r.get("pair")):  # 間違い探し: 画素で比べて一覧と合うか確かめる
            import spotcheck
            for attempt in range(2):
                if r.get("pair"):  # 元の絵 a.png と違いの絵 b.png を同時に作る依頼
                    base, img = out / "a.png", out / "b.png"
                    if not (base.exists() and img.exists()):
                        ok, check = False, "a.png と b.png がそろっていない"
                        if attempt == 1:
                            break
                        rc = run_codex(r, out, "a.png と b.png の両方を保存してください。\n")
                        files = [f.name for f in out.iterdir() if f.suffix.lower() in MEDIA]
                        continue
                else:
                    base, img = ROOT / r["base_image"], out / sorted(files)[0]
                lst = out / "differences.json"
                if not lst.exists():
                    ok, check = False, "differences.json がない"
                else:
                    ok, check, _ = spotcheck.check(base, img, lst)
                print(r["id"], "spotcheck", check)
                if ok or attempt == 1:
                    break
                rc = run_codex(r, out, f"前回の結果は確認に失敗しました（{check}）。違い以外は元の絵と画素単位で同じにし、"
                                       "differences.json を実際の違いと一致させて、作り直してください。\n")
                files = [f.name for f in out.iterdir() if f.suffix.lower() in MEDIA]
            if not ok:
                status = "rejected"
        (out / "result.json").write_text(json.dumps({
            "id": r["id"], "status": status, "via": via, "codex_returncode": rc, "files": sorted(files), "check": check,
            "at_utc": datetime.datetime.utcnow().isoformat() + "Z"}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(r["id"], status, via, files)
        done += 1
    print("processed", done)


if __name__ == "__main__":
    sys.exit(main())
