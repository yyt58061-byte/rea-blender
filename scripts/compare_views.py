"""Make a side-by-side and overlay comparison in Blender.

Inputs must have identical dimensions and already share the same camera crop.
The reported error is a pixel difference indicator, not a style score.
"""
import argparse
from array import array
import json
import math
from pathlib import Path
import sys


def compare(reference_path, render_path, output_path):
    import bpy
    output = Path(output_path).resolve()
    if output.exists() or not output.parent.is_dir() or output.suffix.lower() != ".png":
        raise ValueError("Choose a new PNG in an existing directory")
    images = []
    try:
        for path in (reference_path, render_path):
            images.append(bpy.data.images.load(str(Path(path).resolve()), check_existing=False))
        width, height = images[0].size
        if tuple(images[1].size) != (width, height) or not width or not height:
            raise ValueError("Images must have identical, nonzero dimensions")
        if width * height > 16_777_216:
            raise ValueError("Use a smaller comparison crop to limit memory use")
        buffers = []
        for image in images:
            values = array("f", [0]) * (width * height * 4)
            image.pixels.foreach_get(values)
            buffers.append(values)
        a, b = buffers
        stride = width * 4
        pixels = array("f")
        squared = 0.0
        for y in range(height):
            start, end = y * stride, (y + 1) * stride
            left, right = a[start:end], b[start:end]
            pixels.extend(left)
            pixels.extend(right)
            for i, (x, z) in enumerate(zip(left, right)):
                if i % 4 == 3:
                    pixels.append(1.0)
                else:
                    pixels.append((x + z) / 2)
                    squared += (x - z) ** 2
        result = bpy.data.images.new("REA comparison", width=width * 3, height=height)
        images.append(result)
        result.pixels.foreach_set(pixels)
        result.filepath_raw = str(output)
        result.file_format = "PNG"
        result.save()
        return {"output": str(output), "rgb_rmse": math.sqrt(squared / (width * height * 3)),
                "panels": ["reference", "render", "50% overlay"]}
    finally:
        for image in reversed(images):
            bpy.data.images.remove(image)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--render", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    print(json.dumps(compare(args.reference, args.render, args.output), indent=2))
