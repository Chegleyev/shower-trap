"""Водяной затвор вместо хлопушек: вставка с трубой + стакан снизу. Подвижных частей нет.
Запуск: blender -b --factory-startup --python build_water.py
Z=0 - торец фланца (в трапе сверху), Z растёт вниз, вглубь трапа."""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from build import stadium, rings, boo, prism, clean, L1, W1, L2, W2, FL, FW, LI, WI, Z_G0, Z_G1, Z_SEAT, WALL
# трап: глубина от кромки 60 мм, посередине бугор до 54 -> дно стакана вогнуто линзой; слив вбок, посередине длинной стороны
FIT = .1                      # прибавка к посадке на сторону: 22.12.2026 вставка вошла идеально, но сидела неплотно; фланец и гнездо ситечка прежние
L1, W1 = L1+2*FIT, W1+2*FIT
SEAL = 24.0                   # глубина воды в затворе; высота всей детали = SEAL+GAP+19.5 = 53
Z_FUN = 6.5                   # начало воронки; выше неё прямая стенка - место под низ ситечка
LENS = 5.0                    # на сколько середина дна выше краёв
Z_COL = 11.1                  # низ плотной части (в оригинале около 15; короче - легче вынимать)
Z_WEIR = 17.5                 # край стакана = уровень стоячей воды
GAP = 9.5                     # под трубой до края дна
TUBE_L, TUBE_W, TUBE_T = 55.2, 28.5, 1.6      # труба снаружи
CUP_L, CUP_W, CUP_T, CUP_B = 78.0, 40.0, 1.8, 2.0   # стакан снаружи
Z_TUBE = Z_WEIR+SEAL; Z_CUP = Z_TUBE+GAP; TOTAL = Z_CUP+CUP_B
FIN_T, FIN_X, FIN_C = 1.8, 11.0, .2           # рёбра и зазор до стакана
Z_END = Z_WEIR+12             # низ торцевых рёбер: без них стакан ездил вдоль на 5 мм в каждую сторону
SNAP_Z, SNAP = Z_WEIR+8, .5                   # защёлка: выступ на ребре, канавка в стакане
lerp = lambda a, b, t: a+(b-a)*t

def insert():
    e = lambda z, d, dw=None: stadium(z, L1/2+d, W1/2+(d if dw is None else dw))
    fl, fw = (FL-L1)/2, (FW-W1)/2; g = ((L2-L1)/2, (W2-W1)/2)
    prof = [(0, .55), (.3, .85), (.9, 1), (1.4, .92), (1.9, .6), (2.4, .3), (3, .08), (3.5, 0)]
    lev = [e(z, fl*k, fw*k) for z, k in prof]+[e(Z_G0, 0), e(Z_G0, *g), e(Z_G1, *g), e(Z_G1-min(g), 0), e(Z_COL-.8, 0), e(Z_COL, -.6)]
    # воронка и полочка ситечка под 45 градусов: фланцем вниз печатается без поддержек
    s, a, b = (LI/2, WI/2), (L2/2-WALL, W2/2-WALL), (TUBE_L/2-TUBE_T, TUBE_W/2-TUBE_T); z1 = Z_FUN+a[1]-b[1]; z2 = Z_FUN+a[0]-b[0]
    k = TUBE_T*math.tan(math.radians(22.5)); hx = lambda z: a[0]-(z-Z_FUN); q = TUBE_T*math.sqrt(2)
    zc = Z_COL+.01; d = lambda z: max(-.6, z-q-Z_FUN)      # наружная сторона воронки: сдвиг на толщину стенки
    lev += [stadium(zc, a[0]-d(zc), a[1]-d(zc)), stadium(z1+k, hx(z1+k-q), b[1]+TUBE_T), stadium(z2+k, b[0]+TUBE_T, b[1]+TUBE_T), stadium(Z_TUBE, b[0]+TUBE_T, b[1]+TUBE_T)]
    o = rings('water_insert', lev)
    inn = [stadium(-1, *s), stadium(Z_SEAT, *s), stadium(Z_SEAT+max(s[0]-a[0], s[1]-a[1]), *a), stadium(Z_FUN, *a), stadium(z1, hx(z1), b[1]), stadium(z2, *b), stadium(Z_TUBE+1, *b)]
    boo(o, rings('in', inn), 'DIFFERENCE')
    y0, y1 = TUBE_W/2-TUBE_T+.3, CUP_W/2-CUP_T-FIN_C
    for sx in (1, -1):
        for sy in (1, -1):
            # ребро растёт от воронки (в печати не висит): уступом упирается в край стакана, центрирует его и защёлкивается
            ym = a[1]+Z_FUN+q/2                    # середина стенки воронки: y = ym - z
            p = [(y0, ym-y0), (ym-10, 10), (CUP_W/2-.2, 10), (CUP_W/2-.2, Z_WEIR-.1), (y1, Z_WEIR-.1), (y1, SNAP_Z-.7), (y1+FIN_C+SNAP, SNAP_Z), (y1, SNAP_Z+1.2),
                 (y1, Z_TUBE-2.5), (y1-2.5, Z_TUBE), (y0, Z_TUBE)]
            boo(o, prism_x('fin', [(sy*y, z) for y, z in p], sx*FIN_X-FIN_T/2, sx*FIN_X+FIN_T/2), 'UNION')
    # торцевые рёбра: упоры от сдвига вдоль, без защёлок; тоже растут от воронки
    x0, x1, xr = TUBE_L/2-TUBE_T+.3, CUP_L/2-CUP_T-FIN_C, CUP_L/2-.2; xm = a[0]+Z_FUN+q/2
    p = [(x0, xm-x0), (xr, xm-xr), (xr, Z_WEIR-.1), (x1, Z_WEIR-.1), (x1, Z_END-2.5), (x1-2.5, Z_END), (x0, Z_END)]
    for sx in (1, -1):
        boo(o, prism('end', [(sx*x, z) for x, z in p], -FIN_T/2, FIN_T/2, 'y'), 'UNION')
    return o
def prism_x(name, pts, a, b): return rings(name, [[(a, y, z) for y, z in pts], [(b, y, z) for y, z in pts]])
def lens(z, hl, hw, n=14):
    """вогнутое дно: кольца, стянутые к середине, середина выше края на LENS"""
    return [[(x*s, y*s, z-LENS*(1-s*s)) for x, y, _ in stadium(0, hl, hw)] for s in [1-i/n for i in range(n)]+[.02]]
def cup():
    l, w = CUP_L/2, CUP_W/2; il, iw = l-CUP_T, w-CUP_T; r = .5
    o = rings('water_cup', [stadium(Z_WEIR, l-r, w-r), stadium(Z_WEIR+r, l, w), stadium(TOTAL-2, l, w), stadium(TOTAL, l-2, w-2)]+lens(TOTAL, l-4.5, w-4.5))
    s = SNAP_Z; d = SNAP+.15
    inn = [stadium(Z_WEIR-1, il+r, iw+r), stadium(Z_WEIR, il+r, iw+r), stadium(Z_WEIR+r, il, iw), stadium(s-1, il, iw), stadium(s-.35, il+d, iw+d),
           stadium(s+.35, il+d, iw+d), stadium(s+1.6, il, iw), stadium(Z_CUP-3, il, iw)]+lens(Z_CUP, il-3, iw-3)
    return boo(o, rings('in', inn), 'DIFFERENCE')
def ring_test():
    o = insert(); return boo(o, prism('c', [(-60, -40), (60, -40), (60, 40), (-60, 40)], Z_COL, 90), 'DIFFERENCE')

def main():
    os.makedirs(os.path.join(B.HERE, 'stl'), exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = .001; sc.unit_settings.length_unit = 'MILLIMETERS'
    parts = {'water_insert': insert(), 'water_cup': cup(), 'fit_ring': ring_test()}   # fit_ring - пробник посадки
    mat = bpy.data.materials.new('Серый пластик'); mat.diffuse_color = (.33, .35, .38, 1)
    for n, o in parts.items():
        o.name = o.data.name = n; clean(o); o.data.materials.clear(); o.data.materials.append(mat)
        if n == 'water_cup':     # печатать дном на стол
            o.rotation_euler = (math.pi, 0, 0); o.location = (0, 0, TOTAL)
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.wm.stl_export(filepath=os.path.join(B.HERE, 'stl', n+'.stl'), export_selected_objects=True, global_scale=1, use_scene_unit=False)
        o.rotation_euler = (math.pi, 0, 0); o.location = (0, 0, 0)      # в сцене - как стоит в трапе, фланцем вверх
        bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
    parts['fit_ring'].location = (0, 90, 0)
    print('высота от фланца', TOTAL, 'стоячая вода', Z_WEIR, 'низ трубы', Z_TUBE)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B.HERE, 'shower_trap_water.blend'))
if __name__ == '__main__': main()
