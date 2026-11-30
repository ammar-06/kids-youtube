"""Write the YouTube upload sheet (<title>.txt) for a finished family-song video.

    python posting_sheet.py nose|count|rain
"""
import json, os, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import make_video as mv  # noqa: E402

META = {
    "nose": dict(
        folder="2026-11-30 - Touch Your Nose", post="3. Touch Your Nose", name="Touch Your Nose!",
        title="Touch Your Nose! | Body Parts Song for Kids | Nose, Ears, Tummy, Toes & Head | Nursery Rhymes",
        desc=("Touch your nose, wiggle your ears, pat your tummy and touch your toes! Join Mo, Zara, Mom, Dad, Grandpa and "
              "Biscuit the puppy in their cosy playroom for a silly, giggly body parts action song. Little ones learn the names "
              "of body parts by copying each move."),
        chapters=[(0, "Hello, friends!"), (2, "Zara touches her nose"), (6, "Chorus: Head and tummy, hands and toes!"),
                  (10, "Biscuit wiggles his ears"), (14, "Grandpa pats his tummy"), (18, "Chorus"), (22, "Mo touches his toes"),
                  (26, "Mom and Dad pat their heads"), (30, "Chorus"), (34, "Nose, ears, tummy... bye-bye!")],
        hashtags="#kidssongs #bodypartssong #nurseryrhymes #actionsong #toddlersongs #preschool",
        tags="body parts song, head shoulders knees and toes, touch your nose, kids songs, nursery rhymes, action song for kids, toddler songs, "
             "preschool songs, learn body parts, children's songs, sing along songs, baby songs, movement song, learning songs for toddlers",
        short_title="Touch your nose, nose, nose! 👃 Can you do it? #shorts #kidssongs #bodyparts",
        short_desc="Touch your nose and sing along with Zara and her family in the playroom!",
        short_tags="#shorts #kidssongs #bodyparts #nurseryrhymes #toddlers"),
    "count": dict(
        folder="2026-11-30 - Count With Me", post="4. Count With Me", name="Count With Me!",
        title="Count With Me! | Counting 1 to 5 Song for Kids | Numbers Song | Nursery Rhymes & Toddler Songs",
        desc=("One, two, three, four, five! Count with Mo, Zara, Mom, Dad, Grandpa and Biscuit the puppy on a sunny day in the park. "
              "One big sun, two butterflies, three birds, four red apples and five flowers. Each one pops up with its number so "
              "toddlers can count along."),
        chapters=[(0, "Hello, friends!"), (2, "One big sun"), (6, "Chorus: Count with me!"), (10, "Two butterflies"),
                  (14, "Three birds in a tree"), (18, "Chorus"), (22, "Four red apples"), (26, "Five flowers"), (30, "Chorus"),
                  (34, "High five and bye-bye!")],
        hashtags="#kidssongs #countingsong #numberssong #nurseryrhymes #toddlerlearning #preschool",
        tags="counting song, numbers song, count to 5, 1 to 5 song, learn numbers, kids songs, nursery rhymes, toddler learning, "
             "preschool songs, counting for kids, educational songs, sing along songs, baby songs, count with me",
        short_title="Count with me! One, two, three, four, five! 🖐️ #shorts #countingsong #kidssongs",
        short_desc="Count to five with Dad and the family in the park! One big yellow sun!",
        short_tags="#shorts #countingsong #numbers #kidssongs #toddlers"),
    "rain": dict(
        folder="2026-11-30 - Pitter Patter Rain", post="5. Pitter Patter Rain", name="Pitter Patter Rain!",
        title="Pitter Patter Rain! | Rain Song for Kids | Puddles, Umbrellas & a Rainbow | Nursery Rhymes",
        desc=("Drip, drop, drip! The clouds roll in and the rain comes down. Catch a raindrop with Zara, open Daddy's umbrella, "
              "splash in puddles with Biscuit, twirl with Mo, and look for the rainbow with Mom and Grandpa when the sun comes out. "
              "A cozy, happy weather song for toddlers and preschoolers."),
        chapters=[(0, "Hello, friends! Clouds are coming"), (2, "Drip, drop: Zara catches a drip"), (6, "Chorus: Pitter, patter, falling rain"),
                  (10, "Daddy's umbrella"), (14, "Biscuit jumps in puddles"), (18, "Chorus"), (22, "Mo twirls in the rain"),
                  (26, "Look, a rainbow!"), (30, "Chorus"), (34, "The sun comes out, bye-bye!")],
        hashtags="#kidssongs #rainsong #nurseryrhymes #weathersong #toddlersongs #preschool",
        tags="rain song, rain rain go away, pitter patter rain, weather song for kids, rainbow song, puddle song, kids songs, nursery rhymes, "
             "toddler songs, preschool songs, children's songs, sing along songs, baby songs, umbrella song",
        short_title="Drip, drop, drip! ☔ Can you catch a raindrop? #shorts #rainsong #kidssongs",
        short_desc="The rain is falling! Catch a raindrop with Zara and her family.",
        short_tags="#shorts #rainsong #kidssongs #nurseryrhymes #toddlers"),
}


def main(key):
    m = META[key]
    F = os.path.join(ROOT, "videos", m["folder"])
    D = mv.probe_duration(os.path.join(F, "song.wav"))
    T = mv.time_lines(mv.lyric_lines(open(os.path.join(F, "lyrics.txt"), encoding="utf-8").read()),
                      json.load(open(os.path.join(F, "words.json"), encoding="utf-8")), D)
    ch = "\n".join(f"{int(max(0, T[i]['start'] - 0.5) // 60)}:{int(max(0, T[i]['start'] - 0.5) % 60):02d} {n}" if i else f"0:00 {n}"
                   for i, n in m["chapters"])
    dst = os.path.join(ROOT, "youtube posting", m["post"])
    os.makedirs(dst, exist_ok=True)
    base = m["post"].split(". ", 1)[1]
    short = os.path.join(dst, base + " - Short.mp4")
    sd = mv.probe_duration(short) if os.path.exists(short) else 40
    txt = f"""{m['name'].upper()} (YouTube upload sheet)
Files in this folder: {base}.mp4 (the video), {base} - Short.mp4 (the Short), thumbnail.jpg

====================================================================
TITLE  (copy exactly)
====================================================================
{m['title']}

====================================================================
DESCRIPTION  (copy everything between the lines)
--------------------------------------------------------------------
{m['desc']}

Sing along with the words on screen. Each word lights up as it is sung!

{ch}

{m['hashtags']}
--------------------------------------------------------------------

====================================================================
TAGS  (paste into the "Tags" box under "Show more")
====================================================================
{m['tags']}

====================================================================
UPLOAD SETTINGS  (YouTube Studio > Create > Upload videos)
====================================================================
1. Details page
   - Title and description: as above.
   - Thumbnail: "Upload file" > thumbnail.jpg
   - Playlists: add to "Kids Songs & Nursery Rhymes"
   - Audience: "Yes, it's made for kids" (required for children's content)
   - Age restriction: No
   - Show more: Paid promotion unticked / Altered content "No" / Automatic chapters on / Tags as above /
     Language English / Caption certification "This content has never aired on television in the U.S." /
     License Standard YouTube License / Category Education
2. Video elements: skip (captions are burned in; end screens and cards aren't allowed on made-for-kids videos).
3. Checks: wait for "No issues found".
4. Visibility: Public or Schedule, on your regular upload days.

Video facts: {int(D // 60)}:{int(D % 60):02d} long, 1920x1080 Full HD, 30 fps, captions burned in.

####################################################################
YOUTUBE SHORT: {base} - Short.mp4  ({sd:.0f} s, vertical 1080x1920)
####################################################################
TITLE
{m['short_title']}

DESCRIPTION
{m['short_desc']}
Watch the full "{m['name']}" song on our channel.

{m['short_tags']}

SETTINGS: same as above (made for kids, Education, English). Post 1-2 days after the main video.
Set "Related video" to the full "{m['name']}" video if YouTube offers it.
"""
    open(os.path.join(dst, base + ".txt"), "w", encoding="utf-8").write(txt)
    print(os.path.join(dst, base + ".txt"))


if __name__ == "__main__":
    main(sys.argv[1])
