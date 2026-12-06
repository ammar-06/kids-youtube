"""Kids' gang shout (the voice of the intro and the end screen): one free edge-tts child voice, layered into a
small group of kids, made loud and clear.

    python branding/voice.py "Subscribe!" branding/voice/subscribe.wav [rate] [pitch]

Needs the separate edge-tts venv (.venv-tts, edge-tts 7.x; the global 6.x gets a 403 from the service).
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TTS = os.path.join(ROOT, ".venv-tts", "Scripts", "edge-tts.exe")
VOICE = "en-US-AnaNeural"
SR = 44100


def shout(text, dst, rate="-10%", pitch="+24Hz"):
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    tmp = tempfile.mkdtemp()
    mp3 = os.path.join(tmp, "v.mp3")
    subprocess.run([TTS, "--voice", VOICE, f"--rate={rate}", f"--pitch={pitch}", "--text", text, "--write-media", mp3],
                   check=True, capture_output=True)
    # trim silence, then the gang: the voice + 3 copies a little higher/lower, 3-10 ms apart, quieter
    gang = ("[0:a]aresample=44100,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,asplit=4[a][b][c][d];"
            "[b]asetrate=44100*1.08,aresample=44100,adelay=3|3,volume=0.42[b2];"
            "[c]asetrate=44100*0.95,aresample=44100,adelay=7|7,volume=0.36[c2];"
            "[d]asetrate=44100*1.16,aresample=44100,adelay=10|10,volume=0.32[d2];"
            "[a][b2][c2][d2]amix=inputs=4:normalize=0:duration=first,"
            "highpass=f=150,equalizer=f=3200:t=q:w=1:g=5,equalizer=f=250:t=q:w=1:g=-3,"
            "asoftclip=type=tanh,acompressor=ratio=6:threshold=-20dB:attack=5:release=80,"
            "loudnorm=I=-7:TP=-1,alimiter=limit=0.95,aresample=44100,aformat=channel_layouts=stereo[o]")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", mp3, "-filter_complex", gang, "-map", "[o]",
                    "-ar", str(SR), dst], check=True)
    return dst


if __name__ == "__main__":
    a = sys.argv[1:]
    print(shout(a[0], a[1], *(a[2:4])))
