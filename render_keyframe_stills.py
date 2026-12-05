import bpy
import time

scene = bpy.context.scene
scene.eevee.taa_render_samples = 16
scene.render.image_settings.file_format = 'PNG'

keyframes = [
    (24, "f024_eren_bite.png", "Human Eren biting hand / blood spark"),
    (35, "f035_lightning_strike.png", "Titan lightning detonation & ground shockwave"),
    (65, "f065_skeleton_paths.png", "Molten Titan skeletal genesis & levitating debris"),
    (170, "f170_titan_roar.png", "Colossal Attack Titan battle roar / open split jaw"),
    (225, "f225_combat_stance.png", "Attack Titan Yeagerist combat stance & glowing emerald eyes")
]

for frame_num, filename, desc in keyframes:
    scene.frame_set(frame_num)
    out_path = f"/home/admirer/workspace/blender_eren_titan/{filename}"
    scene.render.filepath = out_path
    print(f"Rendering frame {frame_num}: {desc} -> {out_path} ...")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"Finished frame {frame_num} in {time.time()-t0:.2f}s")

print("All milestone stills rendered successfully!")
