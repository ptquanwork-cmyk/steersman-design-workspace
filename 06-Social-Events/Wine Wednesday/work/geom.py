# Shared geometry for hero.py (full-res coords of SOURCE photo #6, 1708x2560)
import numpy as np
CX = 1421  # pink glass axis
# bowl outline: (y, left_x, right_x)
BOWL = [(945,1352,1503),(960,1343,1509),(1000,1330,1520),(1050,1313,1532),(1090,1307,1535),
        (1125,1312,1530),(1160,1335,1510),(1185,1370,1475),(1197,1405,1437)]
STEM = (1405, 1437, 1195, 1236)  # x0,x1,y0,y1
FOOT = (1420, 1252, 76, 30)      # cx, cy, a, b
SURF = (1422, 1026, 102, 19)     # liquid surface ellipse
# table top edge (x, y) across the frame
EDGE = [(0,1690),(60,1600),(130,1480),(200,1400),(250,1322),(350,1285),(450,1245),(500,1225),(550,1207),
        (780,1152),(850,1142),(1000,1135),(1150,1133),(1300,1140),(1400,1158),(1560,1200),(1708,1278)]
def edge_y(x): return np.interp(x, [p[0] for p in EDGE], [p[1] for p in EDGE])
def bowl_poly():
    return [(l, y) for y, l, r in BOWL] + [(r, y) for y, l, r in reversed(BOWL)]
