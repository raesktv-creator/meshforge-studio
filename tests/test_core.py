import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('core', Path(__file__).resolve().parents[1]/'meshforge_studio'/'core.py')
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)

class AuditTests(unittest.TestCase):
    def test_quad(self):
        s=core.audit(range(5),[(0,1),(1,2),(2,3),(3,0)],[[0,1,2,3]],[1], [[(0,0),(1,0),(1,1),(0,1)]])
        self.assertEqual(s['quads'],1)
        self.assertEqual(s['triangles'],2)
        self.assertEqual(s['boundary_edges'],4)
        self.assertEqual(s['loose_vertices'],1)
        self.assertEqual(s['uv_zero_area_faces'],0)
    def test_degenerate_and_outside(self):
        s=core.audit(range(4),[(0,1),(1,2),(2,0),(2,3)],[[0,1,2]],[0], [[(2,0),(2,0),(2,0)]])
        self.assertEqual(s['zero_area_faces'],1)
        self.assertEqual(s['loose_edges'],1)
        self.assertEqual(s['uv_zero_area_faces'],1)
        self.assertEqual(s['uv_outside_01_faces'],1)
    def test_three_faces_share_edge(self):
        f=[[0,1,2],[1,0,3],[0,1,4]]
        e=sorted({tuple(sorted((a,b))) for p in f for a,b in zip(p,p[1:]+p[:1])})
        s=core.audit(range(5),e,f,[1,1,1])
        self.assertEqual(s['multi_face_edges'],1)
        self.assertFalse(s['has_uv'])
    def test_nonfinite_uv(self):
        s=core.audit(range(3),[(0,1),(1,2),(2,0)],[[0,1,2]],[1], [[(float('nan'),0),(1,0),(0,1)]])
        self.assertEqual(s['uv_nonfinite_faces'],1)
    def test_empty(self):
        self.assertEqual(core.audit([],[],[],[])['faces'],0)

if __name__=='__main__': unittest.main()
