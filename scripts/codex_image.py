#!/usr/bin/env python3
"""未処理の依頼書を、Codex CLI に1件ずつ渡す。画像はCodexだけで作る（OpenAIのAPIキーは音声専用）。"""
import json, pathlib, subprocess, sys, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
import os
REQ = ROOT / os.environ.get("REQ_DIR", "requests/images")
SHARD, NSHARD = int(os.environ.get("SHARD", 0)), int(os.environ.get("NSHARD", 1))  # 何台かで手分けするとき
# 本人の指定（12/12）：Codex はすべて GPT-6.3 Astra、推論の強さは高（high）
MODEL, EFFORT = os.environ.get("CODEX_MODEL", "gpt-6.3-astra"), os.environ.get("CODEX_EFFORT", "high")
PUSH_EACH, BRANCH = os.environ.get("PUSH_EACH") == "1", os.environ.get("BRANCH", "")
OUT = ROOT / "assets" / "generated"
MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
sys.path.insert(0, str(ROOT / "scripts" / "render"))


def on_remote(rid):
    """ほかの台がもう作って push した絵なら True（PUSH_EACH のときだけ見る）。"""
    if not PUSH_EACH:
        return False
    subprocess.run(["git", "fetch", "-q", "origin", BRANCH], cwd=ROOT)
    return subprocess.run(["git", "cat-file", "-e", f"FETCH_HEAD:assets/generated/{rid}/result.json"], cwd=ROOT,
                          stderr=subprocess.DEVNULL).returncode == 0


def push_one(rid):
    """1枚できるたびに保存する（ほかの台と重ならないように）。"""
    if not PUSH_EACH:
        return
    sh = lambda *a: subprocess.run(list(a), cwd=ROOT).returncode
    sh("git", "add", f"assets/generated/{rid}")
    if sh("git", "diff", "--cached", "--quiet") == 0:
        return
    sh("git", "commit", "-q", "-m", f"Add generated brain image {rid}")
    for i in range(6):
        if sh("git", "pull", "--rebase", "--autostash", "-X", "ours", "-q", "origin", BRANCH) != 0:
            sh("git", "rebase", "--abort")
        elif sh("git", "push", "-q", "origin", f"HEAD:{BRANCH}") == 0:
            return
        import time; time.sleep(5 * (i + 1))


def shard_of(name):
    import zlib
    return zlib.crc32(name.encode()) % NSHARD  # 依頼が増えても受け持ちが変わらない


def pending():
    for p in sorted(REQ.glob("*.json")):
        if shard_of(p.stem) != SHARD:
            continue
        r = json.loads(p.read_text(encoding="utf-8"))
        if (OUT / r["id"] / "result.json").exists() or on_remote(r["id"]):
            continue
        yield r


def run_codex(r, out, feedback=""):
    task = feedback + (
        f"次の依頼どおりに{'動くGIF' if r.get('kind') == 'gif' else '画像'}を作成し、"
        f"ファイルを {out} に保存してください。ほかのファイルは変更しないでください。\n"
        f"依頼: {json.dumps(r, ensure_ascii=False)}"
    )
    cmd = ["codex", "exec", "-m", MODEL, "-c", f'model_reasoning_effort="{EFFORT}"',
           "--sandbox", "workspace-write", "--skip-git-repo-check", task]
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
        push_one(r["id"])
        done += 1
    print("processed", done)


if __name__ == "__main__":
    sys.exit(main())
