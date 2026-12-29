"""Вставка-затвор душевого трапа: корпус, лопатка со сплошным поплавком, лопатка с резьбой под груз, пробка.
Запуск: blender -b --factory-startup --python build.py
Единицы - мм. Z=0 - торец фланца (в трапе он сверху), Z=H - площадка с окнами (в трапе снизу)."""
import bpy, bmesh, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
# ---------------------------------------------------------------- размеры
# [И] измерено штангенциркулем, [Ф] снято с фото, [П] предположение
H = 28.4                      # [И] полная высота без ушек
FL, FW = 91.4, 50.5           # [И] фланец, перемерен
L1, W1 = 87.0, 46.5           # [И] корпус по широкой части
L2, W2 = 85.7, 45.0           # [И] канавка
Z_G0, Z_G1 = 5.6, 7.95        # [И] канавка: от и до, от торца фланца (±0,2)
LI, WI = 84.6, 43.8           # [И] гнездо ситечка
Z_SEAT = 4.0                  # [И] глубина гнезда ситечка
WALL = 1.6                    # [П] стенка
T_PLAT = 2.0                  # [П] толщина площадки с окнами
PL, PW = 46.5, 42.3           # [И] площадка
STEP = 2.5                    # [Ф] вертикальный уступ на торце площадки
SLOPE = math.tan(math.radians(28.8))  # [Ф] скат
WIN_X0, WIN_X1, WIN_Y, WIN_R = 3.5, 21.3, 37.2/2, 6.0  # [И] перемычка 7 и окно 37,2; [Ф] остальное
PK_W, PK_TIP, PK_IN, PK_OUT = 16.0, 21.7, 12.3, 14.3   # [И] ширина отсека; [Ф] дно у края; [П] дно в глубине
EAR_GAP, EAR_T, EAR_R = 32.7, 2.15, 2.3   # [И]
FLAP_L, FLAP_W, NECK_L, NECK_W, AXLE_L = 41.5, 24.6, 31.75, 2.52, 35.2  # [И]
PIN, HOLE = 2.15, 2.6         # [И] ось; отверстие в оригинале 2,4, для печати свободнее
FLAP_T = {'solid': 2.15, 'weight': 1.6}   # [И] в оригинале 2,15; под груз тоньше, чтобы легче закрывалась
FLAP_R = 7.5                  # [Ф]
SLACK = (HOLE-PIN)/2          # в трапе лопатка висит на нижнем краю отверстия
AX, AZ = 51.2/2, H+PIN/2-SLACK   # [И] между осями 51,2; высота такая, чтобы висящая лопатка легла на площадку
FLOAT_GAP = 1.3               # [И] перемычка до поплавка
FLOAT_D, FLOAT_TOP, FLOAT_LEAN = 12.77, 12-PIN/2, 12.4  # [И] диаметр, высота 12 от низа лопатки; [Ф] наклон
WF_D, WF_TOP, WF_LEAN = 14.0, 10.3, 16.0               # поплавок под груз
N = 48
# ---------------------------------------------------------------- помощники
def obj(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def rings(name, rs):
    n = len(rs[0]); v = [p for r in rs for p in r]; f = [list(range(n))[::-1], [n*(len(rs)-1)+i for i in range(n)]]
    for k in range(len(rs)-1):
        for i in range(n):
            j = (i+1) % n; f.append([k*n+i, k*n+j, (k+1)*n+j, (k+1)*n+i])
    return obj(name, v, f)
def stadium(z, half_l, half_w, clamp=None):
    c = half_l-half_w; q = []
    for s, a0 in ((1, -90), (-1, 90)):
        for i in range(N+1):
            a = math.radians(a0+180*i/N); y = half_w*math.sin(a)
            if clamp: y = max(-clamp, min(clamp, y))
            q.append((s*c+half_w*math.cos(a), y, z))
    return q
def prism(name, pts, a, b, axis='z'):
    m = {'z': lambda p, t: (p[0], p[1], t), 'y': lambda p, t: (p[0], t, p[1])}[axis]
    return rings(name, [[m(p, a) for p in pts], [m(p, b) for p in pts]])
def boo(a, b, op, keep=False):
    m = a.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = b; m.solver = 'MANIFOLD'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    a.modifiers.clear(); old = a.data; nm = old.name; a.data = me; bpy.data.meshes.remove(old); me.name = nm
    if not keep: bpy.data.objects.remove(b)
    return a
def arc(cx, cy, r, a0, a1, n=12):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def clean(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(3):
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-3); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-3)
        bmesh.ops.triangulate(bm, faces=bm.faces)
    print(o.name, 'неплотных рёбер:', sum(not e.is_manifold for e in bm.edges)); bm.to_mesh(o.data); bm.free()
def flip(pts, s): return [(s*x, y) for x, y in pts]
def turned(name, prof, x, z, lean, n=96):
    """тело вращения: prof=[(радиус, высота)], низ оси в (x,0,z), наклон к -X"""
    t = math.radians(lean); rs = []
    for r, h in prof:
        rs.append([(x+r*math.cos(2*math.pi*i/n)*math.cos(t)-h*math.sin(t), r*math.sin(2*math.pi*i/n),
                    z+h*math.cos(t)+r*math.cos(2*math.pi*i/n)*math.sin(t)) for i in range(n)])
    return rings(name, rs)
def thread(name, d_minor, d_major, pitch, h0, h1, x=0, z=0, lean=0, n=72, dz=.1):
    t = math.radians(lean); k = round((h1-h0)/dz); rs = []
    for j in range(k+1):
        h = h0+(h1-h0)*j/k; ring = []
        for i in range(n):
            ph = (h/pitch-i/n) % 1; f = min(1, max(0, (1-abs(2*ph-1))*1.35-.175))
            r = (d_minor+(d_major-d_minor)*f)/2; c = r*math.cos(2*math.pi*i/n)
            ring.append((x+c*math.cos(t)-h*math.sin(t), r*math.sin(2*math.pi*i/n), z+h*math.cos(t)+c*math.sin(t)))
        rs.append(ring)
    return rings(name, rs)
# ---------------------------------------------------------------- корпус
def body():
    e = lambda z, d, dw=None, c=None: stadium(z, L1/2+d, W1/2+(d if dw is None else dw), c)
    fl, fw = (FL-L1)/2, (FW-W1)/2
    prof = [(0, .55), (.3, .85), (.9, 1), (1.4, .92), (1.9, .6), (2.4, .3), (3, .08), (3.5, 0)]
    lev = [e(z, fl*k, fw*k) for z, k in prof]
    g = ((L2-L1)/2, (W2-W1)/2)
    lev += [e(Z_G0, 0), e(Z_G0, *g), e(Z_G1, *g), e(Z_G1, 0), e(14.5, -.35, -.25)]
    side = [(16, 22.55), (17.5, 22.0), (19, 21.65), (21, 21.4), (H, PW/2)]
    lev += [e(z, -.4-.015*(z-14.5), -.35-.02*(z-14.5), c) for z, c in side]
    outer = rings('body', lev)
    zs = lambda x: H-STEP-SLOPE*(x-PL/2)
    for s in (1, -1):
        boo(outer, prism('c', flip([(PL/2, 60), (PL/2, H-STEP), (60, zs(60)), (60, 60)], s), -60, 60, 'y'), 'DIFFERENCE')
    env = outer.copy(); env.data = outer.data.copy(); bpy.context.scene.collection.objects.link(env)
    # полость: гнездо ситечка, стенки, площадка и скаты изнутри
    il, iw = L2/2-WALL, W2/2-WALL
    cav = [stadium(-1, LI/2, WI/2), stadium(Z_SEAT, LI/2, WI/2), stadium(Z_SEAT, il, iw), stadium(14.5, il, iw)]
    cav += [stadium(z, il, iw, c-WALL) for z, c in side[:-1]] + [stadium(H-T_PLAT, il, iw, PW/2-WALL)]
    cav = rings('cav', cav); dv = WALL*math.sqrt(1+SLOPE**2); xi = PL/2-WALL
    for s in (1, -1):
        boo(cav, prism('c', flip([(xi, 60), (xi, zs(xi)-dv), (60, zs(60)-dv), (60, 60)], s), -60, 60, 'y'), 'DIFFERENCE')
    boo(outer, cav, 'DIFFERENCE')
    for s in (1, -1):
        w = [(WIN_X1, -WIN_Y), (WIN_X1, WIN_Y)]+arc(WIN_X0+WIN_R, WIN_Y-WIN_R, WIN_R, 90, 180)+arc(WIN_X0+WIN_R, WIN_R-WIN_Y, WIN_R, 180, 270)
        boo(outer, prism('w', flip(w, s), H-T_PLAT-1, H+5), 'DIFFERENCE')
    def slot(off, top, s):
        r = PK_W/2+off; cx = 27.8; ax = cx-PK_TIP+off; k = (PK_OUT-PK_IN)/(L1/2-.2-PK_TIP)
        o = prism('s', flip([(60, -r), (60, r)]+[(cx-ax*abs(math.cos(a))**.8, r*math.copysign(abs(math.sin(a))**.8, math.sin(a))) for a in [math.pi/2-math.pi*i/48 for i in range(49)]], s), 0, top)
        fl_ = lambda x: PK_IN+k*(x-PK_TIP)-off*1.02
        return boo(o, prism('c', flip([(0, -5), (70, -5), (70, fl_(70)), (0, fl_(0))], s), -60, 60, 'y'), 'DIFFERENCE')
    for s in (1, -1):
        boo(outer, boo(slot(WALL, H, s), env, 'INTERSECT', keep=True), 'UNION')
    for s in (1, -1):
        boo(outer, slot(0, H+20, s), 'DIFFERENCE')
        for t in (1, -1):
            y0, y1 = sorted((t*EAR_GAP/2, t*(EAR_GAP/2+EAR_T)))
            ear = [(AX-EAR_R, zs(PL/2)-.4), (PL/2, zs(PL/2)-.7), (AX+EAR_R, zs(AX+EAR_R)-.7)]+arc(AX, AZ, EAR_R, 0, 180, 32)
            boo(outer, prism('e', flip(ear, s), y0, y1, 'y'), 'UNION')
        boo(outer, hole(s), 'DIFFERENCE')
    bpy.data.objects.remove(env)
    return outer
def hole(s):
    a = prism('h', flip(arc(AX, AZ, HOLE/2, 0, 360, 48)[:-1], s), EAR_GAP/2-1, EAR_GAP/2+EAR_T+1, 'y')
    b = prism('h', flip(arc(AX, AZ, HOLE/2, 0, 360, 48)[:-1], s), -EAR_GAP/2-EAR_T-1, 1-EAR_GAP/2, 'y')
    return boo(a, b, 'UNION')
# ---------------------------------------------------------------- лопатка: ось в начале координат вдоль Y, пластина к -X
def flap(kind):
    r0 = PIN/2; z0 = -r0; xf = r0-FLAP_W; xn = r0-PIN-NECK_W; y1, y2 = FLAP_L/2, NECK_L/2
    p = arc(xf+FLAP_R, FLAP_R-y1, FLAP_R, 180, 270, 24)+arc(xn-1, 1-y1, 1, 270, 360, 8)+[(xn, -y2), (0, -y2), (0, y2), (xn, y2)]
    p += arc(xn-1, y1-1, 1, 0, 90, 8)+arc(xf+FLAP_R, y1-FLAP_R, FLAP_R, 90, 180, 24)
    o = prism('flap_'+kind, p, z0, z0+FLAP_T[kind]); c = .35
    pin = []
    for y, r in ((-AXLE_L/2, r0-c), (-AXLE_L/2+c, r0), (AXLE_L/2-c, r0), (AXLE_L/2, r0-c)):
        pin.append([(x, y, z) for x, z in arc(0, 0, r, 0, 360, 32)[:-1]])
    boo(o, rings('pin', pin), 'UNION')
    d, top, lean = (FLOAT_D, FLOAT_TOP, FLOAT_LEAN) if kind == 'solid' else (WF_D, WF_TOP, WF_LEAN)
    r = d/2; bx = r0+FLOAT_GAP+r; t = math.radians(lean); ln = (top-z0)/math.cos(t); down = r*math.sin(t)+1
    f = 1.5; x1 = r0+FLOAT_GAP+1.5
    neck = [(-.5, -4-f)]+[(r0+f+f*math.cos(math.radians(a)), -4-f+f*math.sin(math.radians(a))) for a in range(180, 89, -15)]+[(x1+2, -4), (x1+2, 4)]
    neck += [(r0+f+f*math.cos(math.radians(a)), 4+f-f*math.sin(math.radians(a))) for a in range(90, 181, 15)]+[(-.5, 4+f)]
    boo(o, prism('neck', neck, z0, z0+FLAP_T[kind]), 'UNION')
    e = .6; fl = turned('float', [(r, -down), (r, ln-e), (r-.18*e, ln-.45*e), (r-.45*e, ln-.18*e), (r-e, ln)], bx, z0, lean)
    boo(fl, prism('cut', [(-40, -40), (40, -40), (40, 40), (-40, 40)], z0-30, z0), 'DIFFERENCE')
    boo(o, fl, 'UNION')
    if kind == 'weight':
        h0 = (1.2+4.4*math.sin(t))/math.cos(t)
        boo(o, thread('th', 8.8, 10.4, 1.5, h0, ln+.6, bx, z0, lean), 'DIFFERENCE')
        boo(o, turned('ch', [(4.4, ln-1), (5.6, ln+.2), (5.6, ln+1)], bx, z0, lean), 'DIFFERENCE')
        print('глубина резьбового гнезда', round(ln-h0, 2))
    return o
def plug():
    o = thread('plug', 8.0, 9.7, 1.5, 0, 3.0)
    boo(o, turned('c', [(3.6, -.01), (4.85, .9), (4.85, 3.01)], 0, 0, 0), 'INTERSECT')
    return boo(o, prism('s', [(-6, -.6), (6, -.6), (6, .6), (-6, .6)], 1.7, 5), 'DIFFERENCE')
# ---------------------------------------------------------------- сцена и выгрузка
def main():
    os.makedirs(os.path.join(HERE, 'stl'), exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = .001; sc.unit_settings.length_unit = 'MILLIMETERS'
    parts = {'body': body(), 'flap_solid': flap('solid'), 'flap_weight': flap('weight'), 'plug_M10': plug()}
    mat = bpy.data.materials.new('Серый пластик'); mat.use_nodes = True; b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (.16, .17, .19, 1); b.inputs['Roughness'].default_value = .45; mat.diffuse_color = (.33, .35, .38, 1)
    for n, o in parts.items():
        o.name = o.data.name = n; clean(o); o.data.materials.clear(); o.data.materials.append(mat)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.wm.stl_export(filepath=os.path.join(HERE, 'stl', n+'.stl'), export_selected_objects=True, global_scale=1, use_scene_unit=False)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
    asm = bpy.data.collections.new('Сборка'); spare = bpy.data.collections.new('Варианты деталей')
    for c in (asm, spare): sc.collection.children.link(c)
    def move(o, c):
        for k in list(o.users_collection): k.objects.unlink(o)
        c.objects.link(o)
    move(parts['body'], asm)
    for i, (s, ang) in enumerate(((1, 0), (-1, 60))):
        o = parts['flap_weight'].copy(); o.name = f'Лопатка {i+1}'; asm.objects.link(o)
        o.location = (s*AX, 0, AZ+SLACK)
        o.rotation_euler = (0, math.radians(ang), 0 if s == 1 else math.pi)
    for i, n in enumerate(('flap_solid', 'flap_weight', 'plug_M10')):
        move(parts[n], spare); parts[n].location = (-30+45*i, -75, PIN/2 if i < 2 else 0)
    for a in bpy.context.screen.areas if bpy.context.screen else []:
        if a.type == 'VIEW_3D': a.spaces[0].clip_end = 5000
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'shower_trap.blend'))
if __name__ == '__main__': main()
