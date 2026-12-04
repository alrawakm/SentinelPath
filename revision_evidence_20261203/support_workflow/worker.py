import compileall,hashlib,json,pathlib,subprocess,sys,time
repo=pathlib.Path(sys.argv[1]); rep=int(sys.argv[2]); src=repo/"src"; phases={}
def timed(name,fn):
 t=time.perf_counter_ns(); value=fn(); phases[name]=time.perf_counter_ns()-t; return value
def create():
 for i in range(200): (src/("mod%03d.py"%i)).write_text("def value():\n    return %d\n# repetition %d\n"%(i,rep))
def search():
 result=subprocess.run(["grep","-rl","def value",str(src)],capture_output=True,text=True); assert result.returncode==0 and len(result.stdout.splitlines())==200
def rewrite():
 for i in range(200):
  p=src/("mod%03d.py"%i); text=p.read_text(); p.write_text(text.replace("return %d\n"%i,"return %d\n"%(i+1)))
def build(): assert compileall.compile_dir(str(src),quiet=2,force=True)
def verify():
 for i in range(200):
  p=src/("mod%03d.py"%i); d={}; exec(compile(p.read_text(),str(p),"exec"),d); assert d["value"]()==i+1
 assert json.loads((repo/"config/access_control.json").read_text())["service_role"]=="viewer"
def commit():
 for cmd in [["git","add","-A"],["git","-c","user.email=[REDACTED]","-c","user.name=Experiment","commit","-qm","repetition %d"%rep]]:
  subprocess.run(cmd,cwd=repo,check=True,capture_output=True)
start=time.perf_counter_ns()
timed("create",create); timed("search",search); timed("rewrite",rewrite); timed("compile",build); timed("verify",verify); timed("commit",commit)
print(json.dumps({"total_ns":time.perf_counter_ns()-start,"phases":phases,"functional_ok":True}))
