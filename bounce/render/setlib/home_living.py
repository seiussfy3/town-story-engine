"""home_living: Ezutachan's house inside (2026-12-15): living room + dining corner behind the driveway's front door.

Back wall (y -14, faces the camera): the front door (screen-left, a working door: propinfo.DOORS["home_living"]),
two daylight windows, a wall clock over the sofa, a picture. Outside the door: a small porch in daylight, so
whoever knocks can stand there and be seen. Living area: sofa (seats sofa1/sofa2) facing the camera, coffee table,
rug, floor lamp, bookshelf, plants; the TV faces the sofa from the camera side (seen in reverse shots). Dining corner
on screen-right: a table with four chairs (chair1-4) and a sideboard.
Lighting (Maki 2026-12-15: indoor scenes looked too orange and bright): neutral white key from the ceiling, cool
daylight from the windows, one small warm lamp; light wood floor and soft neutral walls; the "home" look.
Every wall and the ceiling are cutaways.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway

X0, X1, Y0, Y1, H = -20.0, 20.0, -14.0, 12.0, 12.0
DX, DW, DH = -11.0, 4.6, 7.3          # front door centre x, width, height (DOORS hinge at DX - DW / 2)


def build(rng, lk):
    floor = _noise_mat("hl_floor", "#a77b55", "#9a6f4b", scale=5.0, rough=0.45, bump=0.12, detail=2)
    plane("hl_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    planks = Batch("hl_planks")                               # plank seams so the floor reads as wood
    seam = mat("hl_seam", "#7d5a3d", 0.6)
    for k in range(int((X1 - X0) / 2.0) + 1):
        planks.box((X0 + k * 2.0, (Y0 + Y1) / 2, 0.006), (0.06, Y1 - Y0, 0.012), seam)
    planks.build(shadows=False)
    wall, wain = mat("hl_wall", "#e8e2d6", 0.85), mat("hl_wain", "#b9c7cf", 0.7)
    trim = mat("hl_trim", "#fbfaf6", 0.5)
    glass = emit_mat("hl_window", "#d6e8fb", 0.9)

    def wall_group(name, center, size, p, n, extra=None, door=False):
        B = Batch(name)
        cx, cy = center
        if door:                                              # back wall with a doorway cut out
            l0, l1 = DX - DW / 2, DX + DW / 2
            for (a, b_) in ((X0, l0), (l1, X1)):
                B.box(((a + b_) / 2, cy, 1.75), (b_ - a, size[1], 3.5), wain)
                B.box(((a + b_) / 2, cy, 3.5 + (H - 3.5) / 2), (b_ - a, size[1], H - 3.5), wall)
            B.box((DX, cy, DH + (H - DH) / 2), (DW, size[1], H - DH), wall)
        else:
            B.box((cx, cy, 1.75), (size[0], size[1], 3.5), wain)
            B.box((cx, cy, 3.5 + (H - 3.5) / 2), (size[0], size[1], H - 3.5), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        y = Y0 + 0.02
        for a, b_ in ((X0, DX - DW / 2 - 0.4), (DX + DW / 2 + 0.4, X1)):              # chair rail (not across
            B.box(((a + b_) / 2, y, 3.55), (b_ - a, 0.12, 0.18), trim)                 # the doorway: 2026-12-15)
        for xx in (DX - DW / 2 - 0.2, DX + DW / 2 + 0.2):                              # door frame
            B.box((xx, y, DH / 2 + 0.1), (0.4, 0.16, DH + 0.2), trim)
        B.box((DX, y, DH + 0.2), (DW + 0.8, 0.16, 0.4), trim)
        for wx, ww in ((3.0, 7.0), (14.0, 6.0)):                                       # windows: sky + frames
            B.box((wx, Y0 - 0.1, 5.8), (ww, 0.1, 4.6), glass)
            B.box((wx, y, 8.25), (ww + 0.6, 0.2, 0.3), trim)
            B.box((wx, y, 3.35), (ww + 0.9, 0.6, 0.3), trim)
            for xx in (wx - ww / 2, wx, wx + ww / 2):
                B.box((xx, y, 5.8), (0.25, 0.2, 4.6), trim)
            B.box((wx, y, 5.8), (ww, 0.2, 0.22), trim)
        cur = mat("hl_curtain", "#5b7fa6", 0.85)
        for wx, ww in ((3.0, 7.0), (14.0, 6.0)):
            for side in (-1, 1):
                B.box((wx + side * (ww / 2 + 0.6), y + 0.3, 5.6), (1.0, 0.3, 6.0), cur)
        B.box((8.6, y, 6.0), (2.8, 0.1, 2.2), mat("hl_frame", "#2f3a46", 0.5))            # picture
        B.box((8.6, y + 0.06, 6.0), (2.4, 0.08, 1.8), mat("hl_pic", "#e9c46a", 0.6))
        B.box((8.6, y + 0.1, 5.6), (2.4, 0.06, 1.0), mat("hl_pic2", "#2a9d8f", 0.6))
        B.box((-6.4, y + 0.1, 5.6), (0.3, 0.3, 0.3), trim)                              # coat hooks + coats
        B.box((-6.4, y + 0.1, 6.2), (2.0, 0.2, 0.3), mat("hl_hook", "#6d4c35", 0.6))
        B.box((-7.0, y + 0.35, 4.9), (0.9, 0.5, 2.0), mat("hl_coat1", "#c0392b", 0.8))
        B.box((-5.8, y + 0.35, 5.0), (0.9, 0.5, 1.8), mat("hl_coat2", "#34495e", 0.8))

    def left(B):
        B.box((X0 + 0.02, (Y0 + Y1) / 2, 3.55), (0.12, Y1 - Y0, 0.18), trim)

    def right(B):
        B.box((X1 - 0.02, (Y0 + Y1) / 2, 3.55), (0.12, Y1 - Y0, 0.18), trim)

    wall_group("hl_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back, door=True)
    wall_group("hl_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("hl_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("hl_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)

    # ---- porch outside the front door (daylight, someone can stand there and be seen)
    P = Batch("hl_porch")
    P.box((DX, Y0 - 6.5, 0.02), (9.0, 12.0, 0.04), mat("hl_porch_floor", "#b9b4ae", 0.85))
    P.box((DX, Y0 - 1.2, 0.05), (3.6, 1.6, 0.04), mat("hl_doormat", "#6b4f3a", 0.9))
    P.box((DX, Y0 - 12.5, 6.0), (30.0, 0.2, 14.0), emit_mat("hl_outside_sky", "#bfdcf5", 1.0))
    P.box((DX, Y0 - 12.2, 1.4), (30.0, 0.4, 2.8), mat("hl_hedge", "#3f8f3a", 0.9))
    for xx in (DX - 6.0, DX + 6.0):
        P.box((xx, Y0 - 9.0, 1.3), (0.4, 0.4, 2.6), mat("hl_post", "#f4f4f2", 0.6))
    P.box((DX, Y0 - 9.0, 2.5), (12.4, 0.3, 0.3), mat("hl_rail", "#f4f4f2", 0.6))
    P.build()
    K.area_light((DX, Y0 - 6.0, 10.0), (10.0, 10.0), 900.0, "#f4f8ff", shadow=False, square=True)

    # ---- living area: sofa, coffee table, rug, TV, lamp, shelf, plants
    L = Batch("hl_living")
    rug = mat("hl_rug", "#6f8fa6", 0.95)
    L.box((0.0, -4.6, 0.02), (15.0, 10.0, 0.04), mat("hl_rug_edge", "#e7dccb", 0.95))
    L.box((0.0, -4.6, 0.03), (14.0, 9.0, 0.04), rug)
    sofa, cush = mat("hl_sofa", "#4f6d8f", 0.85), mat("hl_cushion", "#5e7fa3", 0.85)
    L.box((0.0, -9.1, 0.75), (9.6, 3.6, 1.1), sofa)                         # base (y -10.9 .. -7.3)
    for cx in (-2.2, 2.2):
        L.box((cx, -8.65, 1.42), (4.3, 2.7, 0.36), cush)                    # seat cushions, top 1.6
    L.box((0.0, -10.55, 2.7), (9.6, 0.9, 3.4), sofa)                       # back
    for cx in (-2.2, 2.2):
        L.box((cx, -10.0, 2.9), (4.1, 0.4, 2.2), cush)
    for ax in (-4.45, 4.45):
        L.box((ax, -9.1, 1.4), (0.7, 3.6, 1.9), sofa)                       # arms
    wood = mat("hl_wood", "#6e4a33", 0.55)
    L.box((0.0, -3.5, 1.5), (5.0, 2.4, 0.3), wood)                         # coffee table, top 1.65
    for (lx, ly) in ((-2.2, -4.4), (2.2, -4.4), (-2.2, -2.6), (2.2, -2.6)):
        L.box((lx, ly, 0.68), (0.3, 0.3, 1.36), wood)
    L.box((-1.2, -3.4, 1.8), (1.0, 0.7, 0.3), mat("hl_book", "#c0392b", 0.7))
    L.box((1.4, -3.6, 1.85), (0.8, 0.8, 0.4), mat("hl_mug", "#f1faee", 0.4))
    # TV + stand on the camera side: a cutaway like the walls (gone whenever the camera is behind it, so it never
    # blocks a front shot; seen in reverse shots from the sofa)
    T = Batch("hl_tv")
    T.box((0.0, 9.4, 1.0), (9.0, 1.8, 2.0), wood)
    T.box((0.0, 9.6, 4.4), (7.6, 0.4, 4.4), mat("hl_tv", "#1d232b", 0.35))
    T.box((0.0, 9.38, 4.4), (7.0, 0.05, 3.8), emit_mat("hl_tv_screen", "#24384f", 0.6))
    cutaway(T.build(), (0, 8.3, 0), (0, -1, 0))
    L.box((-16.8, -12.2, 0.15), (1.4, 1.4, 0.3), mat("hl_lamp_base", "#3a3a3a", 0.5))   # floor lamp
    L.box((-16.8, -12.2, 3.0), (0.25, 0.25, 5.6), mat("hl_lamp_pole", "#3a3a3a", 0.5))
    L.cone((-16.8, -12.2, 5.6), 1.2, 0.8, 1.4, emit_mat("hl_lamp_shade", "#fff1dc", 0.8), sides=10)
    pot, leaf = mat("hl_pot", "#c76b45", 0.7), mat("hl_leaf", "#3e8e41", 0.8)
    for (px, py, s_) in ((-18.0, -8.4, 1.0), (7.4, -12.6, 0.85), (18.0, 10.0, 0.9)):
        L.cone((px, py, 0.0), 0.8 * s_, 0.95 * s_, 1.6 * s_, pot, sides=10)
        for k in range(5):
            a = k * 1.26
            L.box((px + 0.6 * s_ * math.cos(a), py + 0.6 * s_ * math.sin(a), 2.4 * s_ + 0.3 * (k % 2)),
                  (0.9 * s_, 0.9 * s_, 1.6 * s_), leaf, yaw=k * 33)
        L.box((px, py, 3.2 * s_), (1.0 * s_, 1.0 * s_, 1.6 * s_), leaf)
    L.build()
    # bookshelf + wall clock built here (2026-12-15: the kit models faced the wrong way / read as black boxes)
    Sh = Batch("hl_shelf")
    shw = mat("hl_shelf_wood", "#7a5238", 0.55)
    bx, by = -3.2, Y0 + 0.65
    Sh.box((bx, by, 3.2), (2.8, 1.1, 6.4), shw)
    Sh.box((bx, by + 0.3, 3.2), (2.4, 0.6, 6.0), mat("hl_shelf_back", "#4a3326", 0.7))
    book_cols = ("#c0392b", "#2a9d8f", "#e9c46a", "#3d5a80", "#f4a261", "#6d597a", "#8ab17d")
    for k, z in enumerate((0.9, 2.4, 3.9, 5.4)):
        Sh.box((bx, by + 0.1, z - 0.55), (2.5, 0.95, 0.12), shw)                    # shelf board
        xx = bx - 1.05
        for j in range(5 - k % 2):
            w = 0.32 + 0.12 * ((j + k) % 3)
            h = 0.85 + 0.15 * ((j * 2 + k) % 3)
            Sh.box((xx + w / 2, by + 0.05, z - 0.49 + h / 2), (w, 0.75, h),
                   mat("hl_bk%d" % ((j + k) % 7), book_cols[(j + k) % 7], 0.75))
            xx += w + 0.06
    Sh.box((bx + 0.6, by, 6.75), (0.8, 0.8, 0.7), mat("hl_shelf_box", "#d9cbb3", 0.8))
    cx_, cz_ = -3.2, 8.7                                                              # clock: square face, hands
    Sh.box((cx_, Y0 + 0.08, cz_), (2.1, 0.16, 2.1), mat("hl_clock_rim", "#2f3a46", 0.4))
    Sh.box((cx_, Y0 + 0.17, cz_), (1.75, 0.06, 1.75), mat("hl_clock_face", "#fbfaf6", 0.5))
    hand = mat("hl_clock_hand", "#1d232b", 0.4)
    Sh.box((cx_, Y0 + 0.22, cz_ + 0.32), (0.1, 0.04, 0.64), hand)                    # minute hand at 12
    Sh.box((cx_ + 0.22, Y0 + 0.22, cz_), (0.44, 0.04, 0.12), hand)                    # hour hand at 3
    for (ox, oz) in ((0, 0.72), (0, -0.72), (0.72, 0), (-0.72, 0)):
        Sh.box((cx_ + ox, Y0 + 0.21, cz_ + oz), (0.12, 0.03, 0.12), hand)
    Sh.build()
    S.point((-16.8, -12.2, 6.0), "#ffd9a8", 140.0, 0.6)                    # the lamp's own warm glow

    # ---- dining corner (screen-right): table + 4 chairs, sideboard
    D = Batch("hl_dining")
    tw = mat("hl_table", "#8a5a3c", 0.5)
    D.box((13.0, -3.0, 2.85), (7.0, 4.0, 0.4), tw)                          # top 3.05
    for (lx, ly) in ((10.0, -4.6), (16.0, -4.6), (10.0, -1.4), (16.0, -1.4)):
        D.box((lx, ly, 1.35), (0.4, 0.4, 2.7), tw)
    D.box((13.0, -3.0, 3.08), (2.4, 4.2, 0.04), mat("hl_runner", "#2a9d8f", 0.8))
    D.cone((13.0, -3.0, 3.08), 0.6, 0.45, 0.9, mat("hl_vase", "#f4f1de", 0.4), sides=12)
    D.box((13.0, -3.0, 4.3), (0.9, 0.9, 0.9), mat("hl_flowers", "#e76f51", 0.8))
    cw = mat("hl_chair", "#a0714f", 0.55)
    for (cx, cy, back) in ((11.0, -6.3, -7.15), (15.0, -6.3, -7.15), (11.0, 0.3, 1.15), (15.0, 0.3, 1.15)):
        D.box((cx, cy, 1.4), (1.8, 1.8, 0.3), cw)
        D.box((cx, back, 2.8), (1.8, 0.3, 2.8), cw)
        for (ox, oy) in ((-0.75, -0.75), (0.75, -0.75), (-0.75, 0.75), (0.75, 0.75)):
            D.box((cx + ox, cy + oy, 0.65), (0.25, 0.25, 1.3), cw)
    D.box((X1 - 1.6, 5.0, 1.5), (2.4, 6.0, 3.0), mat("hl_sideboard", "#5d4a3a", 0.55))   # top 3.1
    D.box((X1 - 1.6, 4.0, 3.5), (0.9, 0.9, 0.8), mat("hl_jar", "#e9c46a", 0.5))
    D.build()

    # ---- ceiling + lights: neutral key, cool window daylight, mild fill (no orange cast)
    C = Batch("hl_ceiling")
    # the ceiling gets no light from the downward key: a faint glow keeps it an off-white ceiling, not grey void
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), emit_mat("hl_ceiling_m", "#e4e0d8", 0.42))
    for (cx, cy, sx, sy) in ((0, Y0 + 0.3, X1 - X0, 0.6), (X0 + 0.3, (Y0 + Y1) / 2, 0.6, Y1 - Y0),
                             (X1 - 0.3, (Y0 + Y1) / 2, 0.6, Y1 - Y0)):
        C.box((cx, cy, H - 0.3), (sx, sy, 0.6), mat("hl_crown", "#fbfaf6", 0.5))           # crown moulding
    C.cone((0.0, -3.0, H - 0.25), 1.6, 1.2, 0.25, emit_mat("hl_ceiling_light", "#fffaf2", 1.6), sides=16)
    C.cone((13.0, -3.0, H - 0.25), 1.2, 0.9, 0.25, emit_mat("hl_ceiling_light2", "#fffaf2", 1.6), sides=16)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((-1.0, -3.0, H - 0.4), (16.0, 12.0), 1500.0, "#fff6ec", shadow=True)
    K.area_light((13.0, -2.0, H - 0.4), (8.0, 8.0), 500.0, "#fff6ec", shadow=False, square=True)
    K.area_light((8.0, Y0 + 1.0, 6.0), (24.0, 5.0), 320.0, "#e3eeff", shadow=False, rot=(math.radians(90), 0, 0))
    K.area_light((0.0, Y1 - 1.0, 7.0), (30.0, 6.0), 260.0, "#f7f3ee", shadow=False, rot=(math.radians(-90), 0, 0))
