"""Run with: python -m unittest discover -s tests"""
import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from fit_camera import fit, project


class CameraTests(unittest.TestCase):
    def test_projection_center(self):
        p = [math.radians(-55), math.radians(25), 8, 0, 0, 0]
        u, v = project((0, 0, 0), p, 800, 600, math.radians(50))
        self.assertAlmostEqual(u, 400)
        self.assertAlmostEqual(v, 300)

    def test_fit_synthetic_landmarks(self):
        pose = [math.radians(-48), math.radians(31), 9, 0.2, -0.1, 0.3]
        xyz = [(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0),
               (-1,-1,2),(1,-1,2),(1,1,2),(-1,1,2)]
        points = [{"xyz": p, "pixel": project(p, pose, 800, 600, math.radians(50))}
                  for p in xyz]
        result = fit({"width":800, "height":600, "points":points,
                      "initial":{"yaw_degrees":-55,"pitch_degrees":25,"distance":8}})
        self.assertLess(result["rms_pixels"], 1.0)

    def test_reject_too_few_landmarks(self):
        with self.assertRaises(ValueError):
            fit({"width":800, "height":600, "points":[]})


class ExampleTests(unittest.TestCase):
    def test_examples_have_valid_references(self):
        for path in sorted((ROOT / "examples").glob("*.json")):
            with self.subTest(path=path.name):
                spec = json.loads(path.read_text(encoding="utf-8"))
                names = set()
                for obj in spec["objects"]:
                    self.assertNotIn(obj["name"], names)
                    if "parent" in obj:
                        self.assertIn(obj["parent"], names)
                    names.add(obj["name"])
                    if "material" in obj:
                        self.assertIn(obj["material"], spec["materials"])
                    if obj["type"] == "mesh":
                        for face in obj["faces"]:
                            self.assertGreaterEqual(len(face), 3)
                            self.assertTrue(all(0 <= i < len(obj["vertices"]) for i in face))
                    if obj["type"] == "curve":
                        self.assertGreaterEqual(len(obj["points"]), 2)


if __name__ == "__main__":
    unittest.main()
