import importlib.util
from pathlib import Path
import unittest
from math import dist
spec=importlib.util.spec_from_file_location("geometry",Path(__file__).resolve().parents[1]/"meshforge_studio"/"geometry.py")
g=importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


class GeometryTests(unittest.TestCase):
    def test_connected_faces(self):
        f=[[0,1,2],[2,1,3]]
        uv=[[(0,0),(1,0),(0,1)],[(0,1),(1,0),(1,1)]]
        self.assertEqual(g.uv_islands(f,uv),[[0,1]])
        p=g.pack_uv_grid(f,uv)
        self.assertEqual(p[0][1],p[1][1])
        self.assertEqual(p[0][2],p[1][0])

    def test_seam_split(self):
        f=[[0,1,2],[2,1,3]]
        uv=[[(0,0),(1,0),(0,1)],[(2,1),(3,0),(3,1)]]
        self.assertEqual(len(g.uv_islands(f,uv)),2)
        a,b=g.pack_uv_grid(f,uv)
        self.assertLess(max(p[0] for p in a),min(p[0] for p in b))
        self.assertTrue(all(0<=x<=1 for face in (a,b) for p in face for x in p))

    def test_preserves_ratio(self):
        uv=[[(0,0),(4,0),(4,2),(0,2)]]
        p=g.pack_uv_grid([[0,1,2,3]],uv)[0]
        self.assertAlmostEqual(dist(p[0],p[1])/dist(p[1],p[2]),2)
        self.assertEqual(uv[0][1],(4,0))

    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            g.pack_uv_grid([[0,1,2]],[[(0,0),(1,0),(float("nan"),0)]])

    def test_ribbon_topology_and_uv(self):
        v,f,uv=g.hair_ribbon([(0,0,0),(0,0,1),(0,0,3)],2,.5)
        self.assertEqual(len(v),6)
        self.assertEqual(len(f),2)
        self.assertAlmostEqual(dist(v[0],v[1]),2)
        self.assertAlmostEqual(dist(v[-2],v[-1]),1)
        self.assertAlmostEqual(uv[2][1],1/3)
        self.assertEqual(uv[-1],(1,1))

    def test_bent_ribbon(self):
        v,f,uv=g.hair_ribbon([(0,0,0),(0,0,1),(1,0,1),(1,1,1)],1,1)
        self.assertEqual(len(f),3)
        for i in range(0,len(v),2):
            self.assertAlmostEqual(dist(v[i],v[i+1]),1)

    def test_duplicate_path_points(self):
        v,f,uv=g.hair_ribbon([(0,0,0),(0,0,0),(0,1,0)],1)
        self.assertEqual(len(f),1)
        with self.assertRaises(ValueError):
            g.hair_ribbon([(0,0,0)],1)
