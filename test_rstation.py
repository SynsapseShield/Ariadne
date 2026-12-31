import json,pathlib,tempfile,threading,unittest
from ariadne import Notebook
from rstation_research import PublicFeed,import_papers,peer_pass,cycles
from gridlab import verify_grid,search_grid
from test_ariadne import Fake
class FakeFeed:
 def __init__(self,problem,folder):
  self.problem=problem;self.focus={"p_vs_np":"P versus NP","no_three_in_line":"No three in a line"}[problem];self.folder=folder;self.reads=0
 def papers(self):return [{"paper_id":self.problem+"_1","version":1,"title":"Fictional paper for tests","author":"test","abstract":"A restricted claim.","url":f"/problems/{self.problem}/papers/1/v1"}]
 def posts(self):return [{"post_number":1,"revision":1,"title":"Test post","preview":"Question", "author":"test"}]
 def paper(self,item):self.reads+=1;return ("A deliberately fictional manuscript with a restricted claim.",self.folder/"test.md")
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.folder=pathlib.Path(self.tmp.name);self.b=Notebook(self.folder/"db.sqlite")
 def tearDown(self):self.tmp.cleanup()
 def test_source_scope_and_dedupe(self):
  a=FakeFeed("p_vs_np",self.folder);b=FakeFeed("no_three_in_line",self.folder)
  self.assertEqual(len(import_papers(self.b,a)),2);self.assertEqual(import_papers(self.b,a),[])
  self.assertEqual(len(import_papers(self.b,b)),2)
  self.assertTrue(all("p_vs_np" not in r["body"] for r in self.b.entries(self.b.topic(b.focus))))
 def test_peer_review_link(self):
  f=FakeFeed("no_three_in_line",self.folder);import_papers(self.b,f);ids=peer_pass(self.b,Fake(),f,"fake");t=self.b.topic(f.focus)
  self.assertEqual(f.reads,1);root=self.b.entry(t,ids[0]);source=self.b.entry(t,root["parent"])
  self.assertIn("no_three_in_line_1 v1",source["source"]);self.assertIn("unverified",root["source"])
 def test_stop_and_bounded_run(self):
  f=FakeFeed("no_three_in_line",self.folder);stop=threading.Event();stop.set();cycles(self.b,Fake(),f,"fake",1,10,stop)
  self.assertEqual(self.b.logs(self.b.topic(f.focus)),[])
  stop.clear();cycles(self.b,Fake(),f,"fake",1,10,stop)
  self.assertEqual(len(self.b.logs(self.b.topic(f.focus))),1)
  self.assertTrue(any(r["kind"]=="finite test" for r in self.b.entries(self.b.topic(f.focus))))
 def test_grid(self):
  self.assertFalse(verify_grid(4,[[1,1],[2,3],[3,1],[4,3],[2,1]])["valid"])
  r=search_grid(6,100,42,1);self.assertTrue(r["valid"]);self.assertTrue(verify_grid(6,r["points"])["valid"])
 def test_allowlisted_topics(self):
  with self.assertRaises(ValueError):PublicFeed(problem="private")
if __name__=="__main__":unittest.main(verbosity=2)
