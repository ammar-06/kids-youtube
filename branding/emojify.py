"""Brighten a video's upload sheet (<title>.txt) with emojis and keep it within YouTube's limits.

- Title: one or two emojis after the song name; trailing " | ..." parts dropped until it fits 100 characters.
- Description: an emoji on the opening line, the sing-along line and each chapter, plus a subscribe line.
- Short: emoji on the description and the "watch the full song" line.
- Settings: AI / altered content is "Yes" (the music is AI-generated); video length is the real branded length.

Safe to run again: a sheet that already has the subscribe line is only re-checked for length and settings.

    python branding/emojify.py [N ...]      (no numbers = every folder in "youtube posting")
"""
import glob, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POST = os.path.join(ROOT, "youtube posting")
TITLE_MAX = 100
SUBSCRIBE = "🔔 Subscribe to Moosicland for new songs every week!"

# most specific first; matched on whole words, lower case
EMOJI = [
    (r"ice cream", "🍦"), (r"fire ?(fighter|truck|engine)s?", "🚒"), (r"choo|trains?", "🚂"), (r"diggers?|dig", "🚜"),
    (r"penguins?", "🐧"), (r"elephants?", "🐘"), (r"giraffes?", "🦒"), (r"monkeys?", "🐒"), (r"lions?", "🦁"),
    (r"kangaroos?", "🦘"), (r"pirates?|treasure", "🏴‍☠️"), (r"superheroe?s?|heroe?s?", "🦸"), (r"doctor|check ?up", "🩺"),
    (r"feelings?|emotions?", "😊"), (r"fair|fairground|carousel", "🎠"), (r"sports?|kick|score|ball", "⚽"),
    (r"camping|tent|campfire", "🏕️"), (r"pool|swim(ming)?", "🏊"), (r"toys?|teddy|robots?", "🧸"), (r"bake|baking", "🧁"),
    (r"week|days|monday", "📅"), (r"manners|please|thank", "🙏"), (r"playground|slide|swing|seesaw", "🛝"),
    (r"seasons?|autumn|leaves", "🍂"), (r"instruments?|drums?|guitar|trumpet", "🎸"), (r"beach", "🏖️"), (r"zoo", "🦁"), (r"farm|cows?|moo", "🐄"), (r"ducks?|quack", "🦆"), (r"frogs?", "🐸"),
    (r"fish|sea|ocean|underwater", "🐠"), (r"jungle", "🌴"), (r"dinosaurs?|dino", "🦖"), (r"bunny|bunnies|rabbits?", "🐰"),
    (r"cats?|kittens?", "🐱"), (r"biscuit|puppy|dogs?|woof", "🐶"), (r"birds?|tweet", "🐦"), (r"bees?|buzz", "🐝"),
    (r"butterfl(y|ies)", "🦋"), (r"bugs?|insects?|ladybugs?", "🐞"), (r"camels?|desert", "🐪"), (r"animals?", "🐾"),
    (r"rainbows?", "🌈"), (r"colou?rs?", "🌈"), (r"paint(ing)?", "🎨"), (r"rain|puddles?|umbrellas?", "☔"), (r"snow(man)?|winter", "⛄"),
    (r"clouds?|sky", "☁️"), (r"sun|sunny|sunshine|summer|morning", "☀️"), (r"moon|night|sleep(y)?|bedtime|lullaby|stars?|twinkle", "🌙"),
    (r"beach|sand(castle)?", "🏖️"), (r"boats?|sail(ing)?|row", "⛵"), (r"cars?|drive|vroom|vehicles?", "🚗"), (r"bus", "🚌"),
    (r"trucks?", "🚚"), (r"planes?|airplanes?|rockets?|space", "🚀"), (r"echo|mountains?", "⛰️"),
    (r"candy|lollipops?|sweets", "🍭"), (r"tea", "🫖"), (r"party|balloons?", "🎈"), (r"cake|birthday", "🎂"), (r"cookies?", "🍪"),
    (r"apples?|fruits?", "🍎"), (r"vegetables?|veggies|carrots?", "🥕"), (r"pumpkins?|halloween", "🎃"),
    (r"seeds?|plant|grow|garden", "🌱"), (r"flowers?|bloom", "🌸"), (r"fairy|fairies|magic", "🧚"),
    (r"castle|princess|king|queen|knight", "🏰"), (r"story|book|read", "📚"), (r"market|shop(ping)?", "🛒"),
    (r"school|teacher|class", "🎒"), (r"hide|seek|peekaboo", "🙈"), (r"wash|soap|hands|clean", "🧼"),
    (r"bubbles?|bath", "🛁"), (r"teeth|brush", "🪥"), (r"dressed|clothes|shirt|shoes|socks", "👕"),
    (r"kind|kindness|share|sharing|hugs?|love|friends?hip", "💛"), (r"count(ing)?|numbers?|one|two|three", "🔢"),
    (r"abc|alphabet|letters?", "🔤"), (r"shapes?", "🔷"), (r"nose|ears|tummy|toes|body", "👃"),
    (r"stretch|yoga", "🧘"), (r"dance|dancing|wiggle|shake", "💃"), (r"jump(ing)?|hop", "🦘"), (r"clap", "👏"),
    (r"stomp|march", "🥁"), (r"spin|twirl", "🌀"), (r"move|exercise|action", "🕺"), (r"big|small|tall", "📏"),
    (r"music|songs?|sing", "🎵"),
]
EMOJI = [(re.compile(r"\b(?:" + p + r")\b"), e) for p, e in EMOJI]


def ulen(s):
    """length as YouTube counts it (UTF-16 units, so an emoji counts 2)"""
    return len(s.encode("utf-16-le")) // 2


def has_emoji(s):
    return any(ord(c) >= 0x1F000 or 0x2600 <= ord(c) <= 0x27BF for c in s)


def pick(text, n=1, skip=()):
    """emojis for the words in text, in the order the words appear"""
    t = text.lower()
    hits = []
    for k, (rx, e) in enumerate(EMOJI):
        m = rx.search(t)
        if m:
            hits.append((m.start(), k, e))
    out = []
    for _, _, e in sorted(hits):
        if e not in out and e not in skip:
            out.append(e)
            if len(out) == n:
                break
    return out


def title_emojis(name, rest):
    e = pick(name, 2)
    if len(e) < 2 and rest:
        e += pick(rest[0], 2 - len(e), skip=e)
    if len(e) < 2:
        e += [x for x in ("🎵",) if x not in e]
    return e[:2]


def fit_title(name, rest, emojis):
    """keep the song name, its emojis and the closing "Nursery Rhymes" part; give up the middle parts first"""
    def build(r, e):
        return " | ".join([name + (" " + "".join(e) if e else "")] + r)

    rest = list(rest)
    while True:
        for e in (emojis, emojis[:1]):
            if ulen(build(rest, e)) <= TITLE_MAX:
                return build(rest, e)
        if rest and "&" in rest[-1] and "nursery rhymes" in rest[-1].lower():
            rest[-1] = "Nursery Rhymes"
        elif len(rest) > 2:
            del rest[-2]
        elif rest:
            rest = rest[:-1]
        else:
            return build([], emojis[:1])[:TITLE_MAX]


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def chapter(line):
    m = re.match(r"^(\d+:\d\d) (.*)$", line)
    if not m or has_emoji(m.group(2)):
        return line
    ts, text = m.groups()
    low = text.lower()
    if "bye" in low:
        e = "👋"
    elif low.startswith("chorus"):
        e = "🎵"
    elif low.startswith("hello"):
        e = "👋"
    else:
        e = (pick(text) or [""])[0]
    return f"{ts} {e} {text}" if e else line


def process(txt):
    s = open(txt, encoding="utf-8").read()
    lines = s.split("\n")
    folder = os.path.basename(os.path.dirname(txt))
    base = folder.split(". ", 1)[1]
    changed = []

    # title
    i = lines.index("TITLE  (copy exactly)") + 2
    title = lines[i]
    parts = title.split(" | ")
    name, rest = parts[0], parts[1:]
    emojis = [] if has_emoji(name) else title_emojis(name, rest)
    if has_emoji(name):
        name, emojis = name, []
    new = fit_title(name, rest, emojis)
    if new != title:
        lines[i] = new
        changed.append(f"title {ulen(title)}->{ulen(new)}")

    # description (between the dashed lines after DESCRIPTION)
    d0 = next(k for k, l in enumerate(lines) if l.startswith("DESCRIPTION  ("))
    a = d0 + 2
    b = next(k for k in range(a, len(lines)) if lines[k].startswith("-----"))
    body = lines[a:b]
    if not any(SUBSCRIBE in l for l in body):
        first = next(k for k, l in enumerate(body) if l.strip())
        if not has_emoji(body[first][:3]):
            e = (title_emojis(name, rest) or ["🎵"])[0]
            body[first] = f"{e} {body[first]}"
        for k, l in enumerate(body):
            if l.startswith("Sing along with the words on screen"):
                body[k] = f"🎤 {l} 🎶"
            else:
                body[k] = chapter(l)
        h = next((k for k in range(len(body) - 1, -1, -1) if body[k].startswith("#")), len(body))
        body[h:h] = [SUBSCRIBE, ""]
        lines[a:b] = body
        changed.append("description")

    # Short description
    s2 = "\n".join(lines)
    m = re.search(r"\n(YOUTUBE SHORT:.*?\nDESCRIPTION\n)(.*?)\n", s2, re.S)
    if m and not has_emoji(m.group(2)[:3]):
        e = (pick(m.group(2), 1) or ["🎵"])[0]
        s2 = s2[:m.end(1)] + f"{e} " + s2[m.end(1):]
        changed.append("short")
    s2 = s2.replace('\nWatch the full "', '\n👉 Watch the full "')

    # settings
    s2 = s2.replace('Altered content "No"', 'Altered content / AI use "Yes" (the songs are AI-generated music)')
    mp4 = os.path.join(os.path.dirname(txt), base + ".mp4")
    if os.path.exists(mp4):
        d = dur(mp4)
        s2 = re.sub(r"Video facts: \d+:\d\d long", f"Video facts: {int(d // 60)}:{int(round(d % 60)):02d} long", s2)
    s2 = seo(s2, folder, changed)
    if s2 != s:
        open(txt, "w", encoding="utf-8", newline="\n").write(s2)
    return changed


# what parents type into YouTube search (YouTube suggestions, checked 2026-12-07)
TAILS = ["Kids Songs & Nursery Rhymes | Cartoons for Kids",
         "Nursery Rhymes & Baby Songs | Kids Cartoon",
         "Kids Songs with Lyrics | Toddler Learning Videos"]
LEAD_TAGS = ["#kidssongs", "#nurseryrhymes", "#kidscartoon"]
BASE_TAGS = ["kids songs", "nursery rhymes", "kids cartoon"]
GENERIC = ("kids songs", "nursery rhymes", "toddler", "preschool", "children's", "sing along", "songs for kids", "baby songs",
           "learning songs", "cartoon", "educational", "kids videos", "learning video")
OTHER_SONGS = {"head shoulders knees and toes", "rain rain go away", "happy birthday", "five little ducks",
               "twinkle twinkle little star", "wheels on the bus", "old macdonald", "baby shark", "row row row your boat"}
                                         # well-known songs we don't sing: tagging them would be misleading
TAGS_FROM = 3                            # the user's rule (2026-12-08): from video 3 on, 3-10 tags, about 6
TOPIC_TAGS = 3


def few_tags(tags):
    """the song's own first few topic tags + the three most-searched general ones (6 in all)"""
    topic = [x for x in tags if not any(g in x.lower() for g in GENERIC) and x.lower() not in OTHER_SONGS][:TOPIC_TAGS]
    return topic + [x for x in BASE_TAGS if x not in topic]


def search_title(title, n):
    """<song name> <emoji> <topic song> | <popular search words>: the song's own topic plus what most parents search"""
    if any(t in title for t in TAILS):
        return title
    parts = title.split(" | ")
    name = "".join(c for c in parts[0] if not has_emoji(c) and c not in "‍️").strip()
    seg = parts[1] if len(parts) > 1 else ""
    topic = re.sub(r"\s+for Kids$", "", seg).strip()
    if "song" not in topic.lower():
        topic = ""
    if ulen(topic) > 26:
        topic = " ".join(topic.split()[-2:])
    e = title_emojis(name, parts[1:])[:1]
    e = " " + e[0] if e else ""
    tail = TAILS[n % len(TAILS)]
    for t in (f"{name}{e} {topic} | {tail}" if topic else None, f"{name}{e} | {tail}",
              f"{name}{e} {topic} | {tail.split(' | ')[0]}" if topic else None, f"{name}{e} | {tail.split(' | ')[0]}"):
        if t and ulen(t) <= TITLE_MAX:
            return t
    return title


def seo(s, folder, changed):
    n = int(folder.split(".")[0])
    lines = s.split("\n")
    i = lines.index("TITLE  (copy exactly)") + 2
    new = search_title(lines[i], n)
    if new != lines[i]:
        lines[i] = new
        changed.append(f"search title ({ulen(new)})")
    t = next((k for k, l in enumerate(lines) if l.startswith("TAGS  (") or l.strip() == "TAGS"), None)
    if t is not None and n >= TAGS_FROM:
        tags = few_tags([x.strip() for x in lines[t + 2].split(",") if x.strip()])
        if ", ".join(tags) != lines[t + 2]:
            lines[t + 2] = ", ".join(tags)
            changed.append(f"tags ({len(tags)})")
    d0 = next(k for k, l in enumerate(lines) if l.startswith("DESCRIPTION  ("))
    b = next(k for k in range(d0 + 2, len(lines)) if lines[k].startswith("-----"))
    h = next((k for k in range(b - 1, d0, -1) if lines[k].startswith("#")), None)
    if h is not None and not lines[h].startswith(" ".join(LEAD_TAGS)):
        rest = [x for x in lines[h].split() if x not in LEAD_TAGS]
        lines[h] = " ".join((LEAD_TAGS + rest)[:8])
        changed.append("hashtags")
    s = "\n".join(lines)
    m = re.search(r"(YOUTUBE SHORT:.*?\nTITLE\n)(.*?)\n", s, re.S)          # the Short's title
    if m and "#kidscartoon" not in m.group(2) and ulen(m.group(2) + " #kidscartoon") <= TITLE_MAX:
        s = s[:m.end(2)] + " #kidscartoon" + s[m.end(2):]
        changed.append("short title")
    m = re.search(r"(YOUTUBE SHORT:.*?\n)(#shorts[^\n]*)", s, re.S)         # the Short's hashtags
    if m and "#kidscartoon" not in m.group(2):
        s = s[:m.end(2)] + " #kidscartoon" + s[m.end(2):]
    return s


def main(nums):
    sheets = [p for p in glob.glob(os.path.join(POST, "*", "*.txt")) if re.match(r"\d+\. ", os.path.basename(os.path.dirname(p)))]
    for txt in sorted(sheets, key=lambda p: int(os.path.basename(os.path.dirname(p)).split(".")[0])):
        n = os.path.basename(os.path.dirname(txt)).split(".")[0]
        if nums and n not in nums:
            continue
        if os.path.basename(txt).startswith("posting"):
            continue
        try:
            print(os.path.basename(os.path.dirname(txt)), "->", ", ".join(process(txt)) or "no change")
        except (ValueError, StopIteration) as e:
            print(os.path.basename(os.path.dirname(txt)), "-> SKIPPED (unexpected layout):", e)


if __name__ == "__main__":
    main(sys.argv[1:])
