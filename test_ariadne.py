import json,pathlib,tempfile,unittest
from ariadne import Notebook,finite_test,validate,research
class Fake:
 def chat(self,model,prompt,review=False):
  ids=[x["id"] for x in json.loads(prompt)["notebook_excerpts"]]
  return json.dumps({"summary":"A testable idea, not a proof.","entries":[{"kind":"hypothesis","title":"Connection","body":"This might fail outside the finite range.","links":ids+[-99]}],"experiment":{"type":"collatz","start":1,"end":100,"limit":500}})
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.path=pathlib.Path(self.tmp.name)/"test.sqlite";self.b=Notebook(self.path);self.t=self.b.topic("Research")
 def tearDown(self):self.tmp.cleanup()
 def test_revision(self):
  a=self.b.add(self.t,"scrap","Before","original");v=self.b.add(self.t,"revision","After","new",parent=a);b=Notebook(self.path)
  self.assertEqual(b.entry(self.t,a)["body"],"original");self.assertEqual(b.entry(self.t,a)["children"],[v]);self.assertEqual(b.entry(self.t,v)["parent"],a)
 def test_revisit(self):
  a=self.b.add(self.t,"question","Old question","Forgotten");b=self.b.add(self.t,"scrap","Old scrap","A note")
  for i in range(20):self.b.add(self.t,"scrap",str(i),"Recent")
  ids={r["id"] for r in self.b.context(self.t,"unrelated")};self.assertIn(a,ids);self.assertIn(b,ids)
 def test_revisit_rotation(self):
  a=self.b.add(self.t,"question","Early question","First")
  b=self.b.add(self.t,"question","Later question","Second")
  self.assertEqual(self.b.next_revisit(self.t)["id"],a)
  research(self.b,Fake(),self.t,"fake","Revisit","revisit",a)
  self.assertEqual(self.b.next_revisit(self.t)["id"],b)
  self.b.add(self.t,"resolution","Closed","Resolved",parent=b)
  self.assertNotEqual(self.b.next_revisit(self.t)["id"],b)
 def test_boundary(self):
  a=self.b.add(self.b.topic("Separate"),"scrap","Private","Elsewhere")
  self.assertNotIn(a,[r["id"] for r in self.b.context(self.t,"Private")])
  with self.assertRaises(ValueError):self.b.add(self.t,"revision","bad","bad",parent=a)
 def test_proposals(self):
  a=self.b.add(self.t,"scrap","Seed","source");ids=research(self.b,Fake(),self.t,"fake","Explore",selected=a)
  self.assertEqual(len(ids),3);r=self.b.entry(self.t,ids[1]);self.assertIn("unverified",r["source"]);self.assertEqual(r["links"],[a]);self.assertEqual(self.b.logs(self.t)[0]["status"],"completed")
 def test_review(self):
  a=self.b.add(self.t,"hypothesis","Seed","source");ids=research(self.b,Fake(),self.t,"fake","challenge","review",a);self.assertEqual(self.b.entry(self.t,ids[1])["kind"],"critique")
 def test_failure(self):
  class Bad:
   def chat(self,*args):return "Not JSON"
  with self.assertRaises(ValueError):research(self.b,Bad(),self.t,"fake","claim")
  self.assertEqual(self.b.logs(self.t)[0]["status"],"failed");self.assertEqual(self.b.entries(self.t),[])
 def test_finite(self):
  x=finite_test({"type":"collatz","start":1,"end":100,"limit":500});self.assertEqual(x["reached_one"],100);self.assertIn("no proof",x["scope"])
  self.assertEqual(finite_test({"type":"collatz","start":3,"end":3,"limit":1})["unresolved_count"],1)
  for s in [{"type":"bad"},{"type":"collatz","start":1,"end":1000000,"limit":9},{"type":"collatz","start":True,"end":3,"limit":5}]:
   with self.assertRaises(ValueError):validate(s)
 def test_export(self):
  n=self.b.add(self.t,"scrap","Seed","value");p=self.path.parent/"export.json";q=self.path.parent/"backup.sqlite"
  self.b.export(self.t,p);self.assertEqual(json.loads(p.read_text())["entries"][0]["id"],n);self.b.backup(q);self.assertEqual(Notebook(q).entry(self.t,n)["body"],"value")
if __name__=="__main__":unittest.main(verbosity=2)
