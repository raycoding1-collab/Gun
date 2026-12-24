import sys, time, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S, gravemouth as GM, timeline as TL, bpy, math
from mathutils import Vector
t0 = time.time(); sc, cam, sun = S.setup(12, 800, 450); G = GM.materials(); C = GM.build(G); print("build", time.time() - t0, sum(len(m.polygons) for m in bpy.data.meshes), len(bpy.data.objects))
S.set_env(None); sun.data.energy = 5; sun.data.color = (1, .6, .32); im = sc.render.image_settings; im.media_type = "IMAGE"; im.file_format = "PNG"; im.color_depth = "8"; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = 1.6; sc.render.film_transparent = False
k = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN")); sc.collection.objects.link(k); k.data.energy = 2.2; k.rotation_euler = (1.0, 0, -.6)
for name, shot, t, p, q, lens in (("closed", "detail", 0, (-150, -900, 230), (0, 0, 240), 38), ("face", "detail", 3.2, None, None, 0), ("spread", "open", 4.9, (-120, -900, 200), (0, 0, 290), 32), ("aim", "volley", 2.5, (-260, -700, 180), (0, 0, 310), 32)):
    if len(sys.argv) > 2 and name not in sys.argv[2].split(","): continue
    GM.pose(C, G, shot, t)
    if p: cam.location = p; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (Vector(p) - Vector(q)).to_track_quat("Z", "Y"); cam.data.lens = lens
    else: S.set_cam(cam, shot, t)
    sc.render.filepath = f"{sys.argv[1]}/look_{name}.png"; t0 = time.time(); bpy.ops.render.render(write_still=True); print(name, round(time.time() - t0, 1), flush=True)
