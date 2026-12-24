import sys, time; sys.path.insert(0, "/home/user/Gun/film")
import scene as S, timeline as TL, bpy, math
t0 = time.time(); sc, cam, sun = S.setup(24, 960, 540); G = S.materials(); C = S.build_creature(G); print("build", time.time() - t0, sum(len(m.polygons) for m in bpy.data.meshes), len(bpy.data.objects))
S.set_env(None); sun.data.energy = 6; sun.data.color = (1, .6, .32)
im = sc.render.image_settings; im.media_type = "IMAGE"; im.file_format = "PNG"; im.color_depth = "8"; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = 1.6; sc.render.film_transparent = False
from mathutils import Vector
k = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN")); sc.collection.objects.link(k); k.data.energy = 2; k.rotation_euler = (1.0, 0, -.6)
for name, shot, t, p, q, lens in (("a", "detail", 0, (-160, -900, 260), (0, 0, 320), 38), ("b", "volley", 1, (-250, -760, 200), (0, 0, 350), 35), ("c", "detail", 1.5, None, None, 0)):
    S.pose(C, G, shot, t)
    if p: cam.location = p; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (Vector(p) - Vector(q)).to_track_quat("Z", "Y"); cam.data.lens = lens
    else: S.set_cam(cam, shot, t)
    sc.render.filepath = f"{sys.argv[-1]}/look_{name}.png"; t0 = time.time(); bpy.ops.render.render(write_still=True); print(name, time.time() - t0)
