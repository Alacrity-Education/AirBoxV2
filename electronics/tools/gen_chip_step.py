#!/usr/bin/env python3
"""Generate a simple STEP (AP214) chip model: black rectangular body + one grey pin-1 dot.
Usage: gen_chip_step.py out.step W L H dot_x dot_y dot_r   (mm; model coords, y up; body centred, z 0..H)
"""
import math, sys

class Step:
    def __init__(self): self.e = []
    def add(self, s):
        self.e.append(s); return len(self.e)
    def ref(self, i): return "#%d" % i

def build(out, W, L, H, dx, dy, dr, n=24):
    st = Step(); add = st.add
    def pt(x, y, z): return add("CARTESIAN_POINT('',(%.6f,%.6f,%.6f))" % (x, y, z))
    def dirn(x, y, z): return add("DIRECTION('',(%.6f,%.6f,%.6f))" % (x, y, z))
    def prism(poly, z0, z1):
        """Convex polygon (CCW, seen from +z) extruded z0..z1 -> list of ADVANCED_FACE ids."""
        k = len(poly)
        vb = [add("VERTEX_POINT('',#%d)" % pt(x, y, z0)) for x, y in poly]
        vt = [add("VERTEX_POINT('',#%d)" % pt(x, y, z1)) for x, y in poly]
        def edge(va, vb_, pa, pb):
            d = (pb[0]-pa[0], pb[1]-pa[1], pb[2]-pa[2]); L = math.sqrt(sum(c*c for c in d))
            line = add("LINE('',#%d,#%d)" % (pt(*pa), add("VECTOR('',#%d,%.6f)" % (dirn(*[c/L for c in d]), L))))
            return add("EDGE_CURVE('',#%d,#%d,#%d,.T.)" % (va, vb_, line))
        eb = [edge(vb[i], vb[(i+1) % k], poly[i]+(z0,), poly[(i+1) % k]+(z0,)) for i in range(k)]
        et = [edge(vt[i], vt[(i+1) % k], poly[i]+(z1,), poly[(i+1) % k]+(z1,)) for i in range(k)]
        ev = [edge(vb[i], vt[i], poly[i]+(z0,), poly[i]+(z1,)) for i in range(k)]
        def face(oes, origin, normal, xdir):
            loop = add("EDGE_LOOP('',(%s))" % ",".join("#%d" % add("ORIENTED_EDGE('',*,*,#%d,.%s.)" % (e, "T" if f else "F")) for e, f in oes))
            ax = add("AXIS2_PLACEMENT_3D('',#%d,#%d,#%d)" % (pt(*origin), dirn(*normal), dirn(*xdir)))
            pl = add("PLANE('',#%d)" % ax)
            return add("ADVANCED_FACE('',(#%d),#%d,.T.)" % (add("FACE_OUTER_BOUND('',#%d,.T.)" % loop), pl))
        faces = []
        # bottom (normal -z): traverse bottom edges reversed
        faces.append(face([(eb[i], False) for i in reversed(range(k))], poly[0]+(z0,), (0, 0, -1), (1, 0, 0)))
        faces.append(face([(et[i], True) for i in range(k)], poly[0]+(z1,), (0, 0, 1), (1, 0, 0)))
        for i in range(k):
            j = (i+1) % k
            ex, ey = poly[j][0]-poly[i][0], poly[j][1]-poly[i][1]; l = math.hypot(ex, ey)
            nrm = (ey/l, -ex/l, 0)   # outward for CCW polygon
            faces.append(face([(eb[i], True), (ev[j], True), (et[i], False), (ev[i], False)],
                              poly[i]+(z0,), nrm, (ex/l, ey/l, 0)))
        return faces
    def solid(name, faces):
        shell = add("CLOSED_SHELL('',(%s))" % ",".join("#%d" % f for f in faces))
        return add("MANIFOLD_SOLID_BREP('%s',#%d)" % (name, shell))
    def style(item, r, g, b):
        col = add("COLOUR_RGB('',%.4f,%.4f,%.4f)" % (r, g, b))
        fs = add("FILL_AREA_STYLE_COLOUR('',#%d)" % col)
        fa = add("FILL_AREA_STYLE('',(#%d))" % fs)
        sf = add("SURFACE_STYLE_FILL_AREA(#%d)" % fa)
        ss = add("SURFACE_SIDE_STYLE('',(#%d))" % sf)
        su = add("SURFACE_STYLE_USAGE(.BOTH.,#%d)" % ss)
        ps = add("PRESENTATION_STYLE_ASSIGNMENT((#%d))" % su)
        return add("STYLED_ITEM('',(#%d),#%d)" % (ps, item))
    body = solid("body", prism([(-W/2, -L/2), (W/2, -L/2), (W/2, L/2), (-W/2, L/2)], 0, H))
    dot = solid("pin1_dot", prism([(dx+dr*math.cos(2*math.pi*i/n), dy+dr*math.sin(2*math.pi*i/n)) for i in range(n)], H, H+0.01))
    # context / product boilerplate
    app = add("APPLICATION_CONTEXT('automotive design')")
    add("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#%d)" % app)
    pc = add("PRODUCT_CONTEXT('',#%d,'mechanical')" % app)
    prod = add("PRODUCT('chip','chip','',(#%d))" % pc)
    pdf = add("PRODUCT_DEFINITION_FORMATION('','',#%d)" % prod)
    dc = add("PRODUCT_DEFINITION_CONTEXT('part definition',#%d,'design')" % app)
    pd = add("PRODUCT_DEFINITION('design','',#%d,#%d)" % (pdf, dc))
    pds = add("PRODUCT_DEFINITION_SHAPE('','',#%d)" % pd)
    lu = add("(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))")
    au = add("(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))")
    su = add("(NAMED_UNIT(*)SI_UNIT($,.STERADIAN.)SOLID_ANGLE_UNIT())")
    un = add("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-05),#%d,'distance_accuracy_value','')" % lu)
    ctx = add("(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#%d))GLOBAL_UNIT_ASSIGNED_CONTEXT((#%d,#%d,#%d))REPRESENTATION_CONTEXT('',''))" % (un, lu, au, su))
    ax = add("AXIS2_PLACEMENT_3D('',#%d,#%d,#%d)" % (pt(0, 0, 0), dirn(0, 0, 1), dirn(1, 0, 0)))
    rep = add("ADVANCED_BREP_SHAPE_REPRESENTATION('',(#%d,#%d,#%d),#%d)" % (ax, body, dot, ctx))
    add("SHAPE_DEFINITION_REPRESENTATION(#%d,#%d)" % (pds, rep))
    style(body, 0.05, 0.05, 0.05)
    style(dot, 0.55, 0.55, 0.55)
    with open(out, "w") as f:
        f.write("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('chip'),'2;1');\nFILE_NAME('%s','2026-11-16',(''),(''),'','','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n" % out)
        for i, s in enumerate(st.e, 1): f.write("#%d=%s;\n" % (i, s))
        f.write("ENDSEC;\nEND-ISO-10303-21;\n")
    print("wrote", out)

if __name__ == "__main__":
    out = sys.argv[1]; W, L, H, dx, dy, dr = map(float, sys.argv[2:8])
    build(out, W, L, H, dx, dy, dr)
