import json,pathlib,tempfile,unittest
from ariadne import Notebook
from move_lab import simulate,state_id,design,choose_base
from gridlab import search_grid,verify_grid
class MoveTests(unittest.TestCase):
 def test_id(self):
  self.assertEqual(state_id(4,[(1,1),(2,3)]),state_id(4,[(2,3),(1,1)]));self.assertNotEqual(state_id(5,[(1,1),(2,3)]),state_id(4,[(1,1),(2,3)]))
 def test_rejection_preserves_state(self):
  r=simulate(4,[[1,1],[2,2]],{"steps":[{"op":"replace","add":[[3,3]],"remove":[]},{"op":"arbitrary_code","code":"no"}]})
  self.assertEqual(r["start"]["state_id"],r["final"]["state_id"])
  self.assertFalse(any(t["accepted"] for t in r["trials"]));self.assertEqual(r["trials"][0]["candidate"]["reason"],"Collinear triple")
 def test_reversible_moves(self):
  r=simulate(4,[[1,1],[2,3],[4,2]],{"steps":[{"op":"rotate_square","x":1,"y":1,"size":4,"turns":1},{"op":"rotate_square","x":1,"y":1,"size":4,"turns":3}]})
  self.assertTrue(all(t["accepted"] for t in r["trials"]));self.assertEqual(r["start"]["state_id"],r["final"]["state_id"])
 def test_partial_region(self):
  r=simulate(4,[[1,1],[2,1],[3,2]],{"steps":[{"op":"shift_region","x":1,"y":1,"width":2,"height":1,"dx":2,"dy":1}]})
  self.assertFalse(r["trials"][0]["accepted"]);self.assertEqual(r["trials"][0]["reason"],"Transformation creates duplicate point")
 def test_insertion(self):
  r=simulate(4,[[1,1],[2,3]],{"steps":[{"op":"insert_legal","strategy":"max_future"},{"op":"insert_legal","strategy":"first"}]})
  self.assertEqual(r["delta_count"],2);self.assertTrue(verify_grid(4,r["final"]["points"])["valid"])
 def test_design_provenance(self):
  with tempfile.TemporaryDirectory() as d:
   b=Notebook(pathlib.Path(d)/"test.db");topic=b.topic("No three in a line")
   n=b.add(topic,"finite test","Starting grid",json.dumps(search_grid(8,100,42,1)),"Exact source")
   def fake(c,m,p):return json.dumps({"name":"Try two moves","rationale":"Finite experiment","next_question":"Repeat at another scale","steps":[{"op":"rotate_square","x":1,"y":1,"size":8,"turns":1},{"op":"insert_legal","strategy":"first"}]})
   r,ids=design(b,None,"fake",fake)
   self.assertEqual(b.entry(topic,ids[0])["parent"],n)
   self.assertIn("Unverified",b.entry(topic,ids[0])["source"])
   self.assertEqual(b.entry(topic,ids[1])["parent"],ids[0])
   self.assertEqual(b.logs(topic)[0]["status"],"completed")
   self.assertTrue(r["final"]["valid"])
if __name__=="__main__":unittest.main(verbosity=2)
