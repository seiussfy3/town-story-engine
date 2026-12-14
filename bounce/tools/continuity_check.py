"""Continuity check across beats (2026-12-15). Maki: "Treat each video as one continuous animated story rather than a
collection of independently generated scenes ... Avoid unexplained teleportation, sudden location changes, confusing
cuts, and missing actions."

    problems, notes = check(beats, scenes)      # beats = plan["beats"] (timed by plan_story), scenes = built Scenes

Problems (must be fixed or waived with "cut_ok": "why" on the later beat, which is printed for the user):
  PLACE JUMP   the set changes and nothing shows how: nobody goes out a door / walks off at the end of the earlier
               beat, nobody comes in at the start of the later one, no bridge beat, and the new place does not open
               on an establishing wide ("establish": true + a wide first shot)
  TELEPORT     same place, someone ends one beat in one spot and starts the next somewhere else (> 1.5 studs)
  REAPPEAR     someone went out of the picture (through a door) and is simply back in the next beat
  POSTURE      sitting at the end of one beat and standing at the start of the next (or the other way round)
  PROP JUMP    an item in someone's hand at the end of a beat is gone at the start of the next (or appears)
  DOOR         a door that was open is shut in the next beat in the same place (or the other way round)
  CUT EARLY    a bridge beat starts before the previous line has finished: lengthen the pause before the next line
Notes (look at them, fix when they hurt the story):
  OPENING      the first shot in a new place is not a wide: the viewer may not know where they are
  TURN         someone faces a very different way across a cut in the same place
  STATIC       a main character is on screen for a long beat with nothing to do (no action, no reaction)
  TICK         a countdown ticks much faster or slower than once a second somewhere
"""
import math

SIT_DEG = 45.0


def _held(a, t):
    out = set()
    for h in getattr(a, "held", []) or []:
        if h[1] - 1e-3 <= t <= h[2] + 1e-3:
            out.add(h[0])
    return out


def _state(S, t):
    st = {}
    for a in S.actors:
        if getattr(a, "extra", False) or a.name.startswith("_spot"):
            continue
        p = a.sample(t)
        st[a.name] = dict(x=a.value("root.x", t), y=a.value("root.y", t), yaw=a.value("root.yaw", t),
                          vis=a.visible_at(t), sit=p["lleg.swing"] > SIT_DEG and p["rleg.swing"] > SIT_DEG,
                          held=_held(a, t), present=a.visible != [(0.0, False)])
    doors = {}
    for n, d in (getattr(S, "doors", None) or {}).items():
        y = d["keys"][0][1]
        for tk, v in sorted(d["keys"]):
            if tk <= t + 1e-6:
                y = v
        doors[n] = abs(y - d["closed"]) > 30
    return st, doors


def _first_shot(S):
    cuts = sorted(S.cuts, key=lambda c: c[0])
    if not cuts:
        return None
    info = getattr(cuts[0][1], "info", None) or {}
    return info


def _verbs(b, *names):
    return [d for d in b.get("do", []) if d.get("do") in names]


def check(beats, scenes):
    probs, notes = [], []
    ends, starts = [], []
    for b, S in zip(beats, scenes):
        starts.append(_state(S, 0.02))
        ends.append(_state(S, max(0.0, S.duration - 0.04)))
    for i in range(len(beats) - 1):
        A, Bb = beats[i], beats[i + 1]
        SA, SB = scenes[i], scenes[i + 1]
        waived = Bb.get("cut_ok")
        tag = "beat %d -> %d" % (i, i + 1)
        if A.get("_cut_early", 0) > 0:
            probs.append("%s CUT EARLY: beat %d starts %.2f s before beat %d's last word ends: add that much more "
                         "\"gap\" before the next line in lines.json" % (tag, i + 1, A["_cut_early"], i))
        (ea, da), (sb, db) = ends[i], starts[i + 1]
        if A.get("set") != Bb.get("set"):
            gone = _verbs(A, "enter", "exit") or [d for d in A.get("do", []) if d.get("do") in ("walk", "run")
                                                  and d.get("off")]
            came = _verbs(Bb, "come_in", "arrive") or Bb.get("bridge") is not None and _verbs(Bb, "walk", "run")
            est = Bb.get("establish") and (_first_shot(SB) or {}).get("size", "wide") in ("wide",)
            bridge = Bb.get("bridge") is not None
            if not (gone or came or est or bridge):
                (notes if waived else probs).append(
                    "%s PLACE JUMP: %s -> %s and nothing shows how they got there: end beat %d with them leaving "
                    "(enter a door / walk off), start beat %d with them arriving (come_in) or add a bridge beat, or "
                    "open beat %d on an establishing wide (\"establish\": true)%s" % (
                        tag, A.get("set"), Bb.get("set"), i, i + 1, i + 1,
                        ("  [waived: %s]" % waived) if waived else ""))
            info = _first_shot(SB) or {}
            if not est and not bridge and not came:
                k = (info.get("frame") or {}) if isinstance(info.get("frame"), dict) else {}
                notes.append("%s OPENING: the first shot in %s is not an establishing wide" % (tag, Bb.get("set")))
            continue
        for n, s1 in ea.items():
            s2 = sb.get(n)
            if not s2 or not s1["present"] or not s2["present"]:
                continue
            if waived:
                continue
            if s1["vis"] and s2["vis"]:
                dist = math.hypot(s1["x"] - s2["x"], s1["y"] - s2["y"])
                if dist > 1.5:
                    probs.append("%s TELEPORT: %s ends beat %d at (%.1f, %.1f) but starts beat %d at (%.1f, %.1f), "
                                 "%.1f studs away: start where they ended, or show the move" % (
                                     tag, n, i, s1["x"], s1["y"], i + 1, s2["x"], s2["y"], dist))
                elif abs(((s1["yaw"] - s2["yaw"] + 180) % 360) - 180) > 60 and s1["sit"] == s2["sit"]:
                    notes.append("%s TURN: %s faces %.0f at the end of beat %d and %.0f at the start of beat %d" % (
                        tag, n, s1["yaw"], i, s2["yaw"], i + 1))
                if s1["sit"] != s2["sit"]:
                    probs.append("%s POSTURE: %s is %s at the end of beat %d but %s at the start of beat %d" % (
                        tag, n, "sitting" if s1["sit"] else "standing", i,
                        "sitting" if s2["sit"] else "standing", i + 1))
            elif not s1["vis"] and s2["vis"] and not _verbs(Bb, "come_in", "show"):
                probs.append("%s REAPPEAR: %s left the picture in beat %d and is simply back in beat %d: bring "
                             "them back in (come_in, walk in) or keep them out" % (tag, n, i, i + 1))
        for n, d1 in da.items():
            if n in db and d1 != db[n] and not waived:
                probs.append("%s DOOR: the %s door is %s at the end of beat %d but %s at the start of beat %d "
                             "(\"doors\": {\"%s\": \"%s\"} keeps it)" % (
                                 tag, n, "open" if d1 else "shut", i, "open" if db[n] else "shut", i + 1, n,
                                 "open" if d1 else "closed"))
    # props across every cut (also between places: what you hold, you still hold)
    for i in range(len(beats) - 1):
        ea, sb = ends[i][0], starts[i + 1][0]
        for n, s1 in ea.items():
            s2 = sb.get(n)
            if not s2 or not s1["present"] or not s2["present"] or beats[i + 1].get("cut_ok"):
                continue
            lost, new = s1["held"] - s2["held"], s2["held"] - s1["held"]
            for it in sorted(lost):
                probs.append("beat %d -> %d PROP JUMP: %s holds %s at the end of beat %d but not at the start of "
                             "beat %d (hold it on, or show it being put down / given)" % (i, i + 1, n, it, i, i + 1))
            for it in sorted(new):
                probs.append("beat %d -> %d PROP JUMP: %s suddenly holds %s at the start of beat %d (it was not in "
                             "their hand at the end of beat %d: show them picking it up / being handed it)" % (
                                 i, i + 1, n, it, i + 1, i))
    # static main characters
    for i, (b, S) in enumerate(zip(beats, scenes)):
        doers = {d.get("who") for d in b.get("do", []) if d.get("do") not in ("hold", "face", "sit", "alive")}
        for a in S.actors:
            if getattr(a, "extra", False) or a.name.startswith("_spot") or a.visible == [(0.0, False)]:
                continue
            if a.name not in doers and S.duration > 2.5:
                notes.append("beat %d STATIC: %s is in this %.1f s beat with no action or reaction of their own "
                             "(listening and blinking are automatic; give them a look, a nod, a gesture)" % (
                                 i, a.name, S.duration))
    return probs, notes


def countdown_notes(plan_obj):
    """Ticks far from one a second (plan_story.countdown_schedule)."""
    import plan_story
    out = []
    for n, cd in enumerate(plan_obj.p.get("countdowns", [])):
        sch = plan_story.countdown_schedule(plan_obj, cd)
        for v, t0, t1 in sch[:-1]:
            if not 0.6 <= t1 - t0 <= 1.6:
                out.append("TICK: countdown %d shows %d for %.2f s (once a second reads right: move the anchor or "
                           "change the pause before the line)" % (n, v, t1 - t0))
    return out
