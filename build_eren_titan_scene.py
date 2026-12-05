import bpy
import bmesh
import math
import random
from mathutils import Vector, Euler, Matrix

def log(msg):
    print(f"[AOT-ANIMATION] {msg}")

def make_cylinder(bm, radius, depth, segments=16, cap_ends=True):
    bmesh.ops.create_cone(bm, cap_ends=cap_ends, segments=segments, radius1=radius, radius2=radius, depth=depth)

def clear_all():
    log("Clearing existing scene data...")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for a in list(bpy.data.armatures):
        bpy.data.armatures.remove(a)
    for c in list(bpy.data.cameras):
        bpy.data.cameras.remove(c)
    for l in list(bpy.data.lights):
        bpy.data.lights.remove(l)

def setup_render_settings(scene, total_frames=240, fps=24):
    log("Configuring render engine and output...")
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = total_frames
    
    # EEVEE settings in Blender 4.0
    eevee = scene.eevee
    eevee.use_bloom = True
    eevee.bloom_intensity = 0.12
    eevee.bloom_threshold = 0.8
    eevee.use_motion_blur = True
    eevee.motion_blur_shutter = 0.5
    eevee.use_gtao = True
    eevee.gtao_distance = 3.0
    eevee.use_volumetric_lights = True
    eevee.use_volumetric_shadows = True
    eevee.volumetric_tile_size = '4'
    eevee.shadow_cascade_size = '2048'
    eevee.shadow_cube_size = '2048'
    
    # Video output format
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
    scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
    scene.render.ffmpeg.audio_codec = 'AAC'
    scene.render.ffmpeg.audio_bitrate = 192
    scene.render.filepath = "/home/admirer/workspace/blender_eren_titan/eren_titan_transformation.mp4"
    
    # Setup VSE audio
    sfx_path = "/home/admirer/workspace/blender_eren_titan/aot_transformation_sfx.wav"
    try:
        if not scene.sequence_editor:
            scene.sequence_editor_create()
        seq = scene.sequence_editor.sequences.new_sound(
            name="AOT_SFX",
            filepath=sfx_path,
            channel=1,
            frame_start=1
        )
        log(f"Added SFX track to VSE: {sfx_path}")
    except Exception as e:
        log(f"Warning: could not add sound strip: {e}")

def create_materials():
    log("Creating stylized anime materials...")
    materials = {}
    
    def make_mat(name, base_color, metallic=0.0, roughness=0.5, 
                 emission_color=(0,0,0,1), emission_strength=0.0, 
                 subsurface_weight=0.0, subsurface_radius=(1.0, 0.4, 0.2),
                 alpha=1.0, blend_method='OPAQUE'):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        bsdf = nodes.get("Principled BSDF")
        
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength
        if "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = subsurface_weight
            bsdf.inputs["Subsurface Radius"].default_value = subsurface_radius
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        
        mat.blend_method = blend_method
        materials[name] = mat
        return mat

    # Eren Materials
    make_mat("Mat_Eren_Skin", (0.92, 0.77, 0.70, 1.0), roughness=0.45, subsurface_weight=0.25)
    make_mat("Mat_Eren_Coat", (0.07, 0.09, 0.08, 1.0), roughness=0.65)
    make_mat("Mat_Eren_Shirt", (0.85, 0.82, 0.78, 1.0), roughness=0.7)
    make_mat("Mat_Eren_Pants", (0.12, 0.11, 0.10, 1.0), roughness=0.6)
    make_mat("Mat_Eren_Boots", (0.05, 0.03, 0.02, 1.0), roughness=0.35)
    make_mat("Mat_Eren_Hair", (0.05, 0.03, 0.02, 1.0), roughness=0.4)
    make_mat("Mat_Eren_Eyes", (0.05, 0.85, 0.45, 1.0), emission_color=(0.1, 1.0, 0.5, 1.0), emission_strength=8.0)
    make_mat("Mat_Blood", (0.85, 0.02, 0.02, 1.0), emission_color=(1.0, 0.05, 0.05, 1.0), emission_strength=40.0)

    # Titan Lightning & Effects Materials
    make_mat("Mat_Titan_Lightning", (1.0, 0.88, 0.35, 1.0), emission_color=(1.0, 0.88, 0.35, 1.0), emission_strength=100.0)
    make_mat("Mat_Titan_Lightning_Branch", (1.0, 0.95, 0.45, 1.0), emission_color=(1.0, 0.95, 0.45, 1.0), emission_strength=60.0)
    make_mat("Mat_Shockwave", (1.0, 0.8, 0.25, 0.8), emission_color=(1.0, 0.8, 0.25, 1.0), emission_strength=35.0, alpha=0.8, blend_method='BLEND')
    make_mat("Mat_Titan_Skeleton", (1.0, 0.55, 0.15, 1.0), emission_color=(1.0, 0.45, 0.1, 1.0), emission_strength=25.0)

    # Attack Titan Materials
    make_mat("Mat_Titan_Muscle", (0.42, 0.07, 0.05, 1.0), roughness=0.42, subsurface_weight=0.4)
    make_mat("Mat_Titan_Skin", (0.76, 0.56, 0.46, 1.0), roughness=0.48, subsurface_weight=0.3)
    make_mat("Mat_Titan_Jaw", (0.86, 0.83, 0.74, 1.0), roughness=0.32)
    make_mat("Mat_Titan_Tendons", (0.55, 0.06, 0.04, 1.0), roughness=0.35)
    make_mat("Mat_Titan_Eyes", (0.1, 1.0, 0.35, 1.0), emission_color=(0.1, 1.0, 0.35, 1.0), emission_strength=80.0)
    make_mat("Mat_Titan_Hair", (0.03, 0.02, 0.015, 1.0), roughness=0.5)

    # Atmosphere & Environment Materials
    make_mat("Mat_Steam", (0.92, 0.94, 0.96, 0.7), emission_color=(1.0, 0.7, 0.25, 1.0), emission_strength=12.0, alpha=0.7, blend_method='BLEND')
    make_mat("Mat_Crater", (0.07, 0.07, 0.08, 1.0), roughness=0.85)
    make_mat("Mat_Crater_Glow", (1.0, 0.6, 0.1, 1.0), emission_color=(1.0, 0.6, 0.1, 1.0), emission_strength=30.0)
    make_mat("Mat_Debris", (0.09, 0.08, 0.08, 1.0), roughness=0.9)

    return materials

def build_environment(col, mats):
    log("Building environment, ground crater, and storm sky...")
    
    # Ground disc with fractured crater
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=35.0, segments=64)
    # Subdivide & displace for terrain roughness
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=3)
    for v in bm.verts:
        dist = math.sqrt(v.co.x**2 + v.co.y**2)
        if dist < 8.0:
            # Crater depression
            depth = (8.0 - dist) * 0.18
            v.co.z = -depth + (random.random() - 0.5) * 0.15
        else:
            v.co.z = (random.random() - 0.5) * 0.12
            
    mesh = bpy.data.meshes.new("Ground_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    ground = bpy.data.objects.new("Ground_Crater", mesh)
    ground.data.materials.append(mats["Mat_Crater"])
    col.objects.link(ground)
    
    # Subterranean Paths Glow Disc inside crater
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=4.5, segments=32)
    mesh = bpy.data.meshes.new("Crater_Glow_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    crater_glow = bpy.data.objects.new("Crater_Paths_Glow", mesh)
    crater_glow.location = (0, 0, -0.6)
    crater_glow.data.materials.append(mats["Mat_Crater_Glow"])
    col.objects.link(crater_glow)

    # Flying / Levitating Debris Chunks (Anti-gravity Paths field)
    debris_group = bpy.data.objects.new("Floating_Debris_Group", None)
    col.objects.link(debris_group)
    
    random.seed(42)
    for i in range(22):
        angle = random.uniform(0, 2 * math.pi)
        radius = random.uniform(1.2, 7.5)
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        z_start = -0.2
        z_end = random.uniform(2.5, 12.0)
        
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=random.uniform(0.3, 0.9))
        for v in bm.verts:
            v.co += Vector([(random.random()-0.5)*0.2 for _ in range(3)])
        mesh = bpy.data.meshes.new(f"Debris_Mesh_{i}")
        bm.to_mesh(mesh)
        bm.free()
        
        chunk = bpy.data.objects.new(f"Debris_Chunk_{i}", mesh)
        chunk.location = (x, y, z_start)
        chunk.rotation_euler = (random.uniform(0, 3.14), random.uniform(0, 3.14), random.uniform(0, 3.14))
        chunk.parent = debris_group
        chunk.data.materials.append(mats["Mat_Debris"])
        col.objects.link(chunk)
        
        # Animate floating upwards starting at lightning strike (frame 34)
        chunk.keyframe_insert(data_path="location", frame=1)
        chunk.keyframe_insert(data_path="location", frame=33)
        chunk.location = (x * 1.25, y * 1.25, z_end)
        chunk.keyframe_insert(data_path="location", frame=100)
        chunk.location = (x * 1.35, y * 1.35, z_end + random.uniform(1.0, 3.0))
        chunk.keyframe_insert(data_path="location", frame=240)
        
        # Animate tumbling rotation
        chunk.keyframe_insert(data_path="rotation_euler", frame=33)
        chunk.rotation_euler = (chunk.rotation_euler.x + 3.0, chunk.rotation_euler.y + 2.5, chunk.rotation_euler.z + 4.0)
        chunk.keyframe_insert(data_path="rotation_euler", frame=240)

def build_eren_yeager(col, mats):
    log("Sculpting Eren Yeager (Human Form)...")
    eren_root = bpy.data.objects.new("Eren_Yeager_Root", None)
    col.objects.link(eren_root)
    
    # 1. Head
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=16, radius=0.11)
    for v in bm.verts:
        if v.co.z < 0:
            v.co.x *= (1.0 + v.co.z * 1.8) # sharp jaw taper
            v.co.y *= (1.0 + v.co.z * 1.2)
            v.co.z *= 1.25
        if v.co.y < 0 and v.co.z > -0.05 and v.co.z < 0.05:
            # nose ridge
            if abs(v.co.x) < 0.02:
                v.co.y -= 0.04
    mesh = bpy.data.meshes.new("Eren_Head_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    head = bpy.data.objects.new("Eren_Head", mesh)
    head.location = (0, 0, 1.62)
    head.parent = eren_root
    head.data.materials.append(mats["Mat_Eren_Skin"])
    col.objects.link(head)
    
    # 2. Eren's signature dark hair (parted bangs & back locks)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=14, radius=0.125)
    for v in bm.verts:
        v.co.z *= 1.05
        # Bangs falling down both sides
        if v.co.y < 0 and abs(v.co.x) > 0.04:
            v.co.z -= 0.08
            v.co.y -= 0.02
        if v.co.y > 0: # back locks
            v.co.z -= 0.06
    mesh = bpy.data.meshes.new("Eren_Hair_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    hair = bpy.data.objects.new("Eren_Hair", mesh)
    hair.location = (0, -0.01, 1.65)
    hair.parent = eren_root
    hair.data.materials.append(mats["Mat_Eren_Hair"])
    col.objects.link(hair)

    # 3. Eyes (glowing emerald teal)
    for side, sign in [("L", 1), ("R", -1)]:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.022)
        mesh = bpy.data.meshes.new(f"Eren_Eye_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        eye = bpy.data.objects.new(f"Eren_Eye_{side}", mesh)
        eye.location = (sign * 0.042, -0.095, 1.635)
        eye.parent = eren_root
        eye.data.materials.append(mats["Mat_Eren_Eyes"])
        col.objects.link(eye)

    # 4. Long Yeagerist Trench Coat & Torso
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((0.26, 0.17, 0.48)), verts=bm.verts)
    mesh = bpy.data.meshes.new("Eren_Torso_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    torso = bpy.data.objects.new("Eren_Torso", torso_mesh if 'torso_mesh' in locals() else mesh)
    torso.location = (0, 0, 1.26)
    torso.parent = eren_root
    torso.data.materials.append(mats["Mat_Eren_Shirt"])
    col.objects.link(torso)

    # Long coat draping down past knees
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=16, radius1=0.38, radius2=0.25, depth=0.85)
    mesh = bpy.data.meshes.new("Eren_Coat_Tails_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    coat = bpy.data.objects.new("Eren_Coat_Tails", mesh)
    coat.location = (0, 0.02, 0.82)
    coat.parent = eren_root
    coat.data.materials.append(mats["Mat_Eren_Coat"])
    col.objects.link(coat)

    # 5. Legs & Boots
    for side, sign in [("L", 1), ("R", -1)]:
        # Leg / Pants
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((0.08, 0.09, 0.4)), verts=bm.verts)
        mesh = bpy.data.meshes.new(f"Eren_Pants_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        pants = bpy.data.objects.new(f"Eren_Pants_{side}", mesh)
        pants.location = (sign * 0.12, 0, 0.72)
        pants.parent = eren_root
        pants.data.materials.append(mats["Mat_Eren_Pants"])
        col.objects.link(pants)
        
        # Leather Boots
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((0.085, 0.13, 0.35)), verts=bm.verts)
        mesh = bpy.data.meshes.new(f"Eren_Boot_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        boot = bpy.data.objects.new(f"Eren_Boot_{side}", mesh)
        boot.location = (sign * 0.12, -0.02, 0.22)
        boot.parent = eren_root
        boot.data.materials.append(mats["Mat_Eren_Boots"])
        col.objects.link(boot)

    # 6. Left Arm (resting at side)
    bm = bmesh.new()
    make_cylinder(bm, radius=0.06, depth=0.55, segments=12)
    mesh = bpy.data.meshes.new("Eren_Arm_L_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    arm_l = bpy.data.objects.new("Eren_Arm_L", mesh)
    arm_l.location = (0.28, 0, 1.15)
    arm_l.parent = eren_root
    arm_l.data.materials.append(mats["Mat_Eren_Coat"])
    col.objects.link(arm_l)

    # 7. Right Arm & Hand (Animated to bite thumb!)
    bm = bmesh.new()
    make_cylinder(bm, radius=0.055, depth=0.48, segments=12)
    mesh = bpy.data.meshes.new("Eren_Arm_R_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    arm_r = bpy.data.objects.new("Eren_Arm_R", mesh)
    arm_r.location = (-0.26, 0, 1.18)
    arm_r.parent = eren_root
    arm_r.data.materials.append(mats["Mat_Eren_Coat"])
    col.objects.link(arm_r)

    # Hand with thumb
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((0.045, 0.055, 0.07)), verts=bm.verts)
    mesh = bpy.data.meshes.new("Eren_Hand_R_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    hand_r = bpy.data.objects.new("Eren_Hand_R", mesh)
    hand_r.location = (-0.26, -0.05, 0.88)
    hand_r.parent = eren_root
    hand_r.data.materials.append(mats["Mat_Eren_Skin"])
    col.objects.link(hand_r)

    # Blood Spark sphere at thumb bite location
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=10, radius=0.035)
    mesh = bpy.data.meshes.new("Blood_Spark_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    blood_spark = bpy.data.objects.new("Blood_Spark", mesh)
    blood_spark.location = (-0.02, -0.11, 1.58)
    blood_spark.scale = (0, 0, 0)
    blood_spark.parent = eren_root
    blood_spark.data.materials.append(mats["Mat_Blood"])
    col.objects.link(blood_spark)

    # 8. Animate Eren's Arm raising & Hand Bite
    # Hand starts down at frame 1
    hand_r.keyframe_insert(data_path="location", frame=1)
    hand_r.keyframe_insert(data_path="rotation_euler", frame=1)
    arm_r.keyframe_insert(data_path="rotation_euler", frame=1)
    
    # Arm swings up to mouth by frame 20
    arm_r.rotation_euler = (math.radians(-65), math.radians(25), math.radians(-30))
    arm_r.keyframe_insert(data_path="rotation_euler", frame=20)
    
    # Hand reaches mouth / thumb between teeth at frame 24
    hand_r.location = (-0.03, -0.10, 1.57)
    hand_r.rotation_euler = (math.radians(45), math.radians(-20), math.radians(35))
    hand_r.keyframe_insert(data_path="location", frame=24)
    hand_r.keyframe_insert(data_path="rotation_euler", frame=24)

    # Frame 25: THE BITE! Blood spark explodes
    blood_spark.keyframe_insert(data_path="scale", frame=24)
    blood_spark.scale = (1.5, 1.5, 1.5)
    blood_spark.keyframe_insert(data_path="scale", frame=26)
    blood_spark.scale = (3.0, 3.0, 3.0)
    blood_spark.keyframe_insert(data_path="scale", frame=30)
    blood_spark.scale = (0.1, 0.1, 0.1)
    blood_spark.keyframe_insert(data_path="scale", frame=34)

    # Frame 34: Lightning strikes! Eren dissolves into the blinding core
    eren_root.keyframe_insert(data_path="scale", frame=33)
    eren_root.scale = (1.1, 1.1, 1.1)
    eren_root.keyframe_insert(data_path="scale", frame=35)
    eren_root.scale = (0.001, 0.001, 0.001)
    eren_root.keyframe_insert(data_path="scale", frame=38)

    return eren_root

def build_lightning_and_shockwave(col, mats):
    log("Creating Titan Lightning Pillar, Branching Arcs, and Shockwave...")
    
    # 1. Main Colossal Titan Lightning Pillar
    bm = bmesh.new()
    make_cylinder(bm, radius=0.95, depth=70.0, segments=32, cap_ends=True)
    mesh = bpy.data.meshes.new("Lightning_Pillar_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    pillar = bpy.data.objects.new("Titan_Lightning_Pillar", mesh)
    pillar.location = (0, 0, 35.0)
    pillar.scale = (0, 0, 0)
    pillar.data.materials.append(mats["Mat_Titan_Lightning"])
    col.objects.link(pillar)
    
    # Add displacement modifier to make lightning violently jagged
    disp = pillar.modifiers.new("LightningNoise", 'DISPLACE')
    tex = bpy.data.textures.new("LightningTurbulence", 'CLOUDS')
    tex.noise_scale = 0.45
    disp.texture = tex
    disp.strength = 1.2
    
    # Keyframe Pillar Strike
    pillar.keyframe_insert(data_path="scale", frame=1)
    pillar.keyframe_insert(data_path="scale", frame=32)
    # Strike at frame 34!
    pillar.scale = (1.4, 1.4, 1.0)
    pillar.keyframe_insert(data_path="scale", frame=34)
    # Pulsing lightning energy
    pillar.scale = (1.1, 1.1, 1.0)
    pillar.keyframe_insert(data_path="scale", frame=42)
    pillar.scale = (1.5, 1.5, 1.0)
    pillar.keyframe_insert(data_path="scale", frame=50)
    pillar.scale = (0.8, 0.8, 1.0)
    pillar.keyframe_insert(data_path="scale", frame=68)
    pillar.scale = (0.001, 0.001, 1.0)
    pillar.keyframe_insert(data_path="scale", frame=78)

    # 2. Branching Procedural Lightning Bolts (12 dynamic arcs)
    random.seed(101)
    for i in range(12):
        curve_data = bpy.data.curves.new(f"Lightning_Branch_{i}", type='CURVE')
        curve_data.dimensions = '3D'
        curve_data.bevel_depth = random.uniform(0.08, 0.18)
        curve_data.bevel_resolution = 3
        
        spline = curve_data.splines.new('BEZIER')
        angle = (2 * math.pi / 12) * i + random.uniform(-0.2, 0.2)
        rad_ground = random.uniform(4.0, 14.0)
        
        # 4 points along branch from sky to ground
        spline.bezier_points.add(3)
        pts = spline.bezier_points
        # Top
        pts[0].co = (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(25.0, 38.0))
        pts[0].handle_left = pts[0].co + Vector((0, 0, 2))
        pts[0].handle_right = pts[0].co - Vector((0, 0, 2))
        # Mid high
        pts[1].co = (rad_ground * 0.3 * math.cos(angle) + random.uniform(-1, 1),
                     rad_ground * 0.3 * math.sin(angle) + random.uniform(-1, 1),
                     15.0 + random.uniform(-2, 2))
        pts[1].handle_left = pts[1].co + Vector((0, 0, 1.5))
        pts[1].handle_right = pts[1].co - Vector((0, 0, 1.5))
        # Mid low
        pts[2].co = (rad_ground * 0.7 * math.cos(angle) + random.uniform(-1, 1),
                     rad_ground * 0.7 * math.sin(angle) + random.uniform(-1, 1),
                     6.0 + random.uniform(-1, 1))
        pts[2].handle_left = pts[2].co + Vector((0, 0, 1))
        pts[2].handle_right = pts[2].co - Vector((0, 0, 1))
        # Ground hit
        pts[3].co = (rad_ground * math.cos(angle), rad_ground * math.sin(angle), 0.05)
        pts[3].handle_left = pts[3].co + Vector((0, 0, 0.5))
        pts[3].handle_right = pts[3].co - Vector((0, 0, 0.5))
        
        arc_obj = bpy.data.objects.new(f"Lightning_Arc_{i}", curve_data)
        arc_obj.data.materials.append(mats["Mat_Titan_Lightning_Branch"])
        col.objects.link(arc_obj)
        
        # Animate flicker & visibility
        arc_obj.scale = (0, 0, 0)
        arc_obj.keyframe_insert(data_path="scale", frame=1)
        arc_obj.keyframe_insert(data_path="scale", frame=33)
        # Burst on frame 34-65
        arc_obj.scale = (1, 1, 1)
        arc_obj.keyframe_insert(data_path="scale", frame=34 + (i % 3))
        arc_obj.scale = (0.2, 0.2, 0.2) if i % 2 == 0 else (1.2, 1.2, 1.2)
        arc_obj.keyframe_insert(data_path="scale", frame=44)
        arc_obj.scale = (1.1, 1.1, 1.1)
        arc_obj.keyframe_insert(data_path="scale", frame=54)
        arc_obj.scale = (0, 0, 0)
        arc_obj.keyframe_insert(data_path="scale", frame=70 + (i % 6))

    # 3. Ground Shockwave Ring
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=1.0, segments=64)
    # Extrude outward to create flat ring
    r_edges = list(bm.edges)
    ret = bmesh.ops.extrude_edge_only(bm, edges=r_edges)
    geom_extrude = ret['geom']
    verts_extruded = [e for e in geom_extrude if isinstance(e, bmesh.types.BMVert)]
    for v in verts_extruded:
        v.co.x *= 1.25
        v.co.y *= 1.25
    mesh = bpy.data.meshes.new("Shockwave_Ring_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    shockwave = bpy.data.objects.new("Shockwave_Ring", mesh)
    shockwave.location = (0, 0, 0.12)
    shockwave.scale = (0, 0, 0)
    shockwave.data.materials.append(mats["Mat_Shockwave"])
    col.objects.link(shockwave)
    
    # Animate Shockwave rapid expansion
    shockwave.keyframe_insert(data_path="scale", frame=1)
    shockwave.keyframe_insert(data_path="scale", frame=33)
    shockwave.scale = (18.0, 18.0, 1.0)
    shockwave.keyframe_insert(data_path="scale", frame=55)
    shockwave.scale = (32.0, 32.0, 1.0)
    shockwave.keyframe_insert(data_path="scale", frame=75)
    shockwave.scale = (0.001, 0.001, 0.001)
    shockwave.keyframe_insert(data_path="scale", frame=78)

def build_titan_skeleton(col, mats):
    log("Building Titan Skeletal Genesis (Ribcage & Spinal Column)...")
    skel_root = bpy.data.objects.new("Titan_Skeleton_Root", None)
    col.objects.link(skel_root)
    
    # Central massive spine column
    bm = bmesh.new()
    for seg in range(12):
        z = seg * 0.95
        bmesh.ops.create_cube(bm, size=0.9)
        # Shift and scale vertebra
        for v in bm.verts[-8:]:
            v.co.z += z
            v.co.x *= 0.9
            v.co.y *= 1.2
    mesh = bpy.data.meshes.new("Titan_Spine_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    spine = bpy.data.objects.new("Titan_Spine", mesh)
    spine.location = (0, 1.2, 2.5)
    spine.parent = skel_root
    spine.data.materials.append(mats["Mat_Titan_Skeleton"])
    col.objects.link(spine)

    # 14 Arched Ribs encircling torso
    for r in range(14):
        rib_z = 3.5 + r * 0.55
        rib_scale = math.sin((r / 14) * math.pi) * 4.2 + 1.2
        for side, sign in [("L", 1), ("R", -1)]:
            curve_data = bpy.data.curves.new(f"Titan_Rib_{r}_{side}", type='CURVE')
            curve_data.dimensions = '3D'
            curve_data.bevel_depth = 0.22
            curve_data.bevel_resolution = 4
            
            spline = curve_data.splines.new('BEZIER')
            spline.bezier_points.add(2)
            pts = spline.bezier_points
            
            # Spine attachment point
            pts[0].co = (sign * 0.5, 1.1, rib_z)
            pts[0].handle_left = pts[0].co + Vector((0, 0.5, 0))
            pts[0].handle_right = pts[0].co + Vector((sign * 1.5, 0, 0))
            # Mid arc
            pts[1].co = (sign * rib_scale, 0.2, rib_z - 0.3)
            pts[1].handle_left = pts[1].co + Vector((0, 1.0, 0))
            pts[1].handle_right = pts[1].co + Vector((0, -1.0, 0))
            # Sternum front
            pts[2].co = (sign * 0.6, -rib_scale * 0.65, rib_z - 0.7)
            pts[2].handle_left = pts[2].co + Vector((sign * 1.0, 0, 0))
            pts[2].handle_right = pts[2].co - Vector((sign * 0.5, 0, 0))
            
            rib_obj = bpy.data.objects.new(f"Rib_{r}_{side}", curve_data)
            rib_obj.parent = skel_root
            rib_obj.data.materials.append(mats["Mat_Titan_Skeleton"])
            col.objects.link(rib_obj)

    # Animate Skeleton Growth: bursts from ground zero with lightning
    skel_root.scale = (0, 0, 0)
    skel_root.keyframe_insert(data_path="scale", frame=1)
    skel_root.keyframe_insert(data_path="scale", frame=36)
    # Rapid expansion to full 15m scale by frame 65
    skel_root.scale = (1.0, 1.0, 1.0)
    skel_root.keyframe_insert(data_path="scale", frame=65)
    skel_root.scale = (1.08, 1.08, 1.08)
    skel_root.keyframe_insert(data_path="scale", frame=85)
    # Fades out / covered by flesh by frame 105
    skel_root.scale = (0.001, 0.001, 0.001)
    skel_root.keyframe_insert(data_path="scale", frame=108)

    return skel_root

def build_attack_titan(col, mats):
    log("Building 15-Meter Attack Titan Colossus (Geometry, Anatomy & Armature)...")
    
    # 1. Create Armature
    arm_data = bpy.data.armatures.new("Attack_Titan_Armature_Data")
    arm_obj = bpy.data.objects.new("Attack_Titan_Armature", arm_data)
    col.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    
    bpy.ops.object.mode_set(mode='EDIT')
    ebones = arm_data.edit_bones
    
    # Bone Hierarchy: 15-meter colossal proportions
    root = ebones.new("Root")
    root.head = (0, 0, 0)
    root.tail = (0, 0, 1.0)
    
    pelvis = ebones.new("Pelvis")
    pelvis.head = (0, 0, 7.2)
    pelvis.tail = (0, 0, 8.4)
    pelvis.parent = root
    
    spine1 = ebones.new("Spine1")
    spine1.head = (0, 0, 8.4)
    spine1.tail = (0, 0, 9.8)
    spine1.parent = pelvis
    
    spine2 = ebones.new("Spine2")
    spine2.head = (0, 0, 9.8)
    spine2.tail = (0, 0, 11.2)
    spine2.parent = spine1
    
    chest = ebones.new("Chest")
    chest.head = (0, 0, 11.2)
    chest.tail = (0, 0, 12.6)
    chest.parent = spine2
    
    neck = ebones.new("Neck")
    neck.head = (0, 0, 12.6)
    neck.tail = (0, -0.2, 13.4)
    neck.parent = chest
    
    head_b = ebones.new("Head")
    head_b.head = (0, -0.2, 13.4)
    head_b.tail = (0, -0.6, 14.7)
    head_b.parent = neck
    
    jaw_b = ebones.new("Jaw")
    jaw_b.head = (0, -0.4, 13.5)
    jaw_b.tail = (0, -1.1, 13.1)
    jaw_b.parent = head_b

    # Arms & Shoulders
    for side, sign, name in [("L", 1, "Left"), ("R", -1, "Right")]:
        clav = ebones.new(f"Clavicle_{side}")
        clav.head = (0, 0, 12.4)
        clav.tail = (sign * 1.5, -0.1, 12.5)
        clav.parent = chest
        
        arm = ebones.new(f"UpperArm_{side}")
        arm.head = (sign * 1.5, -0.1, 12.5)
        arm.tail = (sign * 3.2, -0.2, 9.8)
        arm.parent = clav
        
        forearm = ebones.new(f"Forearm_{side}")
        forearm.head = (sign * 3.2, -0.2, 9.8)
        forearm.tail = (sign * 4.2, -0.6, 6.8)
        forearm.parent = arm
        
        hand = ebones.new(f"Hand_{side}")
        hand.head = (sign * 4.2, -0.6, 6.8)
        hand.tail = (sign * 4.6, -0.8, 5.5)
        hand.parent = forearm

    # Legs
    for side, sign in [("L", 1), ("R", -1)]:
        thigh = ebones.new(f"Thigh_{side}")
        thigh.head = (sign * 0.9, 0, 7.2)
        thigh.tail = (sign * 1.2, -0.1, 3.8)
        thigh.parent = pelvis
        
        shin = ebones.new(f"Shin_{side}")
        shin.head = (sign * 1.2, -0.1, 3.8)
        shin.tail = (sign * 1.1, 0.1, 0.8)
        shin.parent = thigh
        
        foot = ebones.new(f"Foot_{side}")
        foot.head = (sign * 1.1, 0.1, 0.8)
        foot.tail = (sign * 1.1, -1.2, 0.0)
        foot.parent = shin

    bpy.ops.object.mode_set(mode='OBJECT')

    # 2. Sculpt Attack Titan Body Geometry
    log("Sculpting muscular anatomy: Chest, 8-pack, Lats, Arms, Legs...")
    
    # Muscular Torso & Chest Pectorals
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    # Shape torso into chiseled athletic titan V-taper
    for v in bm.verts:
        if v.co.z > 0: # Chest / upper torso
            v.co.x *= 3.4
            v.co.y *= 2.2
            v.co.z *= 2.4
        else: # Waist / pelvis
            v.co.x *= 2.1
            v.co.y *= 1.6
            v.co.z *= 2.0
    mesh = bpy.data.meshes.new("Titan_Torso_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    torso_obj = bpy.data.objects.new("Titan_Torso", mesh)
    torso_obj.location = (0, 0, 10.6)
    torso_obj.data.materials.append(mats["Mat_Titan_Muscle"])
    col.objects.link(torso_obj)
    
    # Defined 8-pack abdominal muscle plates
    for row in range(4):
        for side, sign in [("L", 1), ("R", -1)]:
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector((0.42, 0.22, 0.3)), verts=bm.verts)
            mesh = bpy.data.meshes.new(f"Titan_Abs_{row}_{side}_Mesh")
            bm.to_mesh(mesh)
            bm.free()
            ab_obj = bpy.data.objects.new(f"Titan_Abs_{row}_{side}", mesh)
            ab_obj.location = (sign * 0.48, -1.05, 8.6 + row * 0.65)
            ab_obj.parent = torso_obj
            ab_obj.data.materials.append(mats["Mat_Titan_Skin"])
            col.objects.link(ab_obj)

    # Chest Pectoral Plates
    for side, sign in [("L", 1), ("R", -1)]:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((0.85, 0.45, 0.65)), verts=bm.verts)
        mesh = bpy.data.meshes.new(f"Titan_Pec_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        pec_obj = bpy.data.objects.new(f"Titan_Pec_{side}", mesh)
        pec_obj.location = (sign * 0.95, -1.18, 11.5)
        pec_obj.parent = torso_obj
        pec_obj.data.materials.append(mats["Mat_Titan_Skin"])
        col.objects.link(pec_obj)

    # 3. Sculpt Attack Titan Head, Jagged Jaw, Tendons & Piercing Eyes
    log("Sculpting signature Attack Titan head: split jaw, ivory teeth, tendons, emerald eyes...")
    
    # Cranium / Upper Head with menacing heavy brow
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=18, radius=0.95)
    for v in bm.verts:
        if v.co.z > 0.1: # cranium & brow
            v.co.z *= 1.15
            if v.co.y < 0: # heavy protruding brow ridge
                v.co.y *= 1.45
                v.co.z -= 0.15
        else: # cheekbones & upper maxilla
            v.co.x *= 0.88
            v.co.y *= 1.1
    mesh = bpy.data.meshes.new("Titan_Head_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    head_obj = bpy.data.objects.new("Titan_Head", mesh)
    head_obj.location = (0, -0.3, 14.1)
    head_obj.data.materials.append(mats["Mat_Titan_Skin"])
    col.objects.link(head_obj)

    # Pointed Titan Ears (Demonic / Elven)
    for side, sign in [("L", 1), ("R", -1)]:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, segments=12, radius1=0.25, radius2=0.04, depth=0.9)
        mesh = bpy.data.meshes.new(f"Titan_Ear_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        ear = bpy.data.objects.new(f"Titan_Ear_{side}", mesh)
        ear.location = (sign * 0.92, 0.1, 14.2)
        ear.rotation_euler = (math.radians(-35), math.radians(sign * 45), math.radians(sign * -25))
        ear.parent = head_obj
        ear.data.materials.append(mats["Mat_Titan_Skin"])
        col.objects.link(ear)

    # The Iconic Exposed Teeth & Split Jaw (Mandible)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    # Shape into sharp predatory lower jaw
    for v in bm.verts:
        if v.co.y < 0: # chin tip
            v.co.x *= 0.65
            v.co.y *= 1.55
            v.co.z *= 0.6
        else: # jaw hinge width
            v.co.x *= 1.1
            v.co.z *= 1.1
    bmesh.ops.scale(bm, vec=Vector((0.8, 0.95, 0.5)), verts=bm.verts)
    mesh = bpy.data.meshes.new("Titan_Jaw_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    jaw_obj = bpy.data.objects.new("Titan_Jaw", mesh)
    jaw_obj.location = (0, -0.45, 13.3)
    jaw_obj.data.materials.append(mats["Mat_Titan_Jaw"])
    col.objects.link(jaw_obj)

    # Exposed Sharp Teeth (Upper and Lower Rows)
    for row_name, z_pos, parent_part in [("Upper", 13.55, head_obj), ("Lower", 13.4, jaw_obj)]:
        for t_idx in range(10):
            t_angle = (t_idx / 9.0) * math.pi - (math.pi / 2)
            t_x = math.sin(t_angle) * 0.48
            t_y = -math.cos(t_angle) * 0.65 - 0.15
            
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, segments=8, radius1=0.045, radius2=0.01, depth=0.18)
            mesh = bpy.data.meshes.new(f"Tooth_{row_name}_{t_idx}_Mesh")
            bm.to_mesh(mesh)
            bm.free()
            tooth = bpy.data.objects.new(f"Tooth_{row_name}_{t_idx}", mesh)
            tooth.location = (t_x, t_y, z_pos - (head_obj.location.z if parent_part == head_obj else jaw_obj.location.z))
            if row_name == "Lower":
                tooth.rotation_euler = (math.radians(180), 0, 0)
            tooth.parent = parent_part
            tooth.data.materials.append(mats["Mat_Titan_Jaw"])
            col.objects.link(tooth)

    # Jaw Muscle Tendons (Bridging upper maxilla to lower jaw)
    for side, sign in [("L", 1), ("R", -1)]:
        for tendon_i in range(3):
            bm = bmesh.new()
            make_cylinder(bm, radius=0.035, depth=0.45, segments=8)
            mesh = bpy.data.meshes.new(f"Tendon_{side}_{tendon_i}_Mesh")
            bm.to_mesh(mesh)
            bm.free()
            tendon = bpy.data.objects.new(f"Tendon_{side}_{tendon_i}", mesh)
            tendon.location = (sign * (0.68 + tendon_i * 0.05), -0.35 - tendon_i * 0.12, 13.45)
            tendon.parent = head_obj
            tendon.data.materials.append(mats["Mat_Titan_Tendons"])
            col.objects.link(tendon)

    # Piercing Emerald Titan Eyes (Glowing green orbs with point lights!)
    for side, sign in [("L", 1), ("R", -1)]:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.14)
        mesh = bpy.data.meshes.new(f"Titan_Eye_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        eye = bpy.data.objects.new(f"Titan_Eye_{side}", mesh)
        eye.location = (sign * 0.34, -0.72, 14.05)
        eye.parent = head_obj
        eye.data.materials.append(mats["Mat_Titan_Eyes"])
        col.objects.link(eye)
        
        # Emerald Eye Point Light casting green glare onto surrounding steam
        eye_light_data = bpy.data.lights.new(f"Titan_Eye_Light_{side}_Data", 'POINT')
        eye_light_data.color = (0.1, 1.0, 0.4)
        eye_light_data.energy = 450.0
        eye_light_data.shadow_soft_size = 0.2
        eye_light = bpy.data.objects.new(f"Titan_Eye_Light_{side}", eye_light_data)
        eye_light.location = (sign * 0.35, -0.85, 14.05)
        eye_light.parent = eye
        col.objects.link(eye_light)

    # Wild Flowing Titan Hair (Cascading mane swept back by thermal updraft)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=16, radius=1.35)
    for v in bm.verts:
        # Swept backward and upward in thermal updraft
        if v.co.y > -0.2:
            v.co.y *= 1.6
            v.co.z = v.co.z * 1.3 + (v.co.y * 0.4)
        else: # bangs around face
            v.co.y *= 1.1
            v.co.z -= 0.3
    mesh = bpy.data.meshes.new("Titan_Hair_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    titan_hair = bpy.data.objects.new("Titan_Hair", mesh)
    titan_hair.location = (0, 0.15, 14.3)
    titan_hair.parent = head_obj
    titan_hair.data.materials.append(mats["Mat_Titan_Hair"])
    col.objects.link(titan_hair)

    # 4. Sculpt Massive Titan Arms & Clenched Fists
    for side, sign in [("L", 1), ("R", -1)]:
        # Boulder Shoulder Deltoid
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=14, radius=1.1)
        mesh = bpy.data.meshes.new(f"Titan_Deltoid_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        delt = bpy.data.objects.new(f"Titan_Deltoid_{side}", mesh)
        delt.location = (sign * 2.3, -0.1, 12.3)
        delt.parent = torso_obj
        delt.data.materials.append(mats["Mat_Titan_Muscle"])
        col.objects.link(delt)
        
        # Biceps / Triceps Arm
        bm = bmesh.new()
        make_cylinder(bm, radius=0.75, depth=2.8, segments=16)
        mesh = bpy.data.meshes.new(f"Titan_Arm_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        arm_mesh_obj = bpy.data.objects.new(f"Titan_UpperArm_{side}", mesh)
        arm_mesh_obj.location = (sign * 2.6, -0.2, 10.5)
        arm_mesh_obj.parent = torso_obj
        arm_mesh_obj.data.materials.append(mats["Mat_Titan_Muscle"])
        col.objects.link(arm_mesh_obj)

        # Muscular Forearm
        bm = bmesh.new()
        make_cylinder(bm, radius=0.68, depth=2.6, segments=16)
        mesh = bpy.data.meshes.new(f"Titan_Forearm_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        forearm_mesh_obj = bpy.data.objects.new(f"Titan_Forearm_{side}", mesh)
        forearm_mesh_obj.location = (sign * 3.1, -0.4, 8.2)
        forearm_mesh_obj.parent = torso_obj
        forearm_mesh_obj.data.materials.append(mats["Mat_Titan_Muscle"])
        col.objects.link(forearm_mesh_obj)

        # Clenched Titan Fist
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((0.75, 0.95, 0.85)), verts=bm.verts)
        mesh = bpy.data.meshes.new(f"Titan_Fist_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        fist = bpy.data.objects.new(f"Titan_Fist_{side}", mesh)
        fist.location = (sign * 3.3, -0.6, 6.4)
        fist.parent = torso_obj
        fist.data.materials.append(mats["Mat_Titan_Skin"])
        col.objects.link(fist)

    # 5. Sculpt Powerful Muscular Titan Legs & Feet
    for side, sign in [("L", 1), ("R", -1)]:
        # Thigh (Quadriceps)
        bm = bmesh.new()
        make_cylinder(bm, radius=0.9, depth=3.4, segments=16)
        mesh = bpy.data.meshes.new(f"Titan_Thigh_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        thigh_obj = bpy.data.objects.new(f"Titan_Thigh_{side}", mesh)
        thigh_obj.location = (sign * 1.1, -0.1, 5.6)
        thigh_obj.parent = torso_obj
        thigh_obj.data.materials.append(mats["Mat_Titan_Muscle"])
        col.objects.link(thigh_obj)

        # Shin & Muscular Calves
        bm = bmesh.new()
        make_cylinder(bm, radius=0.75, depth=3.2, segments=16)
        mesh = bpy.data.meshes.new(f"Titan_Calf_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        shin_obj = bpy.data.objects.new(f"Titan_Shin_{side}", mesh)
        shin_obj.location = (sign * 1.1, 0.1, 2.4)
        shin_obj.parent = torso_obj
        shin_obj.data.materials.append(mats["Mat_Titan_Muscle"])
        col.objects.link(shin_obj)

        # Heavy Titan Foot planted in ground
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((0.75, 1.6, 0.55)), verts=bm.verts)
        mesh = bpy.data.meshes.new(f"Titan_Foot_{side}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        foot_obj = bpy.data.objects.new(f"Titan_Foot_{side}", mesh)
        foot_obj.location = (sign * 1.1, -0.5, 0.3)
        foot_obj.parent = torso_obj
        foot_obj.data.materials.append(mats["Mat_Titan_Skin"])
        col.objects.link(foot_obj)

    # 6. Bind Titan Meshes to Armature with Armature Modifier
    parent_titan_root = bpy.data.objects.new("Attack_Titan_Full_Model", None)
    col.objects.link(parent_titan_root)
    arm_obj.parent = parent_titan_root
    torso_obj.parent = parent_titan_root
    head_obj.parent = parent_titan_root
    jaw_obj.parent = parent_titan_root

    # 7. Animate The Complete Attack Titan Performance
    log("Keyframing Attack Titan performance: Crouched genesis -> Rising Colossus -> Iconic Roar -> Yeagerist Combat Stance...")
    
    # Hide before frame 75
    parent_titan_root.scale = (0, 0, 0)
    parent_titan_root.keyframe_insert(data_path="scale", frame=1)
    parent_titan_root.keyframe_insert(data_path="scale", frame=70)
    
    # Frame 75-110: Emerges in steam, predatory crouched genesis pose
    parent_titan_root.scale = (1.0, 1.0, 1.0)
    parent_titan_root.keyframe_insert(data_path="scale", frame=75)
    
    # Torso position & rotation animation
    torso_obj.location = (0, 0, 8.8)
    torso_obj.rotation_euler = (math.radians(28), 0, 0) # leaned forward crouch
    torso_obj.keyframe_insert(data_path="location", frame=75)
    torso_obj.keyframe_insert(data_path="rotation_euler", frame=75)
    
    head_obj.location = (0, -0.8, 12.6)
    head_obj.rotation_euler = (math.radians(-25), 0, 0) # head looking down
    head_obj.keyframe_insert(data_path="location", frame=75)
    head_obj.keyframe_insert(data_path="rotation_euler", frame=75)

    jaw_obj.location = (0, -0.9, 11.9)
    jaw_obj.rotation_euler = (math.radians(-25), 0, 0)
    jaw_obj.keyframe_insert(data_path="location", frame=75)
    jaw_obj.keyframe_insert(data_path="rotation_euler", frame=75)

    # Frame 115-150: Rises to towering 15-meter height!
    torso_obj.location = (0, 0, 10.6)
    torso_obj.rotation_euler = (math.radians(5), 0, 0)
    torso_obj.keyframe_insert(data_path="location", frame=140)
    torso_obj.keyframe_insert(data_path="rotation_euler", frame=140)

    head_obj.location = (0, -0.3, 14.1)
    head_obj.rotation_euler = (math.radians(0), 0, 0)
    head_obj.keyframe_insert(data_path="location", frame=140)
    head_obj.keyframe_insert(data_path="rotation_euler", frame=140)

    jaw_obj.location = (0, -0.45, 13.3)
    jaw_obj.rotation_euler = (math.radians(0), 0, 0)
    jaw_obj.keyframe_insert(data_path="location", frame=140)
    jaw_obj.keyframe_insert(data_path="rotation_euler", frame=140)

    # Frame 155-195: THE ATTACK TITAN ROAR!
    # Spine arches back, head snaps up to sky, jaw drops open wide!
    torso_obj.location = (0, 0.4, 10.8)
    torso_obj.rotation_euler = (math.radians(-22), 0, 0) # arched backward
    torso_obj.keyframe_insert(data_path="location", frame=170)
    torso_obj.keyframe_insert(data_path="rotation_euler", frame=170)

    head_obj.location = (0, 0.3, 14.3)
    head_obj.rotation_euler = (math.radians(-48), 0, 0) # looking straight up to heavens
    head_obj.keyframe_insert(data_path="location", frame=170)
    head_obj.keyframe_insert(data_path="rotation_euler", frame=170)

    # JAW OPENS WIDE FOR THE ROAR!
    jaw_obj.location = (0, -0.15, 13.1)
    jaw_obj.rotation_euler = (math.radians(-15), 0, 0)
    jaw_obj.keyframe_insert(data_path="location", frame=155)
    
    jaw_obj.location = (0, 0.1, 12.4)
    jaw_obj.rotation_euler = (math.radians(28), 0, 0) # mouth drops wide open!
    jaw_obj.keyframe_insert(data_path="location", frame=170)
    jaw_obj.keyframe_insert(data_path="rotation_euler", frame=170)

    # Roar sustains through frame 190
    torso_obj.keyframe_insert(data_path="location", frame=190)
    torso_obj.keyframe_insert(data_path="rotation_euler", frame=190)
    head_obj.keyframe_insert(data_path="location", frame=190)
    head_obj.keyframe_insert(data_path="rotation_euler", frame=190)
    jaw_obj.keyframe_insert(data_path="location", frame=190)
    jaw_obj.keyframe_insert(data_path="rotation_euler", frame=190)

    # Frame 205-240: THE YEAGERIST COMBAT STANCE
    # Lunges forward into low martial arts stance, fists up, emerald eyes locked on camera!
    torso_obj.location = (0, -0.6, 9.8)
    torso_obj.rotation_euler = (math.radians(16), math.radians(-8), 0)
    torso_obj.keyframe_insert(data_path="location", frame=220)
    torso_obj.keyframe_insert(data_path="rotation_euler", frame=220)

    head_obj.location = (0, -1.0, 13.5)
    head_obj.rotation_euler = (math.radians(14), math.radians(6), 0) # glaring forward
    head_obj.keyframe_insert(data_path="location", frame=220)
    head_obj.keyframe_insert(data_path="rotation_euler", frame=220)

    # Jaw tightly clenched shut
    jaw_obj.location = (0, -1.05, 12.8)
    jaw_obj.rotation_euler = (math.radians(14), math.radians(6), 0)
    jaw_obj.keyframe_insert(data_path="location", frame=220)
    jaw_obj.keyframe_insert(data_path="rotation_euler", frame=220)

    return parent_titan_root

def build_steam_system(col, mats):
    log("Building billowing superheated steam system...")
    steam_group = bpy.data.objects.new("Billowing_Steam_Group", None)
    col.objects.link(steam_group)
    
    random.seed(999)
    # Multiple expanding steam plume clusters
    for i in range(16):
        angle = random.uniform(0, 2 * math.pi)
        radius = random.uniform(0.5, 5.0)
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        z = random.uniform(0.5, 12.0)
        
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=random.uniform(1.2, 2.8))
        mesh = bpy.data.meshes.new(f"Steam_Plume_{i}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        
        plume = bpy.data.objects.new(f"Steam_Plume_{i}", mesh)
        plume.location = (x, y, z)
        plume.parent = steam_group
        plume.scale = (0, 0, 0)
        plume.data.materials.append(mats["Mat_Steam"])
        col.objects.link(plume)
        
        # Add displacement noise to simulate turbulent billowing clouds
        disp = plume.modifiers.new("SteamNoise", 'DISPLACE')
        tex = bpy.data.textures.new(f"SteamTurbulence_{i}", 'CLOUDS')
        tex.noise_scale = 0.8
        disp.texture = tex
        disp.strength = 0.6
        
        # Animate steam burst: swells after lightning at frame 45, rises and expands
        start_f = 42 + (i * 3)
        plume.keyframe_insert(data_path="scale", frame=1)
        plume.keyframe_insert(data_path="scale", frame=start_f)
        plume.keyframe_insert(data_path="location", frame=start_f)
        
        # Rapid swell
        plume.scale = (1.4, 1.4, 1.8)
        plume.keyframe_insert(data_path="scale", frame=start_f + 25)
        
        # Rise and disperse
        plume.location = (x * 1.8, y * 1.8, z + random.uniform(4.0, 9.0))
        plume.scale = (2.2, 2.2, 2.6)
        plume.keyframe_insert(data_path="location", frame=180)
        plume.keyframe_insert(data_path="scale", frame=180)
        
        # Dissipate towards end
        plume.scale = (0.2, 0.2, 0.2)
        plume.keyframe_insert(data_path="scale", frame=240)

def setup_lighting_and_atmosphere(col):
    log("Setting up dramatic lighting, lightning flash lamps, and stormy dusk sky...")
    
    # 1. Stormy Ambient World
    world = bpy.data.worlds.new("AOT_Storm_World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.02, 0.025, 0.04, 1.0) # Dark stormy slate/indigo
    bg.inputs["Strength"].default_value = 0.6
    bpy.context.scene.world = world

    # 2. Dramatic Rim Sun Light
    sun_data = bpy.data.lights.new("Sun_Rim_Data", 'SUN')
    sun_data.color = (0.75, 0.82, 0.95)
    sun_data.energy = 2.5
    sun_obj = bpy.data.objects.new("Sun_Rim", sun_data)
    sun_obj.rotation_euler = (math.radians(55), math.radians(-25), math.radians(45))
    col.objects.link(sun_obj)

    # 3. Ground Paths Core Light
    paths_light_data = bpy.data.lights.new("Paths_Core_Light_Data", 'POINT')
    paths_light_data.color = (1.0, 0.75, 0.2)
    paths_light_data.energy = 5000.0
    paths_light_data.shadow_soft_size = 2.0
    paths_light = bpy.data.objects.new("Paths_Core_Light", paths_light_data)
    paths_light.location = (0, 0, 0.5)
    col.objects.link(paths_light)

    # 4. Colossal Lightning Strike Flash Light (120,000 Watts at impact!)
    flash_data = bpy.data.lights.new("Lightning_Flash_Data", 'POINT')
    flash_data.color = (1.0, 0.92, 0.55)
    flash_data.energy = 0.0
    flash_obj = bpy.data.objects.new("Lightning_Flash_Lamp", flash_data)
    flash_obj.location = (0, 0, 12.0)
    col.objects.link(flash_obj)

    # Keyframe the blinding lightning flash
    flash_data.keyframe_insert(data_path="energy", frame=1)
    flash_data.keyframe_insert(data_path="energy", frame=32)
    # BOOM! Impact flash
    flash_data.energy = 120000.0
    flash_data.keyframe_insert(data_path="energy", frame=34)
    flash_data.energy = 45000.0
    flash_data.keyframe_insert(data_path="energy", frame=38)
    flash_data.energy = 95000.0 # secondary strike
    flash_data.keyframe_insert(data_path="energy", frame=44)
    flash_data.energy = 25000.0
    flash_data.keyframe_insert(data_path="energy", frame=56)
    flash_data.energy = 0.0
    flash_data.keyframe_insert(data_path="energy", frame=80)

def setup_cinematic_camera(col):
    log("Directing multi-stage dynamic camera choreography...")
    
    cam_data = bpy.data.cameras.new("AOT_Cinematic_Camera_Data")
    cam_data.lens = 50.0 # 50mm starting focal length
    cam_data.sensor_width = 36.0
    cam_obj = bpy.data.objects.new("AOT_Cinematic_Camera", cam_data)
    col.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    # 5 Dynamic Cinematic Shots / Camera Movement Stages:
    # Shot 1 (Frames 1-32): Medium close-up on Eren Yeager biting hand
    cam_obj.location = (0.0, -2.4, 1.55)
    cam_obj.rotation_euler = (math.radians(88), 0, 0)
    cam_data.lens = 50.0
    cam_obj.keyframe_insert(data_path="location", frame=1)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=1)
    cam_data.keyframe_insert(data_path="lens", frame=1)

    # Subtle push-in as he brings hand to mouth
    cam_obj.location = (-0.05, -2.15, 1.58)
    cam_obj.keyframe_insert(data_path="location", frame=24)

    # Shot 2 (Frames 33-55): THE STRIKE & CAMERA TRAUMA!
    # Violent shake and rapid backward pull
    cam_obj.location = (0.3, -4.8, 2.1)
    cam_obj.rotation_euler = (math.radians(82), math.radians(4), math.radians(-5))
    cam_data.lens = 40.0
    cam_obj.keyframe_insert(data_path="location", frame=35)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=35)
    cam_data.keyframe_insert(data_path="lens", frame=35)

    # Violent camera trauma oscillation (Frame 36-48)
    cam_obj.location = (-0.25, -5.2, 2.3)
    cam_obj.rotation_euler = (math.radians(85), math.radians(-6), math.radians(4))
    cam_obj.keyframe_insert(data_path="location", frame=40)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=40)

    # Shot 3 (Frames 56-135): Colossal Crane Shot
    # Camera sweeps wide and back to frame the rising 15-meter colossus through parting steam
    cam_obj.location = (-4.8, -14.5, 3.2)
    cam_obj.rotation_euler = (math.radians(72), 0, math.radians(16))
    cam_data.lens = 32.0 # Wide angle for colossal scale
    cam_obj.keyframe_insert(data_path="location", frame=100)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=100)
    cam_data.keyframe_insert(data_path="lens", frame=100)

    # Shot 4 (Frames 136-190): The Iconic Heroic Roar Shot!
    # Ultra-low-angle colossal perspective looking straight up at the 15m roaring titan
    cam_obj.location = (-2.2, -13.8, 1.8)
    cam_obj.rotation_euler = (math.radians(52), math.radians(2), math.radians(8))
    cam_data.lens = 28.0
    cam_obj.keyframe_insert(data_path="location", frame=168)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=168)
    cam_data.keyframe_insert(data_path="lens", frame=168)

    # Shot 5 (Frames 191-240): Push-in tracking towards Yeagerist combat stance
    # Menacing 3/4 angle focusing on the glowing emerald eyes and smoking jaw
    cam_obj.location = (-1.4, -9.2, 3.9)
    cam_obj.rotation_euler = (math.radians(66), math.radians(-4), math.radians(8))
    cam_data.lens = 42.0
    cam_obj.keyframe_insert(data_path="location", frame=230)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=230)
    cam_data.keyframe_insert(data_path="lens", frame=230)

def main():
    log("Starting Eren Yeager -> Attack Titan 3D Animation Scene Generator...")
    clear_all()
    
    scene = bpy.context.scene
    main_col = bpy.data.collections.new("AOT_Transformation_Scene")
    scene.collection.children.link(main_col)
    
    setup_render_settings(scene, total_frames=240, fps=24)
    mats = create_materials()
    
    build_environment(main_col, mats)
    build_eren_yeager(main_col, mats)
    build_lightning_and_shockwave(main_col, mats)
    build_titan_skeleton(main_col, mats)
    build_attack_titan(main_col, mats)
    build_steam_system(main_col, mats)
    
    setup_lighting_and_atmosphere(main_col)
    setup_cinematic_camera(main_col)
    
    # Save the complete .blend file!
    blend_path = "/home/admirer/workspace/blender_eren_titan/eren_titan_transformation.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    log(f"Project saved successfully: {blend_path}")

if __name__ == "__main__":
    main()
