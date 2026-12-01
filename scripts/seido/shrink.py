"""完成動画を指定サイズ以下（既定 9.6MB。PCへ自動で取り込めるのは約11MBまで）に縮める。図表中心の動画なので文字はくっきり残る。
使い方: python3 scripts/seido/shrink.py 入力.mp4 出力.mp4 [上限MB]"""
import os, subprocess, sys, tempfile

def duration(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

def shrink(src, dst, limit_mb=9.6):
    if os.path.getsize(src) <= limit_mb * 1e6:
        subprocess.run(["cp", src, dst], check=True)
        return
    dur = duration(src)
    abr = 64  # 声とBGMだけなので64kで足りる
    vbr = int(limit_mb * 8e6 * 0.95 / dur / 1000) - abr  # kbps、入れ物の分を少し残す
    with tempfile.TemporaryDirectory() as t:
        log = os.path.join(t, "pass")
        base = ["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-g", "300", "-b:v", f"{vbr}k",
                "-maxrate", f"{vbr * 3}k", "-bufsize", f"{vbr * 6}k", "-pix_fmt", "yuv420p", "-passlogfile", log]
        subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", os.devnull], check=True)
        subprocess.run(base + ["-pass", "2", "-c:a", "aac", "-b:a", f"{abr}k", "-movflags", "+faststart", dst], check=True)
    print(f"{os.path.basename(dst)}: {os.path.getsize(dst) / 1e6:.1f}MB (video {vbr}k)")

if __name__ == "__main__":
    shrink(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 9.6)
