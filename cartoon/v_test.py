import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SPEC = dict(
    folder=os.path.join(ROOT, "videos", "2026-11-30 - Count With Me"), out=os.path.join(ROOT, "cartoon3d", "v_test"),
    title="Count With Me!", seed=3, hl={"one": "#ff3b3b", "two": "#ff8a00", "three": "#2fb84a"}, pop={"whee": "WHEE!"}, sfx={"whee": "boing"},
    shots=[
        dict(lines=(0, 1), bg=("park_pond", "morning", "clear", 0), cast=["mom", "mo", "biscuit", "zara", "dad", "grandpa"], cues=[("line", 0, "all", "wave")]),
        dict(lines=(2, 5), bg=("meadow", "day", "clear", 1), cast=["mo", "biscuit"], sing=["mo"], cues=[("word", "one", "mo", "number_one"), ("word", "sun", "mo", "sun_shine")]),
        dict(lines=(6, 9), bg=("playground", "day", "clear", 0), cast=["mom", "mo", "biscuit", "zara", "dad", "grandpa"], dance=True),
        dict(lines=(10, 37), bg=("flower_field", "sunset", "clear", 2), cast=["zara", "grandpa"], sing="all"),
    ],
    thumb=dict(bg=("park_pond", "day", "clear", 0), cast=["mom", "mo", "biscuit", "zara", "dad", "grandpa"], text="Count With Me!",
               moves={"mo": "hands_up_high", "zara": "cheer"}),
)
