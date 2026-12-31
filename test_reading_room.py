import json,tempfile,unittest,pathlib
from ariadne import Notebook
from reading_room import split_text,catalog_items,sync,read_step,TOPIC,CHUNK_SOURCE,SYN_SOURCE
class Feed:
 def __init__(self):self.visits=[]
 def get(self,path):
  self.visits.append(path)
  item=lambda n:{"paper_id":f"no_three_in_line_{n}","version":1,"title":f"Paper {n}","author":"test","abstract":"A"}
  if "cursor" not in path:return {"items":[item(2)],"has_more":True,"next":"https://rstation.ai/api/v1/problems/no_three_in_line/papers?view=abstracts&limit=50&cursor=test"}
  return {"items":[item(1)],"has_more":False,"next":None}
 def paper(self,meta):return ("Beginning\n"+("body line\n"*420),"fake")
def ask(book,client,t,model,focus,mode,parent):
 return [book.add(t,"scrap",mode,"test summary, not independently verified","test model",parent)]
class Tests(unittest.TestCase):
 def test_split_exact(self):
  s="a"*5000+"\n"+"b"*5000
  chunks=split_text(s)
  self.assertEqual("".join(x[2] for x in chunks),s)
  self.assertEqual(chunks[-1][1],len(s));self.assertTrue(all(len(x[2])<=3800 for x in chunks))
 def test_pagination(self):
  f=Feed();self.assertEqual([x["paper_id"] for x in catalog_items(f)],["no_three_in_line_1","no_three_in_line_2"])
  self.assertEqual(len(f.visits),2)
 def test_resume_and_synthesis(self):
  with tempfile.TemporaryDirectory() as d:
   b=Notebook(pathlib.Path(d)/"db");f=Feed();_,ids=sync(b,f);t=b.topic(TOPIC)
   first=read_step(b,None,f,"fake",ids,lambda x:None,ask)
   self.assertEqual(first["kind"],"chunk");self.assertEqual(first["completed"],1)
   b=Notebook(pathlib.Path(d)/"db")
   second=read_step(b,None,f,"fake",ids,lambda x:None,ask)
   self.assertEqual(second["completed"],2)
   third=read_step(b,None,f,"fake",ids,lambda x:None,ask)
   self.assertEqual(third["kind"],"synthesis")
   self.assertEqual(sum(r["source"]==CHUNK_SOURCE for r in b.entries(t)),2)
   self.assertEqual(sum(r["source"]==SYN_SOURCE for r in b.entries(t)),1)
   self.assertNotEqual(read_step(b,None,f,"fake",ids,lambda x:None,ask)["paper"],first["paper"])
 def test_invalid_redirect(self):
  class Bad(Feed):
   def get(self,path):
    d=super().get(path);d["next"]="https://example.org/api/v1/problems/no_three_in_line/papers?view=abstracts&limit=50&cursor=x";return d
  with self.assertRaises(ValueError):catalog_items(Bad())
if __name__=="__main__":unittest.main()
