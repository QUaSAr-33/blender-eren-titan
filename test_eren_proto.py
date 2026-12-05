import bpy
import bmesh
import math
from mathutils import Vector, Euler, Matrix

def create_stylized_eren(collection):
    eren_root = bpy.data.objects.new("Eren_Yeager", None)
    eren_root.empty_display_size = 0.5
    collection.objects.link(eren_root)
    
    # Head
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=16, radius=0.12)
    # Stretch for anime head shape (taper chin)
    for v in bm.verts:
        if v.co.z < 0:
            v.co.x *= (1.0 + v.co.z * 1.5)
            v.co.y *= (1.0 + v.co.z * 1.0)
            v.co.z *= 1.15
        else:
            v.co.z *= 1.05
    head_mesh = bpy.data.meshes.new("Eren_Head_Mesh")
    bm.to_mesh(head_mesh)
    bm.free()
    head_obj = bpy.data.objects.new("Eren_Head", head_mesh)
    head_obj.location = (0, 0, 1.62)
    head_obj.parent = eren_root
    collection.objects.link(head_obj)
    
    # Torso & Coat
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    # Scale into coat/torso
    bmesh.ops.scale(bm, vec=Vector((0.26, 0.18, 0.55)), verts=bm.verts)
    torso_mesh = bpy.data.meshes.new("Eren_Torso_Mesh")
    bm.to_mesh(torso_mesh)
    bm.free()
    torso_obj = bpy.data.objects.new("Eren_Torso", torso_mesh)
    torso_obj.location = (0, 0, 1.25)
    torso_obj.parent = eren_root
    collection.objects.link(torso_obj)
    
    print("Eren meshes created successfully!")
    return eren_root

bpy.ops.wm.read_factory_settings(use_empty=True)
create_stylized_eren(bpy.context.scene.collection)
