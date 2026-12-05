import bpy
import time
import os

print("[AOT-RENDER] Loading project and preparing full animation render...")
blend_path = "/home/admirer/workspace/blender_eren_titan/eren_titan_transformation.blend"
bpy.ops.wm.open_mainfile(filepath=blend_path)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 240
scene.eevee.taa_render_samples = 12

# Output video settings
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
scene.render.ffmpeg.audio_codec = 'AAC'
scene.render.ffmpeg.audio_bitrate = 192

mp4_path = "/home/admirer/workspace/blender_eren_titan/eren_titan_transformation.mp4"
scene.render.filepath = mp4_path

# Verify / reload audio track in VSE
sfx_path = "/home/admirer/workspace/blender_eren_titan/aot_transformation_sfx.wav"
if not scene.sequence_editor:
    scene.sequence_editor_create()
# Clear existing sequences if any
for s in list(scene.sequence_editor.sequences):
    scene.sequence_editor.sequences.remove(s)
seq = scene.sequence_editor.sequences.new_sound(
    name="AOT_SFX",
    filepath=sfx_path,
    channel=1,
    frame_start=1
)
print(f"[AOT-RENDER] Synchronized audio track: {sfx_path}")

# Re-save .blend with these settings
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(f"[AOT-RENDER] Saved settings to {blend_path}")

# Start full animation render
print(f"[AOT-RENDER] Starting full 240-frame render -> {mp4_path} ...")
t0 = time.time()
bpy.ops.render.render(animation=True)
total_time = time.time() - t0
print(f"[AOT-RENDER] Full animation rendered in {total_time:.2f}s ({total_time/240:.2f}s/frame)!")
if os.path.exists(mp4_path):
    size_mb = os.path.getsize(mp4_path) / (1024 * 1024)
    print(f"[AOT-RENDER] Output video created successfully: {mp4_path} ({size_mb:.2f} MB)")
else:
    # Blender FFMPEG sometimes appends frame numbers like eren_titan_transformation0001-0240.mp4
    for fname in os.listdir("/home/admirer/workspace/blender_eren_titan/"):
        if fname.endswith(".mp4") and "eren_titan_transformation" in fname:
            src = os.path.join("/home/admirer/workspace/blender_eren_titan/", fname)
            os.rename(src, mp4_path)
            print(f"[AOT-RENDER] Renamed {fname} -> {mp4_path}")
            break
