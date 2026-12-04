"""One import for the whole four-view library: every move pack and every background pack.

    import library4 as L
    L.MOVES                     # name -> fn(actor, t, **kw) -> end time
    L.bgkit.build(theme, time, weather, layout, p)
    python cartoon/library4.py  # prints the counts
"""
import importlib
import moves4

MOVE_PACKS = ("moves4b", "moves4_steps", "moves4c", "moves4d", "moves4e", "moves4f", "moves4g", "moves4h", "moves4i")
BG_PACKS = ("bg_outdoor", "bg_nature", "bg_water", "bg_town", "bg_indoor", "bg_fantasy")

for _m in MOVE_PACKS:
    importlib.import_module(_m)
import bgkit  # noqa: E402
LOADED_BG = []
for _m in BG_PACKS:
    try:
        importlib.import_module(_m)
        LOADED_BG.append(_m)
    except ModuleNotFoundError:
        pass

MOVES = moves4.MOVES


def counts():
    named = [k for k in MOVES if not k.startswith("step:")]
    steps = [k for k in MOVES if k.startswith("step:")]
    per_pack = {}
    for n, th in bgkit.THEMES.items():
        mod = th["fn"].__module__
        per_pack[mod] = per_pack.get(mod, 0) + len(th["times"]) * len(th["weathers"]) * th["arrangements"]
    return dict(moves=len(MOVES), named_moves=len(named), dance_steps=len(steps), themes=len(bgkit.THEMES),
                backgrounds=bgkit.count(), backgrounds_with_mirrors=len(bgkit.looks()), per_pack=per_pack)


if __name__ == "__main__":
    import json
    print(json.dumps(counts(), indent=1))
