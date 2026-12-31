"""Exact small-grid checks and bounded randomized construction, not a general proof."""
import json, math, random, time, threading, tkinter as tk
from tkinter import ttk,messagebox
def direction(a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];g=math.gcd(dx,dy)
 if not g:raise ValueError("Duplicate points")
 dx//=g;dy//=g
 if dx<0 or (dx==0 and dy<0):dx=-dx;dy=-dy
 return dx,dy
def verify_grid(n,points):
 if type(n) is not int or not 2<=n<=200:raise ValueError("Grid n must be 2–200.")
 if not isinstance(points,list) or len(points)>400:raise ValueError("Supply at most 400 integer point pairs.")
 pts=[]
 for p in points:
  if not isinstance(p,(list,tuple)) or len(p)!=2 or any(type(x) is not int or not 1<=x<=n for x in p):raise ValueError("Coordinates must be integer pairs within the grid.")
  pts.append(tuple(p))
 if len(set(pts))!=len(pts):return {"n":n,"points":points,"valid":False,"reason":"Duplicate points","count":len(pts)}
 for a in pts:
  seen={}
  for b in pts:
   if b==a:continue
   d=direction(a,b)
   if d in seen:return {"n":n,"points":points,"valid":False,"reason":"Collinear triple","triple":[list(a),list(seen[d]),list(b)],"count":len(pts)}
   seen[d]=b
 return {"n":n,"points":[list(p) for p in pts],"valid":True,"count":len(pts),"ratio":len(pts)/n,"strictly_above_1_8":5*len(pts)>9*n,"scope":"Exact finite configuration only; not an unbounded family or prize proof."}
def search_grid(n=8,attempts=250,seed=42,seconds=3):
 if type(n) is not int or not 2<=n<=20 or type(attempts) is not int or not 1<=attempts<=1000 or not 0<seconds<=10:raise ValueError("Search bounds: n 2–20, attempts 1–1000, max 10 seconds")
 rng=random.Random(seed);board=[(x,y) for x in range(1,n+1) for y in range(1,n+1)];best=[];done=0;deadline=time.monotonic()+seconds
 for _ in range(attempts):
  if time.monotonic()>deadline and done:break
  order=board[:];rng.shuffle(order);picked=[];allowed=set(board)
  for p in order:
   if p not in allowed:continue
   allowed.remove(p)
   for q in picked:
    dx,dy=direction(p,q)
    for sign in (-1,1):
     x,y=p[0]+sign*dx,p[1]+sign*dy
     while 1<=x<=n and 1<=y<=n:
      allowed.discard((x,y));x+=sign*dx;y+=sign*dy
   picked.append(p)
  done+=1
  if len(picked)>len(best):best=picked
  if len(best)==2*n:break
 result=verify_grid(n,[list(p) for p in best]);assert result["valid"]
 result.update({"attempts":done,"seed":seed,"method":"Seeded randomized greedy; finite search only"})
 return result
def open_grid(app):
 w=tk.Toplevel(app.root);w.title("Ariadne — No Three in a Line grid lab");w.geometry("640x640");w.configure(bg="#15121e")
 ttk.Label(w,text="NO THREE IN A LINE / Grid lab",font=("Segoe UI",18,"bold"),foreground="#b7a0ef").pack(anchor="w",padx=14,pady=8)
 nvar=tk.StringVar(value="8");state={"n":8,"points":set()};status=tk.StringVar()
 row=ttk.Frame(w);row.pack(fill="x",padx=14,pady=4)
 ttk.Label(row,text="Grid 2–20").pack(side="left");ttk.Spinbox(row,from_=2,to=20,width=5,textvariable=nvar).pack(side="left",padx=5)
 canvas=tk.Canvas(w,bg="#211b30",highlightthickness=0,width=500,height=440);canvas.pack(fill="both",expand=True,padx=14,pady=4)
 def layout():
  n=state["n"];sz=max(30,min(canvas.winfo_width(),canvas.winfo_height())-50);step=sz/(n-1);x0=(canvas.winfo_width()-sz)/2;y0=(canvas.winfo_height()-sz)/2
  return n,step,x0,y0
 def result():return verify_grid(state["n"],[list(p) for p in sorted(state["points"])])
 def draw(event=None):
  n,step,x0,y0=layout();canvas.delete("all");r=result();bad={tuple(p) for p in r.get("triple",[])}
  for k in range(n):
   x=x0+k*step;y=y0+k*step;canvas.create_line(x,y0,x,y0+(n-1)*step,fill="#443552");canvas.create_line(x0,y,x0+(n-1)*step,y,fill="#443552")
  for p in state["points"]:
   x=x0+(p[0]-1)*step;y=y0+(p[1]-1)*step;rad=min(8,step/3);canvas.create_oval(x-rad,y-rad,x+rad,y+rad,fill="#ed7389" if p in bad else "#b7a0ef",outline="")
  if bad:
   b=list(bad);canvas.create_line(*[z for p in b for z in (x0+(p[0]-1)*step,y0+(p[1]-1)*step)],fill="#ed7389",width=3)
  status.set(f"{r['count']} / {2*n} upper bound | ratio {r['count']/n:.3f} | "+("valid finite configuration" if r["valid"] else "invalid: "+r["reason"]))
 def click(e):
  n,s,x0,y0=layout()
  p=(round((e.x-x0)/s)+1,round((e.y-y0)/s)+1)
  if all(1<=x<=n for x in p):
   if p in state["points"]:state["points"].remove(p)
   else:state["points"].add(p)
   draw()
 def reset():
  try:n=int(nvar.get());assert 2<=n<=20
  except Exception:messagebox.showerror("Grid","Choose n from 2 to 20",parent=w);return
  state.update(n=n,points=set());draw()
 def save():
  r=result();t=app.book.topic("No three in a line");app.book.add(t,"finite test" if r["valid"] else "scrap",f"Grid lab n={r['n']}: {r['count']} points",json.dumps(r,indent=2),"Human grid lab; exact integer slope verifier");app.reload("No three in a line");status.set("Saved exact point set. Earlier configurations unchanged.")
 def trysearch():
  n=state["n"];r=search_grid(n,attempts=200,seed=int(time.time())%100000,seconds=1.2);state["points"]={tuple(p) for p in r["points"]};draw()
 ttk.Button(row,text="Reset grid",command=reset).pack(side="left");ttk.Button(row,text="Try bounded search",command=trysearch).pack(side="left",padx=5);ttk.Button(row,text="Save configuration",command=save).pack(side="left")
 def load_latest():
  t=app.book.topic("No three in a line")
  for note in app.book.entries(t):
   if note["kind"]!="finite test":continue
   try:
    r=json.loads(note["body"]);r=r.get("final",r)
    if r.get("valid") and 2<=r["n"]<=20 and verify_grid(r["n"],r["points"])["valid"]:
     nvar.set(str(r["n"]));state.update(n=r["n"],points={tuple(p) for p in r["points"]});draw();return
   except (ValueError,KeyError,TypeError,AttributeError):pass
  messagebox.showinfo("No result","No verified configuration available.")
 ttk.Button(row,text="Load latest result",command=load_latest).pack(side="left",padx=4)
 ttk.Label(w,textvariable=status,foreground="#b9accc").pack(pady=6);ttk.Label(w,text="Click intersections to toggle points. Red indicates a collinear triple.",foreground="#b9accc").pack(pady=(0,8))
 canvas.bind("<Button-1>",click);canvas.bind("<Configure>",draw);draw()
