import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)

# Create armature
arm_data = bpy.data.armatures.new("TestRigData")
arm_obj = bpy.data.objects.new("TestRig", arm_data)
bpy.context.scene.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj

# Edit bones
bpy.ops.object.mode_set(mode='EDIT')
root = arm_data.edit_bones.new("Root")
root.head = (0, 0, 0)
root.tail = (0, 0, 1)

spine = arm_data.edit_bones.new("Spine")
spine.head = (0, 0, 1)
spine.tail = (0, 0, 2)
spine.parent = root

bpy.ops.object.mode_set(mode='POSE')

# Pose bones and keyframe
pbone = arm_obj.pose.bones["Spine"]
pbone.rotation_mode = 'XYZ'
pbone.rotation_euler = (0, 0, 0)
pbone.keyframe_insert(data_path="rotation_euler", frame=1)

pbone.rotation_euler = (math.radians(30), 0, 0)
pbone.keyframe_insert(data_path="rotation_euler", frame=30)

bpy.ops.object.mode_set(mode='OBJECT')
print("Armature rigging and keyframing test passed!")
