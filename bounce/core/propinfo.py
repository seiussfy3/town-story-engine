"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    "letter":       dict(size=(1.0, 0.04, 1.28), hand=True),           # Ezutachan benchmark (2026-12-12)
    "letter_blank": dict(size=(1.0, 0.04, 1.28), hand=True),
    "envelope":     dict(size=(1.5, 0.06, 0.95), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "mailbox":      dict(size=(1.2, 2.1, 4.4)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray (OPEN: lid up)
    "pizza_box_closed": dict(size=(2.4, 2.4, 0.55), hand=True),     # carried / delivered (lid shut, below the face)
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
    # working doors (2026-12-15): a hinged leaf, swung by the door verbs (see DOORS below)
    "house_door":   dict(size=(4.6, 0.3, 7.3)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
    "home_living": {"coffee_table": (-2.4, -4.6, 2.4, -2.4, 1.65), "dining_table": (9.6, -4.9, 16.4, -1.1, 3.05),
                    "sideboard": (17.4, 2.0, 19.4, 8.0, 3.1)},
}


# Working doors per set (2026-12-15, Maki: "show them approaching the entrance, opening the door, entering").
# name -> hinge (x, y) of the leaf's hinge edge on the floor, closed = leaf yaw when shut (the leaf runs from the
# hinge toward +x at yaw 0), open = yaw when fully open, width, "a"/"b" = a standing spot on each side of the
# doorway (2.6 studs from it, on the centre line), offstage = the side that is not built ("a" or "b": whoever goes
# there is hidden once the door shuts behind them; None = both sides are on screen).
DOORS = {
    "driveway": {"front": dict(hinge=(13.7, -29.15), closed=0.0, open=-90.0, width=4.6,
                               a=(16.0, -26.0), b=(16.0, -34.0), offstage="b", inside="b")},
    "home_living": {"front": dict(hinge=(-13.3, -14.25), closed=0.0, open=95.0, width=4.6,
                                  a=(-11.0, -8.6), b=(-11.0, -17.6), offstage=None, inside="a")},
}


def door(set_name, name="front"):
    """-> the door dict for a set (KeyError names the doors the set has)."""
    ds = DOORS.get(set_name, {})
    if name not in ds:
        raise KeyError("set %r has no door %r (doors: %s)" % (set_name, name, ", ".join(ds) or "none"))
    return dict(ds[name], name=name)


# Set dressing tall enough to hide a face (the staging check treats it like a prop): name -> (x0, y0, z0, x1, y1, z1).
DRESSING = {
    # home_living furniture (x0, y0, z0, x1, y1, z1): cameras must not sit inside it or look through it (the TV on
    # the camera side is a cutaway: it hides itself whenever the camera is behind it, so it is not listed)
    "home_living": {"dining table": (9.5, -5.0, 0.0, 16.5, -1.0, 3.1),
                    "dining chairs (front)": (10.0, -7.4, 0.0, 16.0, -5.3, 4.2),
                    "dining chairs (back)": (10.0, -0.7, 0.0, 16.0, 1.4, 4.2),
                    "sideboard": (17.2, 1.9, 0.0, 19.6, 8.1, 3.9), "floor lamp": (-17.6, -13.0, 0.0, -16.0, -11.4, 6.4),
                    "plant (left)": (-18.9, -9.3, 0.0, -17.1, -7.5, 4.0),
                    "plant (back)": (6.5, -13.5, 0.0, 8.3, -11.7, 3.4),
                    "plant (front)": (17.1, 9.1, 0.0, 18.9, 10.9, 3.8),
                    "bookshelf": (-4.7, -14.0, 0.0, -1.7, -12.7, 7.1),
                    "sofa back": (-4.8, -11.0, 0.0, 4.8, -10.1, 4.4), "sofa": (-4.8, -10.9, 0.0, 4.8, -7.3, 1.6),
                    "coffee table": (-2.5, -4.7, 0.0, 2.5, -2.3, 1.95)},
    "dining_room": {"ham": (-1.4, -7.4, 3.0, 1.4, -4.6, 4.6),
                    "candle_l": (-7.7, -6.2, 3.0, -7.3, -5.8, 4.2), "candle_r": (7.3, -6.2, 3.0, 7.7, -5.8, 4.2)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "home_living": {"sofa1": (-2.45, -9.1, 0.0, 1.6), "sofa2": (2.45, -9.1, 0.0, 1.6),
                    "chair1": (11.0, -6.3, 0.0, 1.55), "chair2": (15.0, -6.3, 0.0, 1.55),
                    "chair3": (11.0, 0.3, 180.0, 1.55), "chair4": (15.0, 0.3, 180.0, 1.55)},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


# flat things carried in the forward tool grip: they only read as what they are from above (a held pizza box seen
# at chest height is an edge-on plank that hides the mouth), so shots on someone holding one go "high" (2026-12-15)
FLAT_HELD = {"pizza_box", "pizza_box_closed", "tray", "plate_stack", "pizza_slice"}


def reach(name):
    """Studs from the right shoulder to the far edge of `name` held in the forward tool grip (see grip): the arm's
    centre is 1.0 from the shoulder, the item centre sits grip-z further on, and it extends half its depth past that."""
    sy = PROPS.get(name, {}).get("size", (0.5, 0.5, 0.5))[1]
    loc, _ = grip(name)
    return 1.0 + abs(loc[2]) + sy / 2


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def grip_down(name):
    """-> (loc, rot_deg) for an item carried at the side ("arm": "down"): it hangs from the fist, flat face forward
    (arm local +y = forward when the arm hangs, -z = down). The arm part's origin is its centre, so its fist end is at
    -1.0: the item's top edge sits just inside the fist (it hung 0.55 below the hand and read as floating)."""
    return (0.0, 0.0, -0.85), (0.0, 180.0, 0.0)


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
