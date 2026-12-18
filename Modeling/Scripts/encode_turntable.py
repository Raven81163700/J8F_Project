"""Encode the PNG sequence made by turntable.py, using Blender 4.5 LTS in background.
Run blender -b --factory-startup --python-exit-code 1 -P encode_turntable.py
after rendering with the same J8_WORK (or J8_DEST) environment variable.
"""
import bpy
import json
import os
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from settings import BASE, CACHE


def encode():
    if not bpy.app.background:
        raise RuntimeError("Run in a separate background Blender session.")
    src = Path(os.environ.get("J8_DEST", CACHE / "Turntable")).resolve()
    meta = json.loads((src / "poses.json").read_text(encoding="utf8"))
    count, fps, width = (int(meta[k]) for k in ("count", "fps", "width"))
    height = round(width * 9 / 16)
    dst = BASE / "Renders" / "J8F_Turntable.mp4"
    preview = int(os.environ.get("J8_PREVIEW_FRAMES", 0))
    if preview > 0:
        count = min(preview, count)
        dst = CACHE / "preview_turntable.mp4"
    if count < 1 or width % 2 or height % 2:
        raise ValueError("Expected one or more frames with even width and height.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    files = [src / f"view_{i:04d}.png" for i in range(count)]
    for file in files:
        with file.open("rb") as stream:
            header = stream.read(24)
            stream.seek(-8, 2)
            end = stream.read()
        if (header[:8] != b"\x89PNG\r\n\x1a\n" or
                struct.unpack(">II", header[16:24]) != (width, height) or
                end != b"IEND\xaeB\x60\x82"):
            raise ValueError(f"Check incomplete or mismatched frame {file.name}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    render = scene.render
    render.resolution_x, render.resolution_y = width, height
    render.resolution_percentage = 100
    render.pixel_aspect_x = render.pixel_aspect_y = 1
    render.fps, render.fps_base = fps, 1
    render.use_sequencer = True
    scene.frame_start, scene.frame_end = 1, count
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    scene.sequencer_colorspace_settings.name = "sRGB"
    editor = scene.sequence_editor_create()
    strip = editor.strips.new_image("J8F", str(files[0]), channel=1, frame_start=1)
    for file in files[1:]:
        strip.elements.append(file.name)
    strip.frame_final_duration = count
    if len(strip.elements) != count or strip.frame_final_end != count + 1:
        raise RuntimeError("Image strip timing mismatch")
    render.image_settings.file_format = "FFMPEG"
    ff = render.ffmpeg
    ff.format = "MPEG4"
    ff.codec = "H264"
    ff.constant_rate_factor = "PERC_LOSSLESS"
    ff.ffmpeg_preset = "GOOD"
    ff.gopsize = fps
    ff.audio_codec = "NONE"
    with TemporaryDirectory(dir=dst.parent, prefix="encode_") as tmp:
        render.filepath = str(Path(tmp) / "sequence.mp4")
        result = bpy.ops.render.render(animation=True)
        videos = list(Path(tmp).glob("*.mp4"))
        if "FINISHED" not in result or len(videos) != 1 or videos[0].stat().st_size == 0:
            raise RuntimeError(f"Encoding failed: {result}, {videos}")
        videos[0].replace(dst)
    print("ENCODED", dst.name, width, height, fps, count, dst.stat().st_size, flush=True)


if __name__ == "__main__":
    encode()

