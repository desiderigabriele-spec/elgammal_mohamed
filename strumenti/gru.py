# Gru a torre in scala, rosso coppo, renderizzata con sfondo trasparente e ombra a terra.
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/gru.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(nome, col, rough=0.55, metal=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m
def lin(c): return tuple(((x/255)/12.92 if x/255 <= 0.04045 else (((x/255)+0.055)/1.055)**2.4) for x in c)
ROSSO = mat('rosso', lin((178, 63, 34)), 0.45)
BIANCO = mat('bianco', lin((236, 234, 228)), 0.5)
CEMENTO = mat('cemento', lin((168, 165, 160)), 0.85)
SCURO = mat('scuro', lin((40, 44, 47)), 0.35, 0.3)
VETRO = mat('vetro', lin((60, 78, 88)), 0.1)
CAVO = mat('cavo', lin((35, 35, 35)), 0.4, 0.6)
MATTONE = mat('mattone', lin((190, 92, 58)), 0.8)
LEGNO = mat('legno', lin((176, 140, 96)), 0.8)

gruppi = {}
def bm_di(m):
    if m.name not in gruppi: gruppi[m.name] = (bmesh.new(), m)
    return gruppi[m.name][0]
def trave(a, b, s, m):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    bm = bm_di(m)
    geom = bmesh.ops.create_cube(bm, size=1.0)
    vs = geom['verts']
    q = d.to_track_quat('Z', 'Y')
    M = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((s, s, L, 1))
    bmesh.ops.transform(bm, matrix=M, verts=vs)
def scatola(c, dim, m, rotz=0):
    bm = bm_di(m)
    vs = bmesh.ops.create_cube(bm, size=1.0)['verts']
    M = Matrix.Translation(c) @ Matrix.Rotation(rotz, 4, 'Z') @ Matrix.Diagonal((*dim, 1))
    bmesh.ops.transform(bm, matrix=M, verts=vs)

# --- base e torre (traliccio quadrato) ---
H, W = 13.0, 1.2
scatola((0, 0, 0.3), (2.4, 2.4, 0.6), CEMENTO)
c = [(-W/2, -W/2), (W/2, -W/2), (W/2, W/2), (-W/2, W/2)]
for x, y in c: trave((x, y, 0.6), (x, y, H), 0.09, ROSSO)
n = int((H - 0.6) / W)
for k in range(n + 1):
    z = 0.6 + k * (H - 0.6) / n
    for i in range(4):
        x1, y1 = c[i]; x2, y2 = c[(i + 1) % 4]
        trave((x1, y1, z), (x2, y2, z), 0.05, ROSSO)
        if k < n:
            z2 = 0.6 + (k + 1) * (H - 0.6) / n
            if k % 2: trave((x1, y1, z), (x2, y2, z2), 0.04, ROSSO)
            else: trave((x2, y2, z), (x1, y1, z2), 0.04, ROSSO)
# ralla e cabina
scatola((0, 0, H + 0.25), (1.7, 1.7, 0.5), BIANCO)
scatola((-0.55, -1.15, H + 0.95), (1.0, 0.9, 1.0), BIANCO)
scatola((-1.06, -1.15, H + 1.05), (0.02, 0.7, 0.55), VETRO)
scatola((-0.55, -1.61, H + 1.05), (0.75, 0.02, 0.55), VETRO)
# --- braccio (sezione triangolare) verso -X ---
J, zb, ht, wj = 17.0, H + 0.6, 1.0, 0.85
nj = 14
for k in range(nj + 1):
    x = -0.6 - k * (J / nj)
    p1, p2, p3 = (x, -wj/2, zb), (x, wj/2, zb), (x, 0, zb + ht)
    trave(p1, p2, 0.04, ROSSO); trave(p2, p3, 0.04, ROSSO); trave(p3, p1, 0.04, ROSSO)
    if k < nj:
        x2 = x - J / nj
        q1, q2, q3 = (x2, -wj/2, zb), (x2, wj/2, zb), (x2, 0, zb + ht)
        trave(p1, q1, 0.08, ROSSO); trave(p2, q2, 0.08, ROSSO); trave(p3, q3, 0.07, ROSSO)
        trave(p1, q3 if k % 2 else q1, 0.035, ROSSO) if False else None
        trave(p1 if k % 2 else q1, q3 if k % 2 else p3, 0.035, ROSSO)
        trave(p2 if k % 2 else q2, q3 if k % 2 else p3, 0.035, ROSSO)
        trave(p1 if k % 2 else q2, q2 if k % 2 else p1, 0.03, ROSSO)
# punta del braccio
trave((-0.6 - J, -wj/2, zb), (-0.6 - J - 0.4, 0, zb + 0.3), 0.05, ROSSO)
trave((-0.6 - J, wj/2, zb), (-0.6 - J - 0.4, 0, zb + 0.3), 0.05, ROSSO)
trave((-0.6 - J, 0, zb + ht), (-0.6 - J - 0.4, 0, zb + 0.3), 0.05, ROSSO)
# --- controbraccio verso +X con zavorre ---
CJ = 6.0
for y in (-0.45, 0.45): trave((0.6, y, zb), (0.6 + CJ, y, zb), 0.09, ROSSO)
for k in range(7):
    x = 0.6 + k * CJ / 6
    trave((x, -0.45, zb), (x, 0.45, zb), 0.05, ROSSO)
    if k < 6: trave((x, -0.45, zb), (x + CJ / 6, 0.45, zb), 0.035, ROSSO)
scatola((0.6 + CJ / 2, 0, zb + 0.05), (CJ, 0.9, 0.04), SCURO)            # passerella
for k in range(3): scatola((0.6 + CJ - 0.45 - k * 0.62, 0, zb - 0.55), (0.55, 1.3, 1.5), CEMENTO)
scatola((2.2, 0, zb + 0.4), (1.0, 0.8, 0.7), BIANCO)                    # argano
# --- torretta (testa) e tiranti ---
top = H + 4.2
for x, y in c: trave((x * 0.9, y * 0.9, H + 0.5), (0, 0, top), 0.07, ROSSO)
scatola((0, 0, top + 0.1), (0.35, 0.35, 0.3), ROSSO)
for xs in (-0.6 - J * 0.55, -0.6 - J * 0.95): trave((0, 0, top), (xs, 0, zb + ht), 0.025, CAVO)
trave((0, 0, top), (0.6 + CJ, 0, zb), 0.025, CAVO)
# --- carrello, gancio e pallet di mattoni ---
XT = float(argv[1]) if len(argv) > 1 else -2.6
ZL = float(argv[2]) if len(argv) > 2 else 6.0
scatola((XT, 0, zb - 0.12), (0.7, 0.95, 0.22), SCURO)
for dy in (-0.15, 0.15): trave((XT, dy, zb - 0.2), (XT, dy * 0.4, ZL + 1.0), 0.02, CAVO)
scatola((XT, 0, ZL + 0.85), (0.35, 0.25, 0.4), ROSSO)                    # bozzello
trave((XT, 0, ZL + 0.65), (XT, 0, ZL + 0.45), 0.05, SCURO)                # gancio
for sx, sy in [(-0.45, -0.35), (0.45, -0.35), (0.45, 0.35), (-0.45, 0.35)]:
    trave((XT, 0, ZL + 0.45), (XT + sx, sy, ZL - 0.15), 0.015, CAVO)        # funi
scatola((XT, 0, ZL - 0.95), (1.1, 0.9, 0.12), LEGNO)                      # pallet
for i in range(4):
    for j in range(3):
        for z in range(5):
            scatola((XT - 0.4 + i * 0.27, -0.3 + j * 0.3, ZL - 0.82 + z * 0.13 + 0.06), (0.25, 0.28, 0.12), MATTONE)

for nome, (bm, m) in gruppi.items():
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nome, me); ob.data.materials.append(m); sc.collection.objects.link(ob)
    ob.rotation_euler = (0, 0, math.radians(float(argv[3]) if len(argv) > 3 else -18))
# --- terreno che prende solo l'ombra ---
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); bpy.context.object.is_shadow_catcher = True
# --- luci e camera ---
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (*lin((200, 197, 200)), 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(32), 0, math.radians(-30))); bpy.context.object.data.energy = 2.6; bpy.context.object.data.angle = math.radians(12)
cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 25
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
el = math.radians(9)
co.location = (-6 + 0, -60 * math.cos(el), 9 + 60 * math.sin(el)); co.rotation_euler = (math.radians(90) - el, 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = 2000, 2000
sc.view_settings.view_transform = 'Standard'
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
