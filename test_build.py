import bpy
import mathutils
import math
import numpy as np

print("Testing Blender 4.0 API for procedural generation...")
bpy.ops.wm.read_factory_settings(use_empty=True)

# Test creating a mesh with bmesh
import bmesh
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=16, radius=1.0)
mesh = bpy.data.meshes.new("TestSphere")
bm.to_mesh(mesh)
bm.free()

obj = bpy.data.objects.new("TestSphereObj", mesh)
bpy.context.scene.collection.objects.link(obj)

# Test material creation
mat = bpy.data.materials.new("TestMat")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links
bsdf = nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.8, 0.2, 0.1, 1.0)
bsdf.inputs["Emission Color"].default_value = (1.0, 0.8, 0.1, 1.0)
bsdf.inputs["Emission Strength"].default_value = 10.0

obj.data.materials.append(mat)
print("Mesh and Material successfully created!")
