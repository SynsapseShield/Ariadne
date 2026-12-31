import argparse, json, os, pathlib, queue, subprocess, threading, tkinter as tk
from tkinter import ttk,messagebox,filedialog,simpledialog
from ariadne import Notebook, LocalModel, MODEL, DB, research, finite_test, validate
BG="#15121e";PANEL="#211b30";INK="#eae2f4";MUTED="#b9accc";ACCENT="#b7a0ef"
class App:
 def __init__(self,root,book,client=None):
  self.root=root;self.book=book;self.client=client or LocalModel();self.job=None;self.result=queue.Queue();self.server=None;self.selected=None
  root.title("Ariadne | The Threadwork");root.geometry("1160x770");root.minsize(850,580);root.configure(bg=BG)
  s=ttk.Style(root);s.theme_use("clam");s.configure(".",background=BG,foreground=INK,fieldbackground=PANEL,bordercolor="#413450",font=("Segoe UI",10));s.configure("TButton",background=PANEL,foreground=INK,padding=6);s.map("TButton",background=[("active","#423254"),("disabled","#1b1824")]);s.configure("Treeview",background=PANEL,fieldbackground=PANEL,foreground=INK,rowheight=27);s.map("Treeview",background=[("selected","#604a83")])
  ttk.Label(root,text="ARIADNE  /  THE THREADWORK",font=("Segoe UI",22,"bold"),foreground=ACCENT).pack(anchor="w",padx=18,pady=(15,1))
  ttk.Label(root,text="Collect  •  Connect  •  Challenge  •  Return",foreground=MUTED).pack(anchor="w",padx=20,pady=(0,10))
  bar=ttk.Frame(root);bar.pack(fill="x",padx=18,pady=5)
  self.topic=tk.StringVar();self.model=tk.StringVar(value=MODEL);self.search=tk.StringVar();self.status=tk.StringVar(value="Private notebook. Local Ollama only; no external publishing.")
  self.topics=ttk.Combobox(bar,textvariable=self.topic,state="readonly",width=26);self.topics.pack(side="left");self.topics.bind("<<ComboboxSelected>>",lambda _:self.refresh())
  ttk.Button(bar,text="New thread",command=self.new_topic).pack(side="left",padx=5)
  ttk.Label(bar,text="Model:").pack(side="left",padx=(10,4))
  self.models=ttk.Combobox(bar,textvariable=self.model,values=[MODEL],width=18,state="readonly");self.models.pack(side="left")
  ttk.Button(bar,text="Check models",command=self.check).pack(side="left",padx=5);ttk.Button(bar,text="Start Ollama",command=self.start).pack(side="left");ttk.Button(bar,text="rStation desk",command=self.open_desk).pack(side="left",padx=5)
  pan=ttk.Panedwindow(root,orient="horizontal");pan.pack(fill="both",expand=True,padx=18,pady=7)
  left=ttk.Frame(pan);right=ttk.Frame(pan);pan.add(left,weight=2);pan.add(right,weight=3)
  ttk.Label(left,text="Notebook / every scrap kept",foreground=ACCENT).pack(anchor="w")
  ttk.Entry(left,textvariable=self.search).pack(fill="x",pady=5);self.search.trace_add("write",lambda *_:self.refresh())
  self.tree=ttk.Treeview(left,columns=("kind","title"),show="headings",selectmode="browse");self.tree.heading("kind",text="Type");self.tree.heading("title",text="Entry");self.tree.column("kind",width=95,stretch=False);self.tree.column("title",width=275);self.tree.pack(fill="both",expand=True);self.tree.bind("<<TreeviewSelect>>",self.show)
  row=ttk.Frame(left);row.pack(fill="x",pady=5)
  ttk.Button(row,text="Export JSON",command=self.export).pack(side="left");ttk.Button(row,text="Backup DB",command=self.backup).pack(side="left",padx=5);ttk.Button(row,text="Run log",command=self.logs).pack(side="left")
  self.detail=tk.Text(right,wrap="word",bg=PANEL,fg=INK,font=("Segoe UI",11),relief="flat",padx=14,pady=12,height=12,state="disabled");self.detail.pack(fill="both",expand=True)
  ttk.Label(right,text="Capture / research question",foreground=ACCENT).pack(anchor="w",pady=(8,3))
  self.title=tk.StringVar();ttk.Entry(right,textvariable=self.title).pack(fill="x",pady=(0,4))
  self.body=tk.Text(right,wrap="word",height=6,bg=PANEL,fg=INK,insertbackground=INK,font=("Segoe UI",11),relief="flat",padx=10,pady=8);self.body.pack(fill="x")
  row=ttk.Frame(right);row.pack(fill="x",pady=5)
  for label,k in [("Save scrap","scrap"),("Save question","question"),("Revise selected","revision"),("Resolve","resolution")]:
   ttk.Button(row,text=label,command=lambda k=k:self.capture(k)).pack(side="left",padx=(0,4))
  row=ttk.Frame(right);row.pack(fill="x",pady=4);self.buttons=[]
  for label,mode in [("Explore","explore"),("Revisit old","revisit"),("Challenge","review")]:
   b=ttk.Button(row,text=label,command=lambda m=mode:self.run(m));b.pack(side="left",padx=(0,4));self.buttons.append(b)
  ttk.Button(row,text="Run finite test",command=self.test).pack(side="left")
  ttk.Label(root,textvariable=self.status,foreground=MUTED,wraplength=1100).pack(anchor="w",padx=18,pady=(1,10));self.reload();root.after(150,self.poll);root.protocol("WM_DELETE_WINDOW",self.close)
 def open_desk(self):
  from research_desk import open_desk
  open_desk(self)
 def tid(self):return self.ids[self.topic.get()]
 def reload(self,name=None):
  self.ids={r["name"]:r["id"] for r in self.book.topics()};self.topics["values"]=list(self.ids)
  self.topic.set(name or self.topic.get() or ("No three in a line" if "No three in a line" in self.ids else next(iter(self.ids))));self.refresh()
 def new_topic(self):
  x=simpledialog.askstring("New research thread","Name:",parent=self.root)
  if x and x.strip():self.book.topic(x);self.reload(x.strip())
 def display(self,x):
  self.detail.configure(state="normal");self.detail.delete("1.0","end");self.detail.insert("1.0",x);self.detail.configure(state="disabled")
 def refresh(self,select=None):
  for i in self.tree.get_children():self.tree.delete(i)
  self.selected=None
  for r in self.book.entries(self.tid(),self.search.get()):self.tree.insert("","end",iid=str(r["id"]),values=(r["kind"],f"#{r['id']}  {r['title']}"))
  if select and self.tree.exists(str(select)):self.tree.selection_set(str(select));self.tree.see(str(select));self.show()
  else:self.display("Select an existing entry or capture an observation below.\n\nModel proposals are unverified. Old notes remain intact; finite tests are not general proofs.")
 def show(self,event=None):
  if not self.tree.selection():return
  self.selected=int(self.tree.selection()[0]);r=self.book.entry(self.tid(),self.selected)
  self.display(f"#{r['id']}  {r['title']}\n{r['kind'].upper()} · {r['created']}\nSource: {r['source']}\nParent: {r['parent'] or '—'}  |  Links: {r['links']}  |  Revisions: {r['children']}\n\n{r['body']}")
 def input(self):return self.body.get("1.0","end-1c").strip()
 def clear(self):self.body.delete("1.0","end");self.title.set("")
 def capture(self,kind):
  try:
   body=self.input();title=self.title.get().strip() or body[:70];parent=self.selected if kind in ("revision","resolution") else None
   if kind in ("revision","resolution") and not parent:raise ValueError("Choose the original entry first.")
   eid=self.book.add(self.tid(),kind,title,body,parent=parent);self.clear();self.search.set("");self.refresh(eid);self.status.set("Saved. Earlier notes are unchanged.")
  except Exception as e:messagebox.showerror("Cannot save",str(e),parent=self.root)
 def check(self):
  try:
   models=self.client.tags()
   if not models:raise RuntimeError("No installed models.")
   self.models["values"]=models
   if self.model.get() not in models:self.model.set(models[0])
   self.status.set("Ollama available on loopback.")
  except Exception as e:self.status.set("Ollama offline. Start it here or from your existing app. "+str(e)[:120])
 def start(self):
  try:self.client.tags();self.check();return
  except Exception:pass
  if self.server and self.server.poll() is None:return
  try:
   env=os.environ.copy();env["OLLAMA_HOST"]="127.0.0.1:11434";self.server=subprocess.Popen(["ollama","serve"],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0));self.status.set("Starting local Ollama.");self.root.after(2500,self.check)
  except Exception as e:messagebox.showerror("Ollama",str(e),parent=self.root)
 def busy(self):
  if self.job and self.job.is_alive():return True
  for b in self.buttons:b.configure(state="disabled")
  return False
 def run(self,mode):
  if self.job and self.job.is_alive():return
  focus=self.input();t=self.tid();selected=self.selected
  if mode=="review" and not selected:messagebox.showinfo("Choose a claim","Select a notebook entry to challenge.");return
  if mode=="revisit" and not selected:
   old=self.book.next_revisit(t)
   if old:selected=old["id"]
  if not focus and selected:
   r=self.book.entry(t,selected);focus=f"Re-examine entry #{selected}: {r['title']} — {r['body'][:1300]}"
  if not focus:messagebox.showinfo("Research question","Type a question or select a note.");return
  if self.input():
   self.book.add(t,"question",self.title.get().strip() or focus[:70],focus,parent=selected if mode!="explore" else None);self.clear();self.refresh()
  self.busy();model=self.model.get();self.status.set(f"{mode.title()} running on {model}; one bounded local pass.")
  def work():
   try:self.result.put((t,research(self.book,self.client,t,model,focus,mode,selected),None,"Research pass saved; model proposals remain unverified."))
   except Exception as e:self.result.put((t,None,str(e),""))
  self.job=threading.Thread(target=work,daemon=True);self.job.start()
 def test(self):
  try:
   if self.job and self.job.is_alive():raise ValueError("Wait for current pass.")
   if not self.selected:raise ValueError("Select a proposed experiment first.")
   t=self.tid();eid=self.selected;spec=json.loads(self.book.entry(t,eid)["body"]);validate(spec);self.busy();self.status.set("Running bounded exact integer test.")
   def work():
    try:
     result=finite_test(spec);n=self.book.add(t,"finite test","Finite Collatz calculation",json.dumps(result,indent=2),"Deterministic Python integers",parent=eid);self.result.put((t,[n],None,"Finite evidence stored; not a general proof."))
    except Exception as e:self.result.put((t,None,str(e),""))
   self.job=threading.Thread(target=work,daemon=True);self.job.start()
  except Exception as e:messagebox.showerror("Cannot test",str(e),parent=self.root)
 def poll(self):
  try:
   t,ids,error,msg=self.result.get_nowait()
   for b in self.buttons:b.configure(state="normal")
   self.status.set("Attempt failed; see Run log. "+error[:220] if error else msg)
   if ids and t==self.tid():self.search.set("");self.refresh(ids[0])
  except queue.Empty:pass
  self.root.after(150,self.poll)
 def export(self):
  p=filedialog.asksaveasfilename(defaultextension=".json",initialfile="Ariadne-thread.json")
  if p:
   if pathlib.Path(p).resolve()==self.book.path.resolve():messagebox.showerror("Export","Choose a different path.");return
   self.book.export(self.tid(),p);self.status.set("Thread exported with original notes, links and runs.")
 def backup(self):
  p=filedialog.asksaveasfilename(defaultextension=".sqlite3",initialfile="Ariadne-backup.sqlite3")
  if p:
   if pathlib.Path(p).resolve()==self.book.path.resolve():messagebox.showerror("Backup","Choose a different path.");return
   self.book.backup(p);self.status.set("Notebook backup saved.")
 def logs(self):self.display(json.dumps(self.book.logs(self.tid()),ensure_ascii=False,indent=2))
 def close(self):
  if self.job and self.job.is_alive():messagebox.showinfo("Running","Wait for this local pass to finish before closing.");return
  if self.server and self.server.poll() is None:self.server.terminate()
  self.root.destroy()
def main():
 p=argparse.ArgumentParser();p.add_argument("--db",type=pathlib.Path,default=DB);a=p.parse_args()
 root=tk.Tk();App(root,Notebook(a.db));root.mainloop()
if __name__=="__main__":main()
