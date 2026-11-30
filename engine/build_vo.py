"""Download ElevenLabs voice lines, normalise, join with pauses, write timing.json.
Usage: python3 build_vo.py lines.json OUT_DIR
lines.json: [{"url":..., "speaker":..., "text":..., "pause":0.3}, ...]
"""
import json, os, subprocess, sys
# Optional env: VO_TRIM=1 trims lead/tail silence per line; VO_TEMPO=1.04 speeds lines up slightly.
TRIM = os.environ.get("VO_TRIM") == "1"
TEMPO = float(os.environ.get("VO_TEMPO", "1.0"))

lines = json.load(open(sys.argv[1]))
D = sys.argv[2]
os.makedirs(D, exist_ok=True)
LEAD = 0.2
args, filt, timing, t = [], "", [], LEAD
for i, L in enumerate(lines):
    f = f"{D}/line{i+1:02d}.mp3"
    if not os.path.exists(f) or os.path.getsize(f) < 1000:
        subprocess.run(["curl", "-s", "-f", "-o", f, L["url"]], check=True)
    if TRIM or TEMPO != 1.0:
        src, f = f, f"{D}/line{i+1:02d}_t.wav"
        af = []
        if TRIM:
            af.append("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
                      "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse")
        if TEMPO != 1.0:
            af.append(f"atempo={TEMPO}")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", ",".join(af), "-ar", "48000", f], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    pad = L.get("pause", 0.3)
    timing.append({"line": i + 1, "speaker": L["speaker"], "text": L["text"],
                   "start": round(t, 3), "end": round(t + dur, 3), "file": f})
    t += dur + pad
    args += ["-i", f]
    filt += (f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,"
             f"loudnorm=I=-16:TP=-1.5,apad=pad_dur={pad}[a{i}];")
filt += "".join(f"[a{i}]" for i in range(len(lines))) + \
    f"concat=n={len(lines)}:v=0:a=1,adelay={int(LEAD*1000)}[out]"
subprocess.run(["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", filt,
                "-map", "[out]", f"{D}/voiceover_full.wav"], check=True)
json.dump({"total_duration": round(t, 3), "lines": timing},
          open(f"{D}/timing.json", "w"), indent=1, ensure_ascii=False)
print("total", round(t, 2))
for x in timing:
    print(x["line"], x["speaker"], x["start"], x["end"])
