#!/usr/bin/env python3
"""Build a GEE GYM Reel from a timeline.json (see brand/BRAND-GUIDE.md).

Usage: reels/build_reel.py <timeline.json> <footage_dir> <out.mp4>
footage_dir holds the source clips named in the timeline (and veo_bg.mp4).
Output: 1080x1920, 30 fps, H.264, with a silent AAC track for a music drop-in.
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "brand" / "templates"))
import kinetic_type as kt  # noqa: E402

tl_path, src_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
tl = json.loads(tl_path.read_text())
base = out.with_name(out.stem + "_base.mp4")

# 1) Footage: cut, punch-in 100->108 %, grade, concat (hard cuts on the beat)
inputs, chains = [], []
for i, s in enumerate(tl["shots"]):
    inputs += ["-ss", str(s["in"]), "-t", str(s["dur"]), "-i", str(src_dir / s["src"])]
    d = s["dur"]
    if s.get("lockup_bg"):
        # end-lockup background: dimmed to ~42% so the copper logo reads on near-black (§6)
        chains.append(f"[{i}:v]fps=30,scale=1080:1920,setsar=1,colorlevels=romax=0.42:gomax=0.42:bomax=0.42,trim=duration={d},setpts=PTS-STARTPTS[v{i}]")
    else:
        chains.append(
            f"[{i}:v]fps=30,scale=1080:1920,setsar=1,"
            f"scale=w='trunc(1080*(1+0.08*t/{d})/2)*2':h=-2:eval=frame,crop=1080:1920,"
            f"eq=contrast=1.08:saturation=0.95,"
            f"trim=duration={d},setpts=PTS-STARTPTS[v{i}]")
n = len(tl["shots"])
fc = ";".join(chains) + ";" + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,format=yuv420p[v]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]",
                "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-r", "30", str(base)], check=True)

# 2) Kinetic-type overlay, piped frame by frame
els = [kt.Popup(**p) for p in tl["popups"]]
els.append(kt.Lockup(tl["lockup"]["start"], tl["lockup"]["end"], ROOT / "brand/references/GEE_GYM_LOGO.png"))
total = round(tl["duration"] * kt.FPS)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", str(base),
                       "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{kt.W}x{kt.H}", "-r", "30", "-i", "-",
                       "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                       "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
                       "-map", "[v]", "-map", "2:a", "-t", str(tl["duration"]),
                       "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-profile:v", "high",
                       "-r", "30", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)],
                      stdin=subprocess.PIPE)
for f in range(total):
    ff.stdin.write(kt.render_frame(els, f / kt.FPS).tobytes())
ff.stdin.close()
sys.exit(ff.wait())
