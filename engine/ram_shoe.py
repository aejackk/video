"""The Rick Owens Ramones, lofted from four product photos: low (leather, cream toe), jumbo (high, thick laces),
pony (high, calf hair with a ragged edge) and felt (high, black toe, laces wrapped round the ankle and tied).
The side photo is projected on the walls; laces, eyelets, tongue, inner zip and the shark-tooth sole are modelled.
The v* variants are the Vintage Sneaker ("Rick Owens Vans"): vsuede, vnylon, vleather and vbumper (square rubber toe).
Shoe space: origin on the ground under the ankle, toe toward -Y. Same calls as geo_shoe.py."""
import math
import random

import bpy

from common import link, mesh_from_bm, toon
from geo_shoe import _at, _smooth

VARIANTS = ("low", "jumbo", "pony", "felt", "vsuede", "vnylon", "vleather", "vbumper")
W, H = 1920.0, 1848.0
S = 0.305 / 1892.0
HW = 0.057
GROUND = 1800
BOTTOM = [(18, 1700), (40, 1755), (90, 1785), (150, 1795), (950, 1800), (1200, 1795), (1400, 1765), (1600, 1710), (1780, 1640), (1870, 1570), (1910, 1500)]
SOLETOP = [(18, 1560), (40, 1556), (1000, 1556), (1200, 1545), (1400, 1515), (1550, 1478), (1700, 1432), (1800, 1402), (1860, 1396), (1890, 1410), (1910, 1450)]
LEDGE = [(18, 1668), (1000, 1668), (1300, 1645), (1500, 1602), (1700, 1530), (1910, 1452)]
WIDTH = [(18, 0.0), (22, 0.2), (34, 0.4), (60, 0.58), (110, 0.72), (220, 0.8), (500, 0.82), (850, 0.86), (1150, 0.96), (1400, 1.0), (1580, 0.97), (1700, 0.87), (1770, 0.76), (1820, 0.65), (1860, 0.52), (1885, 0.39), (1900, 0.25), (1907, 0.12), (1910, 0.0)]
TOE = [(1500, 1326), (1600, 1318), (1680, 1322), (1760, 1340), (1820, 1366), (1860, 1392)]
LACE = "#E6DDC9"


def _wid(px):
    """Plan half width: the table, then one smooth round toe."""
    if px <= 1560:
        return _at(WIDTH, px)
    return 0.972 * max(0.0, 1 - ((px - 1560) / 350.0) ** 2.7) ** (1 / 2.1)


SPEC = {
    "low": {"T0": 790, "edge": [(26, 925), (40, 930), (60, 958), (120, 1030), (200, 1110), (300, 1150), (400, 1160), (480, 1135), (560, 1060), (620, 990), (660, 970), (720, 965), (785, 985), (830, 1010), (920, 1085), (1000, 1150), (1080, 1210), (1180, 1272), (1300, 1322), (1400, 1340)],
            "sil": [(780, 905), (830, 940), (920, 1015), (1000, 1092), (1100, 1172), (1250, 1272), (1400, 1326)], "lean": [(925, 70), (1050, 60), (1200, 32), (1400, 4), (1556, 0)],
            "eye": [(728, 1030), (845, 1095), (960, 1175), (1075, 1245), (1185, 1308), (1300, 1360)], "er": 0.0036, "lw": 0.0078, "lt": 0.002, "lace": LACE,
            "tongue": [(960, 1060, 860, 1090, 0.030), (860, 960, 700, 1030, 0.031), (800, 905, 590, 1000, 0.031), (740, 868, 535, 965, 0.031), (690, 838, 550, 900, 0.029), (645, 816, 590, 850, 0.024)], "roll": 0.0018, "zip": None},
    "jumbo": {"T0": 762, "edge": [(26, 478), (60, 488), (130, 494), (380, 498), (480, 480), (560, 445), (640, 425), (700, 445), (745, 520), (765, 610), (800, 750), (865, 900), (960, 1032), (1070, 1152), (1190, 1252), (1330, 1325), (1420, 1338)],
              "sil": [(745, 470), (800, 640), (850, 790), (930, 905), (1010, 1005), (1120, 1122), (1250, 1232), (1380, 1300)], "lean": [(480, 62), (850, 62), (1200, 30), (1400, 4), (1556, 0)],
              "eye": [(645, 575), (700, 735), (770, 905), (855, 1040), (965, 1165), (1085, 1275), (1225, 1355)], "er": 0.0066, "lw": 0.0175, "lt": 0.0062, "lace": "#BDB0A2",
              "tongue": [(960, 950, 860, 980, 0.030), (850, 780, 690, 800, 0.032), (795, 620, 640, 640, 0.033), (755, 480, 620, 500, 0.034), (735, 390, 625, 400, 0.033), (715, 300, 640, 312, 0.030), (695, 262, 660, 268, 0.024)], "roll": 0.0016, "zip": ((318, 505), (490, 1535)), "vents": ((640, 1425), (760, 1425))},
    "pony": {"T0": 762, "edge": [(26, 530), (60, 552), (150, 582), (300, 590), (450, 575), (560, 545), (640, 520), (700, 545), (740, 620), (775, 760), (820, 890), (880, 995), (960, 1098), (1050, 1195), (1180, 1295), (1300, 1340), (1420, 1346)],
             "sil": [(745, 470), (825, 610), (862, 800), (900, 940), (985, 1085), (1100, 1222), (1250, 1322), (1400, 1340)], "lean": [(530, 88), (900, 100), (1100, 86), (1300, 38), (1480, 4), (1556, 0)],
             "eye": [(655, 652), (713, 805), (780, 965), (856, 1095), (970, 1210), (1103, 1312), (1245, 1372)], "er": 0.0036, "lw": 0.0078, "lt": 0.0018, "lace": LACE,
             "tongue": [(960, 1000, 860, 1030, 0.030), (860, 800, 690, 830, 0.032), (820, 620, 620, 650, 0.033), (775, 470, 575, 490, 0.034), (750, 390, 560, 400, 0.034), (730, 320, 580, 330, 0.032)], "roll": 0.0016, "zip": ((330, 598), (490, 1540)), "vents": ((640, 1450), (770, 1450)), "hair": True},
    "felt": {"T0": 700, "edge": [(26, 468), (100, 488), (200, 505), (330, 485), (420, 452), (540, 435), (600, 470), (640, 560), (690, 700), (755, 850), (830, 980), (920, 1080), (1030, 1180), (1150, 1268), (1280, 1326), (1400, 1338)],
             "sil": [(650, 470), (705, 630), (765, 780), (835, 915), (930, 1030), (1040, 1135), (1170, 1228), (1300, 1298), (1420, 1325)], "lean": [(468, 26), (700, 52), (1000, 62), (1250, 28), (1450, 4), (1556, 0)],
             "eye": [(575, 575), (610, 725), (665, 865), (745, 1000), (850, 1115), (970, 1215), (1100, 1310), (1240, 1370)], "er": 0.0036, "lw": 0.0085, "lt": 0.0019, "lace": LACE,
             "tongue": [(900, 960, 780, 990, 0.030), (760, 740, 600, 780, 0.031), (690, 570, 520, 600, 0.033), (610, 450, 450, 480, 0.033), (540, 385, 400, 410, 0.031), (480, 352, 420, 362, 0.024)], "roll": 0.0022, "zip": ((275, 510), (485, 1545)), "vents": ((635, 1465), (780, 1465)), "wrap": True},
    "vsuede": {'T0': 887, 'edge': [(26, 1112), (65, 1077), (115, 1046), (186, 1077), (267, 1117), (368, 1133), (480, 1122), (571, 1073), (642, 1008), (693, 972), (743, 960), (829, 979), (931, 1050), (1017, 1115), (1113, 1182), (1199, 1232), (1316, 1276), (1412, 1302)], 'sil': [(804, 927), (865, 946), (966, 1018), (1068, 1091), (1189, 1175), (1311, 1244), (1412, 1287), (1513, 1290)], 'toe': [(1534, 1289), (1615, 1281), (1706, 1270), (1757, 1275), (1817, 1313), (1863, 1377), (1866, 1388)], 'lean': [(1047, 85), (1172, 50), (1302, 16), (1452, 4), (1552, 0)], 'eye': [(829, 1013), (931, 1082), (1017, 1148), (1113, 1215), (1199, 1263), (1316, 1306)], 'er': 0, 'lw': 0.0108, 'lt': 0.003, 'lace': '#DDD6C8', 'tongue': [(974, 1029, 874, 1059, 0.03), (874, 948, 714, 1018, 0.031), (809, 915, 614, 1011, 0.031), (759, 898, 559, 1047, 0.031), (709, 921, 574, 981, 0.029), (664, 897, 612, 931, 0.024)], 'roll': 0.0022, 'zip': None, 'dark': True, 'sole': '#F1EFEA'},
    "vnylon": {'T0': 859, 'edge': [(26, 1223), (71, 1169), (131, 1147), (223, 1169), (334, 1195), (446, 1203), (537, 1178), (608, 1137), (669, 1108), (730, 1100), (801, 1106), (878, 1139), (953, 1179), (1028, 1221), (1105, 1257), (1182, 1291), (1261, 1328), (1343, 1358), (1420, 1387)], 'sil': [(771, 1061), (872, 1094), (973, 1146), (1095, 1210), (1217, 1275), (1339, 1332), (1420, 1375), (1501, 1395)], 'toe': [(1541, 1384), (1623, 1355), (1704, 1338), (1765, 1340), (1805, 1358), (1851, 1394), (1866, 1388)], 'lean': [(1153, 90), (1233, 52), (1333, 20), (1453, 3), (1558, 0)], 'eye': [(801, 1130), (878, 1170), (953, 1209), (1028, 1253), (1105, 1289), (1182, 1322), (1261, 1358), (1343, 1386)], 'er': 0.004, 'lw': 0.0088, 'lt': 0.0024, 'lace': '#EADCC8', 'tongue': [(941, 1135, 841, 1165, 0.03), (841, 1079, 681, 1149, 0.031), (776, 1049, 581, 1145, 0.031), (708, 1023, 508, 1207, 0.031), (658, 1081, 523, 1141, 0.029), (613, 1057, 561, 1091, 0.024)], 'roll': 0.0022, 'zip': None, 'dark': True, 'sole': '#F1E6D0'},
    "vleather": {'T0': 865, 'edge': [(26, 1178), (66, 1115), (118, 1090), (191, 1148), (295, 1191), (379, 1194), (483, 1171), (567, 1117), (630, 1064), (682, 1021), (734, 1004), (807, 1035), (880, 1069), (953, 1110), (1026, 1143), (1110, 1174), (1193, 1208), (1273, 1245), (1365, 1275), (1444, 1294)], 'sil': [(776, 982), (880, 1016), (985, 1064), (1110, 1112), (1235, 1169), (1350, 1218), (1444, 1256), (1528, 1261)], 'toe': [(1569, 1260), (1653, 1256), (1736, 1279), (1789, 1312), (1830, 1360), (1862, 1416), (1866, 1388)], 'lean': [(1108, 86), (1188, 48), (1318, 20), (1468, 5), (1548, 0)], 'eye': [(807, 1067), (880, 1101), (953, 1142), (1026, 1175), (1110, 1204), (1193, 1238), (1273, 1275), (1365, 1305)], 'er': 0, 'lw': 0.0108, 'lt': 0.003, 'lace': '#DCD2BF', 'tongue': [(946, 1052, 846, 1082, 0.03), (846, 1000, 686, 1070, 0.031), (781, 970, 586, 1066, 0.031), (678, 927, 478, 1196, 0.031), (628, 1070, 493, 1130, 0.029), (583, 1046, 531, 1080, 0.024)], 'roll': 0.0022, 'zip': None, 'dark': True, 'sole': '#EDE0C8'},
    "vbumper": {'T0': 894, 'edge': [(26, 1200), (72, 1141), (137, 1127), (247, 1171), (389, 1202), (530, 1179), (618, 1134), (683, 1074), (738, 1038), (782, 1044), (836, 1064), (928, 1106), (1007, 1143), (1087, 1184), (1164, 1221), (1245, 1256), (1323, 1289), (1404, 1317), (1469, 1326)], 'sil': [(792, 1012), (924, 1066), (1033, 1122), (1153, 1182), (1317, 1259), (1448, 1308), (1535, 1317)], 'toe': [(1579, 1308), (1666, 1284), (1753, 1276), (1797, 1298), (1830, 1338), (1863, 1387), (1866, 1388)], 'lean': [(1150, 60), (1270, 36), (1370, 12), (1470, 3), (1550, 0)], 'eye': [(836, 1088), (928, 1134), (1007, 1171), (1087, 1212), (1164, 1249), (1245, 1286), (1323, 1319), (1404, 1353)], 'er': 0.0044, 'lw': 0.0088, 'lt': 0.0024, 'lace': '#ECE7DC', 'tongue': [(962, 1091, 862, 1121, 0.03), (862, 1036, 702, 1106, 0.031), (797, 1000, 602, 1096, 0.031), (783, 1001, 583, 1116, 0.031), (733, 990, 598, 1050, 0.029), (688, 966, 636, 1000, 0.024)], 'roll': 0.0022, 'zip': None, 'dark': True, 'sole': '#F4F1EA', 'bumper': True},
}


def _mat(key, img, rough, fallback, bump, clamp=True):
    key = f"ram_{key}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    import props as P
    path = P._logo_img(f"ram-{img}")
    if not path:
        return toon(fallback, pattern="leather", rough=rough, name=key)
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    if clamp:
        t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bw = nt.nodes.new("ShaderNodeBump")
    bw.inputs["Strength"].default_value = bump
    bw.inputs["Distance"].default_value = 0.003
    nt.links.new(t.outputs["Color"], bw.inputs["Height"])
    nt.links.new(bw.outputs["Normal"], b.inputs["Normal"])
    c = fallback.lstrip("#")
    m.diffuse_color = tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    return m


def _mesh(variant, inner=1):
    key = f"rammesh_{variant}{inner}"
    if key in bpy.data.meshes:
        return bpy.data.meshes[key]
    import bmesh
    from mathutils import Vector
    Q = SPEC[variant]
    toe_ = Q.get("toe", TOE)
    EDGE, SIL, T0 = Q["edge"] + [(x, z + 10) for x, z in toe_], Q["sil"] + toe_, Q["T0"]
    dark = Q.get("dark")
    bump = Q.get("bumper")
    rnd = random.Random(7)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    uvs = {}

    def P3(px, pz, x):
        return Vector((x, 0.088 - (px - 18) * S, (GROUND - pz) * S))

    def vert(px, pz, x, uv=None):
        v = bm.verts.new(P3(px, pz, x))
        uvs[v] = uv or (px / W, 1 - pz / H)
        return v

    def quad(vs, mi, smooth=True):
        if len(set(vs)) < 3:
            return
        f = bm.faces.new(vs)
        f.material_index, f.smooth = mi, smooth
        for lp in f.loops:
            lp[uvl].uv = uvs[lp.vert]

    hide = lambda px, x: (px / 700.0, x / (700.0 * S) + 0.5)
    # ---- sole: stitched rand, ledge, lower half with saw teeth
    xs = set([18, 20, 23, 28, 34, 44, 60, 84, 1850, 1860, 1870, 1878, 1885, 1892, 1897, 1901, 1905, 1908, 1910] + list(range(110, 1870, 30)))
    for k in range(3, 29):
        xs |= {k * 63, k * 63 + 6, k * 63 + 10}
    prev, last = None, 0
    for px in sorted(xs | set(range(1700, 1904, 9))):
        hw, zt, zb, zl = _wid(px) * HW * 1.03, _at(SOLETOP, px), _at(BOTTOM, px), _at(LEDGE, px)
        q = ((px - 189) % 63) / 63.0 if 189 <= px <= 1800 else 0.0
        zc = zb - (40 * max(0.0, (q - 0.09) / 0.91) if q > 0.09 else 40 * (0.09 - q) / 0.09 if 189 < px else 0)
        if bump:  # square rubber blocks standing proud at the toe and heel
            hw = HW * 1.03 * (_wid(px) if px < 1430 else 0.985 * max(0.0, 1 - ((px - 1430) / 480.0) ** 9) ** (1 / 5))
            if px > 1436 or px < 96:
                hw += 0.0035 * min(1.0, hw / 0.03)
        out = lambda d: hw + d * min(1.0, hw / 0.02)
        ring = [(out(-0.008), zt + 3), (out(-0.0012), zt), (out(0.0), zt + 10), (out(-0.0012), zl - 22), (out(0.003), zl - 4), (out(0.0032), zl + 5), (out(-0.0002), zl + 24), (out(-0.0004), zb - 38), (out(-0.003), zc)]
        n = len(ring) * 2
        cur = [vert(px, z, max(0.0, x)) for x, z in ring] + [vert(px, z, -max(0.0, x)) for x, z in reversed(ring)]
        if prev:
            for i in range(n):
                quad([prev[i], cur[i], cur[(i + 1) % n], prev[(i + 1) % n]], (2 if 195 <= (px + last) / 2 <= 1800 and ((px + last) / 2 - 189) % 63 < 10 else 3) if i == 8 else 0, smooth=i not in (8, 7, 9))
        prev, last = cur, px
    # ---- upper: columns from heel to toe, leaning in at the back like the photo
    NO, NI = 30, 8
    ux = sorted(set([26, 28, 31, 35, 40, 47, 56, 68, 84, 104, 130, 160] + list(range(190, 1820, 24)) + [T0 - 20, T0 - 8, T0, T0 + 10, T0 + 22, 1493, 1507] + list(range(1700, 1884, 9))))
    rows, walls = [], []
    for u in ux:
        w_, ze, zs = _wid(u) * HW * 0.965, _at(EDGE, u), _at(SOLETOP, u) + 6
        ze = min(ze, zs - 4)
        if dark and u > 1790:  # rounded end that stays inside the rubber lip
            w_ *= math.sqrt(max(0.0, 1 - ((u - 1790) / 76.0) ** 2))
        if u < 60:
            w_ = HW * 0.965 * 0.58 * math.sqrt(max(0.0, 1 - ((60 - u) / 34.0) ** 2))
        ankle = min(1.0, max(0.0, (1250 - u) / 500))
        cap = min(1.0, max(0.0, (u - 1300) / 200))
        half = []
        PX = lambda pz: u + _at(Q["lean"], pz) * max(0.0, 1 - (u - 26) / 600)
        for i in range(NO + 1):
            t = i / NO
            pz = zs + (ze - zs) * t
            hgt = min(1.0, max(0.0, (1550 - pz) / 1000))
            slim = 1 - (0.27 * math.sin(min(1.0, hgt * 1.25) * math.pi / 2) - 0.03 * max(0, hgt - 0.6)) * ankle
            low = 1 - (1 - ankle) * (0.42 - 0.08 * cap) * t ** 2.6
            bulge = 0.0016 * math.sin(math.pi * min(1.0, (1550 - pz) / 330)) * (1 - ankle) if pz > 1220 else 0
            x = max(0.0, w_ * slim * low + bulge * min(1.0, w_ / 0.015))
            half.append((PX(pz), pz, x, (min(PX(pz), 1846) / W, 1 - min(pz, _at(SOLETOP, min(u, 1846)) - 7) / H) if dark else None, 0))
            walls.append((PX(pz), pz, x))
        ex, zc = half[-1][2], min(_at(SIL, u), ze)
        for i in range(1, NI + 1):
            t = i / NI
            if u >= T0:
                k = min(1.0, max(0.0, (u - 1240) / 240))
                s_ = math.sin(t * math.pi / 2)
                x = ex * ((1 - t) * (1 - k) + (math.cos(t * math.pi / 2) if t < 1 else 0.0) * k)
                half.append((u, ze + 10 * (1 - t) * (1 - k) + (zc - ze) * (s_ ** 0.8 * (1 - k) + s_ * k), x, hide(u, x), (1 if dark else 3) if u >= 1500 else 1))
            else:
                r = Q["roll"]
                if t <= 0.5:
                    a = t * 2 * math.pi
                    half.append((PX(ze), ze - r / S * 0.7 * math.sin(a), max(0.0, ex - r * (1 - math.cos(a))), hide(u, a * 0.004), 1))
                else:
                    q = (t - 0.5) * 2
                    pz = ze + (1400 - ze) * min(1.0, q * 1.2)
                    half.append((PX(pz), pz, max(0.0, ex - r * 2.1) * (1 if t < 0.95 else 0.0), hide(u, 0.01 + q * 0.05), 2))
        rows.append(([vert(a, z, x, uv) for a, z, x, uv, _ in half], [vert(a, z, -x, uv) for a, z, x, uv, _ in half], [m for *_, m in half]))
    for (ra, la, ma), (rb, lb, mb) in zip(rows, rows[1:]):
        for i in range(NO + NI):
            mi = ma[i + 1] if i >= NO else 0
            quad([ra[i], rb[i], rb[i + 1], ra[i + 1]], mi)
            quad([la[i], la[i + 1], lb[i + 1], lb[i]], mi)
    r, l, _ = rows[-1]
    for i in range(NO + NI):
        quad([r[i], r[i + 1], l[i + 1], l[i]], 1 if dark else 3)

    def wall(px, pz):
        """Half width of the upper there, to seat laces, eyelets and zip on it."""
        near = sorted(walls, key=lambda w: (w[0] - px) ** 2 + (w[1] - pz) ** 2)[:4]
        ws = [1 / (1 + (a - px) ** 2 + (b - pz) ** 2) for a, b, _ in near]
        return sum(w * n[2] for w, n in zip(ws, near)) / sum(ws)
    # ---- tongue: curved slab standing out of the throat
    st = Q["tongue"]
    fine = [tuple(a + (b - a) * q / 4 for a, b in zip(s0, s1)) for s0, s1 in zip(st, st[1:]) for q in range(4)] + [st[-1]]
    prev = None
    for fx, fz, bx, bz, hw in fine:
        cur = []
        for side in (0, 1):
            for i in range(13):
                a = (i / 6 - 1) * (1 if side == 0 else -1)
                c = abs(a) ** 2.4
                in_ = 22 * (1 - abs(a) ** 6) + 10
                v = bm.verts.new(P3(fx + (bx - fx) * c - (in_ if side else 0), fz + (bz - fz) * c + (6 if side else 0), a * hw))
                uvs[v] = hide(fz, a * hw)
                cur.append(v)
        if prev:
            for i in range(26):
                quad([prev[i], cur[i], cur[(i + 1) % 26], prev[(i + 1) % 26]], 1)
        else:
            quad(cur, 1)
        prev = cur
    quad(prev, 1)

    def strap(pts, w, th, mi, up, crown=1.25):
        pv = None
        for i, p in enumerate(pts):
            p = Vector(p)
            d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
            uu = Vector(up(p, i) if callable(up) else up)
            sd = d.cross(uu).normalized()
            n = sd.cross(d).normalized()
            cur = []
            for a, b in ((-1, -0.8), (-1, 0.6), (-0.55, crown), (0.55, crown), (1, 0.6), (1, -0.8)):
                v = bm.verts.new(p + sd * a * w / 2 + n * b * th / 2)
                uvs[v] = (0.5 + a * 0.1, i * 0.12)
                cur.append(v)
            if pv:
                for j in range(6):
                    quad([pv[j], cur[j], cur[(j + 1) % 6], pv[(j + 1) % 6]], mi)
            else:
                quad(cur, mi)
            pv = cur
        quad(pv, mi)

    def ring(px, pz, sg, r_, mi=6):
        """Metal eyelet lying on the wall, dark hole in the middle."""
        x = wall(px, pz)
        dn = (wall(px, pz - 25) - wall(px, pz + 25)) / (50 * S)
        c = Vector((sg * (x + 0.0006), *P3(px, pz, 0)[1:]))
        uz = Vector((sg * dn, 0, 1)).normalized()
        uy = Vector((0, 1, 0))
        n = Vector((sg, 0, -dn)).normalized()
        prof = [(r_, 0.0), (r_ * 0.86, 0.0011), (r_ * 0.66, 0.0009), (r_ * 0.58, 0.0)]
        last = None
        rings = []
        for q in range(16):
            a = q * math.pi / 8
            rings.append([bm.verts.new(c + (uy * math.cos(a) + uz * math.sin(a)) * rr + n * h) for rr, h in prof])
            for v in rings[-1]:
                uvs[v] = (0, 0)
        for q in range(16):
            for j in range(3):
                quad([rings[q][j], rings[(q + 1) % 16][j], rings[(q + 1) % 16][j + 1], rings[q][j + 1]], mi)
        quad([rg[3] for rg in rings], 2, False)
    # ---- eyelets and laces
    sil = [(x, _at(SIL, x)) for x in range(SIL[0][0], 1480, 8)]
    LW, LT = Q["lw"], Q["lt"]
    E = Q["eye"]
    bars = []
    for k, (px, pz) in enumerate(E):
        for sg in (1, -1):
            if Q["er"]:
                ring(px, pz, sg, Q["er"])
        if Q.get("wrap") and k == 0:
            bars.append(None)
            continue
        cx, cz = min(sil, key=lambda p: (p[0] - px) ** 2 + (p[1] - pz + 22) ** 2)
        bars.append((px, pz, cx, cz))

    def bar(a, b, rise, flat):
        """Lace from eyelet a on one side, over the tongue, to eyelet b on the other."""
        (ax, az, acx, acz), (bx, bz, bcx, bcz) = a, b
        xa, xb = wall(ax, az) + LT * 0.6, wall(bx, bz) + LT * 0.6
        mid = (Vector(P3((acx + bcx) / 2, (acz + bcz) / 2, 0)))
        nn = Vector((0, -(acz - az) * -S - 0.004, (acx - ax) * S * 0.6 + 0.004))
        nn = Vector((0, -0.7, 0.71))
        pts = []
        for i in range(17):
            t = i / 16
            ang = math.pi * t
            c_ = math.cos(ang)
            u_ = 1 - abs(c_) ** 3.2
            side = Vector(P3(ax + 9 + (bx - ax) * t, az - 5 + (bz - az) * t, 0))
            p = side.lerp(mid, u_)
            p.x = (xa if c_ > 0 else xb) * math.copysign(abs(c_) ** 0.8, c_)
            pts.append(p + nn * (rise * u_))
        e = pts[0].copy()
        strap(pts, flat[0], flat[1], 4, lambda p, i: (math.copysign(2.2 * abs(math.cos(math.pi * i / 16)) ** 2.5, p.x), -0.62, 0.62))
    for k, b in enumerate(bars):
        if not b:
            continue
        nx = bars[k + 1] if k + 1 < len(bars) else None
        if nx and variant in ("low", "felt"):  # the crossing runs that show between the bars
            bar(b, nx, 0.0012, (LW * 0.8, LT * 0.7))
        bar(b, b, 0.0036 + LT * 0.8, (LW, LT))
    if Q.get("wrap"):  # the felt pair: twice round the ankle, knot and bow hanging in front
        for z0, d in ((690, 0.0012), (745, 0.0014)):
            loop = []
            for i in range(41):
                t = i / 40
                e_ = abs(2 * t - 1)
                px = 660 - (660 - 80) * (1 - e_ ** 1.35)
                zz = z0 - 95 * e_ ** 1.6
                sg = 1 if t < 0.5 else -1
                x = wall(px, zz) + d * 1.4
                v = Vector(P3(px, zz, sg * x))
                if px < 120:
                    v.x *= max(0.0, (px - 80) / 40) ** 0.5
                    v.y = P3(74, zz, 0).y + 0.0035 * (1 - (px - 80) / 40)
                loop.append(v)
            strap(loop, LW, LT, 4, lambda p, i: (p.x, 0.9 * (p.y - 0.035) if p.y > 0.05 else 0, 0.0001))
        kn = P3(705, 600, 0) + Vector((0, -0.007, 0.003))
        strap([P3(655, 590, 0.03), kn + Vector((0.012, 0.002, 0)), kn, kn + Vector((-0.012, 0.002, 0)), P3(655, 590, -0.03)], LW, LT, 4, (0, -1, 0.3))
        for a in range(3):
            strap([kn + Vector((0.009 * math.cos(q), -0.006 * math.sin(q), 0.004 * math.sin(q * 2 + a) + (a - 1) * 0.003)) for q in (i * math.pi / 5 for i in range(11))], LW * 0.8, LT * 1.3, 4, lambda p, i: (p - kn) + Vector((0, -0.001, 0.0001)))
        for sg in (1, -1):
            lp = [(0, 0, 0), (0.016, -0.01, 0.002), (0.028, -0.014, -0.012), (0.033, -0.017, -0.036), (0.028, -0.019, -0.054), (0.021, -0.02, -0.056), (0.018, -0.018, -0.042), (0.012, -0.012, -0.016), (0.003, -0.005, -0.002)]
            strap(_smooth([kn + Vector((sg * x, y, z)) for x, y, z in lp]), LW, LT, 4, lambda p, i: (0.35 * sg, -1, 0.15))
            tl = [(0, -0.002, 0.002), (0.01, -0.014, 0.0), (0.016, -0.026, -0.022), (0.02, -0.036, -0.05), (0.024, -0.046, -0.078 - 0.012 * sg)]
            strap(_smooth([kn + Vector((sg * x, y, z)) for x, y, z in tl]), LW, LT, 4, lambda p, i: (0.35 * sg, -1, 0.2))
    # ---- zip on the inner ankle and the two vent holes
    if Q["zip"]:
        (ax, az), (bx, bz) = Q["zip"]
        zp = []
        for i in range(31):
            t = i / 30
            px, pz = ax + (bx - ax) * t, az + (bz - az) * t
            zp.append(P3(px, pz, inner * (wall(px, pz) + 0.0005)))
        strap(zp, 0.0135, 0.0012, 5, (inner, 0, 0))
        for a, b in zip(zp, zp[1:]):
            for q in range(4):
                c = a.lerp(b, q / 4) + Vector((inner * 0.0011, 0, 0))
                sd = 1 if q % 2 else -1
                strap([c + Vector((0, -sd * 0.0008, 0)), c + Vector((0, sd * 0.0034, 0))], 0.0011, 0.0014, 6, (inner, 0, 0))
        c = zp[0] + Vector((inner * 0.003, 0, -0.004))
        strap([c + Vector((0, 0, 0.007)), c + Vector((0, 0, -0.008))], 0.0085, 0.0035, 6, (inner, 0, 0))
        strap([c + Vector((inner * 0.002, 0, -0.005)), c + Vector((inner * 0.0035, 0, -0.018)), c + Vector((inner * 0.0028, 0, -0.036))], 0.0066, 0.0018, 6, (inner, 0, 0))
        for px, pz in Q["vents"]:
            ring(px, pz, inner, 0.0042)
    if Q.get("hair"):  # ragged calf hair along the collar and round the tongue
        def tuft(p, d, L):
            sd = d.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.2))).normalized() * 0.0007
            tip = p + d * L + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * L * 0.35
            vs = [bm.verts.new(q) for q in (p - sd, p + sd, tip)]
            for v in vs:
                uvs[v] = (0.4, 0.4)
            quad(vs, 1)
        for _ in range(420):
            u = rnd.uniform(40, 640)
            ze = _at(EDGE, u)
            px = u + _at(Q["lean"], ze) * max(0.0, 1 - (u - 26) / 600)
            tuft(P3(px, ze + 4, rnd.choice((-1, 1)) * (wall(px, ze) - 0.0008)), Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.2, 0.7), 1)).normalized(), rnd.uniform(0.004, 0.011))
        for _ in range(420):
            k = rnd.randrange(8, len(fine))
            fx, fz, bx, bz, hw = fine[k]
            a = rnd.uniform(-1, 1) if k > len(fine) - 3 else rnd.choice((-1, 1)) * rnd.uniform(0.85, 1)
            c = abs(a) ** 2.4
            tuft(P3(fx + (bx - fx) * c - 6, fz + (bz - fz) * c, a * hw), Vector((a * 0.5, 0.25, 1 if k > len(fine) - 3 else 0.35)).normalized(), rnd.uniform(0.004, 0.012))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_from_bm(bm, key)
    me = ob.data if hasattr(ob, "data") else ob
    if hasattr(ob, "data"):
        bpy.data.objects.remove(ob)
    me.name = key
    idx = [q.material_index for q in me.polygons]
    me.materials.clear()
    rough = {"low": 0.34, "jumbo": 0.7, "pony": 0.5, "felt": 0.95, "vsuede": 0.97, "vnylon": 0.6, "vleather": 0.36, "vbumper": 0.9}[variant]
    toe = _mat("felt_hide", "felt-hide", rough, "#17171A", 0.5, False) if variant == "felt" else toon(Q.get("sole", "#EFE8D6"), rough=0.45, name="ram_toe" + Q.get("sole", ""))
    for m in (_mat(variant, variant, rough, "#17171A", 0.35), _mat(variant + "_hide", variant + "-hide", rough, "#17171A", 0.5, False), toon("#121214", pattern="canvas", rough=0.95, name="ram_lin"), toe,
              toon(Q["lace"], pattern="canvas", rough=0.95, contrast=0.3, scale=2.2, name=f"ram_lace{variant}"), toon("#121214", pattern="canvas", rough=0.9, name="ram_tape"), toon("#D2D5D9", metallic=1.0, rough=0.24, name="ram_metal")):
        me.materials.append(m)
    for q, i in zip(me.polygons, idx):
        q.material_index = i
    me.use_fake_user = True
    return me


def build(prefix, x, coll, k=1.0, variant="jumbo", outer=1):
    """One shoe at (x, 0, 0). Returns the list of objects, like geo_shoe.build."""
    ob = bpy.data.objects.new(f"{prefix}_ram", _mesh(variant if variant in VARIANTS else "jumbo", 1 if x < 0 else -1))
    link(ob, coll)
    ob.location = (x, 0, 0)
    ob.scale = (k, k, k)
    return [ob]


def pair(coll, name, variant, loc, yaw=0.0, k=1.0, gap=0.07, splay=4.0, tilt=0.0):
    root = bpy.data.objects.new(name, None)
    link(root, coll)
    for sd in (-1, 1):
        o = build(f"{name}{sd}", sd * gap * k, coll, k=k, variant=variant)[0]
        o.rotation_euler = (0, 0, math.radians(sd * splay))
        o.location.y = 0.05 * k
        o.parent = root
    root.location = loc
    root.rotation_euler = (math.radians(tilt), 0, math.radians(yaw))
    return root


def single(coll, name, variant, loc, rot=(0, 0, 0), k=1.0):
    o = build(name, 0, coll, k=k, variant=variant)[0]
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o
