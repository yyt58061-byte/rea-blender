"""Fit a look-at camera to manually identified 3D/2D landmark pairs."""
import argparse
import json
import math
from pathlib import Path


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def unit(a):
    n = math.sqrt(dot(a, a))
    if n < 1e-9:
        raise ValueError("Degenerate camera direction")
    return tuple(x/n for x in a)


def pose(params):
    yaw, pitch, distance, x, y, z = params
    target = (x, y, z)
    direction = (math.cos(pitch)*math.cos(yaw), math.cos(pitch)*math.sin(yaw), math.sin(pitch))
    location = tuple(t + distance*d for t, d in zip(target, direction))
    forward = unit(sub(target, location))
    right = unit(cross(forward, (0, 0, 1)))
    up = cross(right, forward)
    return location, target, forward, right, up


def project(point, params, width, height, fov, ortho_scale=None):
    loc, _, forward, right, up = pose(params)
    rel = sub(point, loc)
    depth = dot(rel, forward)
    if depth <= 1e-6:
        raise ValueError("Landmark is behind the camera")
    factor = width / ortho_scale if ortho_scale else width / (2 * math.tan(fov/2) * depth)
    return width/2 + dot(rel, right)*factor, height/2 - dot(rel, up)*factor


def fit(spec):
    width, height = spec["width"], spec["height"]
    pairs = spec["points"]
    if width <= 0 or height <= 0 or len(pairs) < 4:
        raise ValueError("Positive image size and at least four landmarks are required")
    initial = spec.get("initial", {})
    fov = math.radians(initial.get("fov_degrees", 50))
    if not 0 < fov < math.pi:
        raise ValueError("Field of view must be between 0 and 180 degrees")
    ortho = initial.get("ortho_scale")
    if ortho is not None and ortho <= 0:
        raise ValueError("Orthographic scale must be positive")
    target = initial.get("target", [sum(p["xyz"][i] for p in pairs)/len(pairs) for i in range(3)])
    extent = max(math.sqrt(dot(sub(p["xyz"], target), sub(p["xyz"], target))) for p in pairs)
    extent = max(extent, 0.01)
    params = [math.radians(initial.get("yaw_degrees", -55)),
              math.radians(initial.get("pitch_degrees", 25)),
              initial.get("distance", extent*4), *target]
    if params[2] <= 0:
        raise ValueError("Camera distance must be positive")

    def error(p):
        if abs(p[1]) >= math.radians(89) or p[2] <= 0:
            return float("inf")
        total = 0
        try:
            for pair in pairs:
                u, v = project(pair["xyz"], p, width, height, fov, ortho)
                a, b = pair["pixel"]
                total += (u-a)**2 + (v-b)**2
        except ValueError:
            return float("inf")
        return total / len(pairs)

    steps = [0.4, 0.25, extent, extent*0.4, extent*0.4, extent*0.4]
    if ortho:
        steps[2] = 0  # Orthographic distance is unobservable from image landmarks.
    score = error(params)
    for _ in range(240):
        improved = False
        for i, step in enumerate(steps):
            if not step:
                continue
            for sign in (1, -1):
                candidate = params.copy()
                candidate[i] += sign * step
                value = error(candidate)
                if value < score:
                    params, score = candidate, value
                    improved = True
        if not improved:
            steps = [s*0.65 for s in steps]
        if max(steps) < 1e-6:
            break
    if not math.isfinite(score):
        raise ValueError("No valid pose found; change the initial camera")
    loc, target, *_ = pose(params)
    camera = {"location": loc, "target": target, "ortho": bool(ortho)}
    if ortho:
        camera["scale"] = ortho
    else:
        camera["lens"] = 36 / (2 * math.tan(fov/2))
    return {"camera": camera, "rms_pixels": math.sqrt(score),
            "note": "Fixed field of view or orthographic scale. Check the rendered overlay."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("landmarks", type=Path)
    args = parser.parse_args()
    print(json.dumps(fit(json.loads(args.landmarks.read_text(encoding="utf-8"))), indent=2))
