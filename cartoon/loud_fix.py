"""Bring finished videos to -12 LUFS: re-encode only the audio (video stream copied). python cartoon/loud_fix.py 7 8 ..."""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "youtube posting")


def lufs(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "loudnorm=I=-12:TP=-1:LRA=11:print_format=json", "-vn", "-f", "null", "-"],
                       capture_output=True, text=True)
    return json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])


for n in sys.argv[1:]:
    d = next(x for x in os.listdir(P) if x.startswith(n + ". "))
    base = d.split(". ", 1)[1]
    for name in (base + ".mp4", base + " - Short.mp4"):
        f = os.path.join(P, d, name)
        m = lufs(f)
        if abs(float(m["input_i"]) + 12) < 0.6:
            print(name, "already", m["input_i"]); continue
        af = (f"loudnorm=I=-12:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
              f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        tmp = f[:-4] + "_loud.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", tmp], check=True)
        os.replace(tmp, f)
        print(name, m["input_i"], "->", lufs(f)["input_i"], flush=True)
