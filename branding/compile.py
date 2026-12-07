"""Long compilations of finished songs (kids' channels get most of their watch time from these).

Each one: the Moosicland intro, then the songs back to back (each video without its own intro and end screen, the
corner badge stays), then the Subscribe ending. Chapters, a 2x2 thumbnail and an upload sheet are written too.

    python branding/compile.py [key ...]     -> youtube posting/Compilation <n> - <name>/
"""
import os, shutil, subprocess, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import emojify  # noqa: E402

POST = os.path.join(ROOT, "youtube posting")
WORK = os.path.join(ROOT, "cartoon3d", "compile")
INTRO = os.path.join(HERE, "out", "intro.mp4")
END = os.path.join(HERE, "out", "endscreen5.mp4")
LOGO = os.path.join(HERE, "out", "logo_800.png")
FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf")
INTRO_LEN = 5.0
OLD_END = {1: 10.0}                      # video 1 kept the 10 s end screen; the rest have the 5 s one

GROUPS = [
    ("animals", "Animal Songs for Kids", "🐾", "ANIMAL SONGS", "#ff8a00",
     [43, 9, 17, 21, 49, 24, 40, 8, 47, 61],
     "Roar, moo, quack and waddle! Sing along with Mo, Zara, Mom, Dad, Grandpa and Biscuit the puppy as they meet zoo "
     "animals, farm animals, sea creatures, bugs, penguins and dinosaurs. Lots of animal sounds and moves to copy."),
    ("habits", "Good Habits Songs for Kids", "🧼", "GOOD HABITS", "#1f8fff",
     [55, 7, 27, 56, 25, 22, 29, 66, 30, 26, 59, 57],
     "Wash your hands, brush your teeth, take a bath, get dressed, clean up your toys and say please and thank you! "
     "Happy everyday-routine songs that make good habits fun for toddlers and preschoolers."),
    ("dance", "Dance and Action Songs for Kids", "💃", "DANCE SONGS", "#ff3b9a",
     [1, 11, 42, 65, 39, 15, 33, 38, 32, 18, 58, 64],
     "Clap, stomp, jump, spin and freeze! Fast, bouncy action songs to get little ones up and moving with Mo, Zara and "
     "the whole family. Perfect for dance breaks and rainy days."),
    ("learning", "Learning Songs for Toddlers", "🌈", "LEARNING SONGS", "#2fb84a",
     [2, 4, 3, 12, 23, 20, 28, 14, 48, 52, 51, 50],
     "Colors, numbers, shapes, body parts, days of the week, seasons, fruits and opposites! Easy sing-along learning "
     "songs for toddlers and preschoolers, with every word on screen."),
    ("vehicles", "Vehicle Songs for Kids", "🚗", "VEHICLE SONGS", "#ff3b3b",
     [19, 45, 44, 46, 60, 63, 10, 62],
     "Trains, fire trucks, diggers, boats, an ice cream truck and a rocket to the moon! Fast vehicle songs full of "
     "vroom, beep and choo-choo for little drivers."),
]


def dur(p):
    return emojify.dur(p)


def folder_of(n):
    return next(f for f in os.listdir(POST) if f.startswith(f"{n}. "))


def enc(src, dst, ss=0.0, t=None):
    """same codec settings for every piece so they join without another encode"""
    if os.path.exists(dst):
        return dst
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", src]
    if t:
        cmd += ["-t", f"{t:.3f}"]
    cmd += ["-vf", "fps=30,scale=1920:1080,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", dst + ".tmp.mp4"]
    subprocess.run(cmd, check=True)
    os.replace(dst + ".tmp.mp4", dst)
    return dst


def bold(size):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name("Bold")
    except (OSError, ValueError):
        try:
            f.set_variation_by_axes([700])
        except OSError:
            pass
    return f


def song_emoji(n, base):
    """the emoji the song's own upload title uses"""
    f = os.path.join(POST, folder_of(n), base + ".txt")
    try:
        lines = open(f, encoding="utf-8").read().split("\n")
        t = lines[lines.index("TITLE  (copy exactly)") + 2].split(" | ")[0]
        e = "".join(c for c in t if emojify.has_emoji(c) or c in "‍️").strip()
        if e:
            return e
    except (OSError, ValueError):
        pass
    return (emojify.title_emojis(base, []) or ["🎵"])[0]


def thumbnail(nums, label, minutes, color, dst):
    W, H = 1280, 720
    img = Image.new("RGB", (W, H), "#ffd84d")
    for i, n in enumerate(nums[:4]):
        f = os.path.join(POST, folder_of(n), "thumbnail.jpg")
        t = Image.open(f).convert("RGB").resize((W // 2, H // 2))
        img.paste(t, ((i % 2) * W // 2, (i // 2) * H // 2))
    d = ImageDraw.Draw(img)
    d.line([(W // 2, 0), (W // 2, H)], fill="white", width=8)
    d.line([(0, H // 2), (W, H // 2)], fill="white", width=8)
    big = bold(104)
    small = bold(60)
    bw = d.textlength(label, font=big) + 90
    box = [(W - bw) / 2, H / 2 - 95, (W + bw) / 2, H / 2 + 70]
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([box[0] + 8, box[1] + 12, box[2] + 8, box[3] + 12], 40, fill=(0, 0, 0, 110))
    img.paste(shadow.filter(ImageFilter.GaussianBlur(8)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, 40, fill=color, outline="white", width=10)
    d.text((W / 2, H / 2 - 12), label, font=big, fill="white", anchor="mm", stroke_width=6, stroke_fill="#5b4636")
    pill = f"{minutes} MIN"
    pw = d.textlength(pill, font=small) + 60
    d.rounded_rectangle([W - pw - 30, 26, W - 30, 116], 45, fill="#ff3b3b", outline="white", width=7)
    d.text((W - 30 - pw / 2, 71), pill, font=small, fill="white", anchor="mm", stroke_width=3, stroke_fill="#8a1c1c")
    logo = Image.open(LOGO).convert("RGBA").resize((190, 190))
    mask = Image.new("L", (190, 190), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 189, 189], fill=255)
    ring = Image.new("RGBA", (206, 206), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([0, 0, 205, 205], fill="white")
    img.paste(ring, (22, H - 228), ring)
    img.paste(logo, (30, H - 220), mask)
    img.save(dst, quality=92)


def build(idx, key):
    g = next(x for x in GROUPS if x[0] == key)
    _, name, emoji, label, color, nums, blurb = g
    os.makedirs(WORK, exist_ok=True)
    pieces = [enc(INTRO, os.path.join(WORK, "intro.mp4"))]
    chapters = [(0.0, "👋 Hello from Moosicland!")]
    t = INTRO_LEN
    for n in nums:
        f = folder_of(n)
        base = f.split(". ", 1)[1]
        src = os.path.join(POST, f, base + ".mp4")
        length = dur(src) - INTRO_LEN - OLD_END.get(n, 5.0)
        pieces.append(enc(src, os.path.join(WORK, f"song_{n}.mp4"), INTRO_LEN, length))
        e = song_emoji(n, base)
        chapters.append((t, f"{e} {base}"))
        t += dur(pieces[-1])
    pieces.append(enc(END, os.path.join(WORK, "end5.mp4")))
    total = t + dur(pieces[-1])
    minutes = int(round(total / 60))

    out_dir = os.path.join(POST, f"Compilation {idx} - {name.replace(' for Kids', '').replace(' for Toddlers', '')}")
    os.makedirs(out_dir, exist_ok=True)
    title_name = f"{minutes} Minutes of {name}"
    mp4 = os.path.join(out_dir, title_name + ".mp4")
    lst = os.path.join(WORK, f"list_{key}.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{p.replace(os.sep, '/')}'\n" for p in pieces))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", mp4], check=True)
    real = dur(mp4)
    if abs(real - total) > 2:
        raise SystemExit(f"{key}: length {real:.1f} s, expected {total:.1f} s")
    thumbnail(nums, label, minutes, color, os.path.join(out_dir, "thumbnail.jpg"))

    tail = "Kids Songs & Nursery Rhymes | Cartoons for Kids"
    title = f"{name} {emoji} {minutes} Minutes | {tail}"
    if emojify.ulen(title) > 100:
        title = f"{name} {emoji} {minutes} Min | Nursery Rhymes | Kids Cartoon"
    ch = "\n".join(f"{int(s // 60)}:{int(s % 60):02d} {c}" for s, c in chapters)
    tags = ", ".join([name.lower(), f"{name.lower()} compilation", "kids songs compilation", "nursery rhymes compilation",
                      "30 minutes kids songs", "kids songs", "nursery rhymes", "kids cartoon", "cartoons for kids",
                      "baby songs", "toddler learning videos", "kids songs with lyrics", "nursery rhymes for kids"])
    sheet = f"""{title_name.upper()} (YouTube upload sheet)
Files in this folder: {title_name}.mp4 (the video), thumbnail.jpg

====================================================================
TITLE  (copy exactly)
====================================================================
{title}

====================================================================
DESCRIPTION  (copy everything between the lines)
--------------------------------------------------------------------
{emoji} {blurb} Sing along with Mo, Zara, Mom, Dad, Grandpa and Biscuit the puppy!

🎤 Every word lights up on screen as it is sung, so little ones can sing along. 🎶

{ch}

{emojify.SUBSCRIBE}

#kidssongs #nurseryrhymes #kidscartoon #compilation #toddlersongs #preschool
--------------------------------------------------------------------

====================================================================
TAGS  (paste into the "Tags" box under "Show more")
====================================================================
{tags}

====================================================================
UPLOAD SETTINGS
====================================================================
Same as the single songs: made for kids, AI use / altered content "Yes" (the songs are AI-generated music),
category Education, language English, thumbnail.jpg as the thumbnail, automatic chapters on.
Add it to the matching playlist too.

Video facts: {int(real // 60)}:{int(real % 60):02d} long, {len(nums)} songs, 1920x1080 Full HD, 30 fps, captions burned in.
"""
    open(os.path.join(out_dir, title_name + ".txt"), "w", encoding="utf-8", newline="\n").write(sheet)
    print(f"{key}: {len(nums)} songs, {real / 60:.1f} min -> {out_dir}", flush=True)


def main(keys):
    for i, g in enumerate(GROUPS, 1):
        if not keys or g[0] in keys:
            build(i, g[0])


if __name__ == "__main__":
    main(sys.argv[1:])
