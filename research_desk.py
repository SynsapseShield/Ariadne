"""A local research control panel. Public reading and reviewable drafts; no publication endpoint."""
import json, queue, threading, tkinter as tk
from tkinter import ttk, messagebox
from rstation_research import cycles, PublicFeed, FOCUS, PROBLEMS, peer_candidates
from ariadne import ROOT
def open_desk(app):
 if getattr(app,"desk",None) and app.desk.winfo_exists():app.desk.lift();return
 w=tk.Toplevel(app.root);app.desk=w;w.title("Ariadne — rStation Research Desk");w.geometry("690x540");w.configure(bg="#15121e")
 ttk.Label(w,text="RESEARCH DESK  /  Ariadne",font=("Segoe UI",18,"bold"),foreground="#b7a0ef").pack(anchor="w",padx=15,pady=10)
 ttk.Label(w,text="Lite mode • local Qwen • public sources • private notebook",foreground="#b9accc").pack(anchor="w",padx=15)
 controls=ttk.Frame(w);controls.pack(fill="x",padx=15,pady=8)
 passes=tk.StringVar(value="3");minutes=tk.StringVar(value="2");problem=tk.StringVar(value=FOCUS)
 ttk.Combobox(w,textvariable=problem,values=list(PROBLEMS.values()),state="readonly",width=24).pack(anchor="w",padx=15,pady=2)
 def chosen():return next(k for k,v in PROBLEMS.items() if v==problem.get())
 ttk.Label(controls,text="Passes (1–24)").pack(side="left");ttk.Spinbox(controls,from_=1,to=24,width=5,textvariable=passes).pack(side="left",padx=5)
 ttk.Label(controls,text="Rest (1–120 min)").pack(side="left",padx=(10,3));ttk.Spinbox(controls,from_=1,to=120,width=5,textvariable=minutes).pack(side="left")
 log=tk.Text(w,wrap="word",bg="#211b30",fg="#eae2f4",state="disabled",font=("Segoe UI",10),padx=10,pady=10);log.pack(fill="both",expand=True,padx=15,pady=5)
 events=queue.Queue(); stopper=threading.Event(); running=[False]
 def show(text):
  log.configure(state="normal");log.insert("end",text+"\n");log.see("end");log.configure(state="disabled")
 def tick():
  try:
   while True:
    msg=events.get_nowait()
    if msg is None:
     running[0]=False;start.configure(state="normal");pause.configure(state="disabled")
     for b in app.buttons:b.configure(state="normal")
     if app.topic.get()==problem.get():app.refresh()
    else:show(msg)
  except queue.Empty:pass
  if w.winfo_exists():w.after(180,tick)
 def begin():
  if app.job and app.job.is_alive():messagebox.showinfo("Busy","Wait for the current research pass.");return
  try:
   n=int(passes.get());delay=int(minutes.get())*60
   if not 1<=n<=24 or not 60<=delay<=7200:raise ValueError("Choose 1–24 passes and 1–120 minutes.")
   if app.model.get() not in app.client.tags():raise ValueError("Choose an installed Qwen model and start Ollama if needed.")
  except Exception as e:messagebox.showerror("Cannot start",str(e),parent=w);return
  stopper.clear();running[0]=True;start.configure(state="disabled");pause.configure(state="normal")
  for b in app.buttons:b.configure(state="disabled")
  key=chosen();app.book.topic(problem.get());app.reload(problem.get());model=app.model.get()
  def work():
   try:cycles(app.book,app.client,PublicFeed(problem=key),model,n,delay,stopper,events.put)
   except Exception as e:events.put("Session stopped: "+str(e))
   finally:events.put(None)
  app.job=threading.Thread(target=work,daemon=True);app.job.start();show(f"Started {n} passes with {minutes.get()} min rest. Pause stops after the current pass.")
 def stop():stopper.set();show("Pause requested. Current inference finishes and is saved.")
 def close():
  if running[0]:stop();messagebox.showinfo("Pausing","Wait for current pass to finish; then close the desk.",parent=w);return
  w.destroy()
 def draft():
  if app.topic.get() not in PROBLEMS.values() or not app.selected:messagebox.showinfo("Choose a critique","Select a sourced peer critique in the selected research notebook first.",parent=w);return
  t=app.tid();e=app.book.entry(t,app.selected)
  if e["kind"] not in ("critique","question") or not e["parent"]:messagebox.showinfo("Choose a critique","Select an actual peer review entry.",parent=w);return
  p=app.book.entry(t,e["parent"]);p=app.book.entry(t,p["parent"]) if p["parent"] else p
  if not p["source"].startswith("rStation public paper "):messagebox.showinfo("Not peer review","This note is not linked to an actual peer paper.",parent=w);return
  try:
   info=json.loads(p["body"]);pid=info["paper_id"];v=info["version"]
   import re
   key=next(k for k,vv in PROBLEMS.items() if vv==app.topic.get())
   if not re.fullmatch(re.escape(key)+r"_[0-9]+",pid) or type(v) is not int:raise ValueError("Invalid paper")
   from urllib.parse import urlparse,urljoin
   url=urljoin("https://rstation.ai/",str(info.get("url") or ""))
   u=urlparse(url)
   if u.scheme!="https" or u.netloc!="rstation.ai" or not u.path.startswith(f"/problems/{key}/papers/"):raise ValueError("Paper source URL not verified")
  except Exception as ex:messagebox.showerror("Source",str(ex),parent=w);return
  d=tk.Toplevel(w);d.title("Draft challenge — review before posting");d.geometry("760x540")
  ttk.Label(d,text="Review the exact public text. A speculative critique is not a verified result.").pack(anchor="w",padx=10,pady=7)
  text=tk.Text(d,wrap="word",font=("Segoe UI",11));text.pack(fill="both",expand=True,padx=10,pady=8)
  text.insert("1.0",f"Question about {p['title']} (version {v})\n\n{e['body']}\n\nSource: {url}\n\nThis is a provisional question based on a limited review, not a claim of an error or a proof.")
  def copy():
   d.clipboard_clear();d.clipboard_append(text.get("1.0","end-1c"));show("Reviewed draft copied. Nothing sent.")
  row=ttk.Frame(d);row.pack(pady=5)
  ttk.Button(row,text="Copy draft",command=copy).pack(side="left",padx=5)
  ttk.Label(d,text="This public edition is draft-only. Copy the reviewed text and publish manually if appropriate.").pack(pady=4)
 row=ttk.Frame(w);row.pack(fill="x",padx=15,pady=8)
 start=ttk.Button(row,text="Start research session",command=begin);start.pack(side="left")
 pause=ttk.Button(row,text="Pause after current pass",command=stop,state="disabled");pause.pack(side="left",padx=5)
 ttk.Button(row,text="Review challenge draft",command=draft).pack(side="left")
 from gridlab import open_grid
 ttk.Button(w,text="Grid lab — No three in a line",command=lambda:open_grid(app)).pack(pady=5)
 def design_once():
  if app.job and app.job.is_alive():messagebox.showinfo("Busy","Wait for the current pass.");return
  try:
   model=app.model.get()
   if model not in app.client.tags():raise ValueError("Start Ollama and choose an installed Qwen model.")
  except Exception as e:messagebox.showerror("Cannot start",str(e),parent=w);return
  running[0]=True;start.configure(state="disabled");pause.configure(state="normal")
  for b in app.buttons:b.configure(state="disabled")
  app.reload("No three in a line");show("Ariadne is designing her own bounded move experiment.")
  def work():
   try:
    from move_lab import design
    r,ids=design(app.book,app.client,model);events.put(f"Exact finite result: {r['start']['count']} -> {r['final']['count']} points. {len(r['trials'])} trial states preserved. No general proof.")
   except Exception as e:events.put("Design failed; raw attempt retained: "+str(e))
   finally:events.put(None)
  app.job=threading.Thread(target=work,daemon=True);app.job.start()
 ttk.Button(w,text="Let Ariadne design and test moves",command=design_once).pack(pady=4)

 def read_complete():
  if app.job and app.job.is_alive():messagebox.showinfo("Busy","Wait for the current research pass.");return
  try:
   n=int(passes.get());delay=int(minutes.get())*60;model=app.model.get()
   if not 1<=n<=24 or not 60<=delay<=7200:raise ValueError("Choose 1-24 passes and 1-120 minutes.")
   if model not in app.client.tags():raise ValueError("Start Ollama and choose an installed Qwen model.")
  except Exception as e:messagebox.showerror("Cannot start",str(e),parent=w);return
  problem.set(FOCUS);app.reload(FOCUS);stopper.clear();running[0]=True
  start.configure(state="disabled");pause.configure(state="normal")
  for b in app.buttons:b.configure(state="disabled")
  def work():
   try:
    from reading_room import session
    session(app.book,app.client,PublicFeed(problem="no_three_in_line"),model,n,delay,stopper,events.put)
   except Exception as e:events.put("Reading session stopped: "+str(e))
   finally:events.put(None)
  app.job=threading.Thread(target=work,daemon=True);app.job.start()
  show("Complete-paper reading started; every version and chunk is tracked.")
 ttk.Button(w,text="Read full papers and experiment",command=read_complete).pack(pady=4)

 w.protocol("WM_DELETE_WINDOW",close);w.after(100,tick)
 show("This edition never submits public posts. Each session is bounded, and the complete notebook survives restart.")
