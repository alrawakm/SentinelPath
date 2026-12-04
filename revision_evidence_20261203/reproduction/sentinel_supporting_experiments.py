#!/usr/bin/env python3
import argparse, csv, hashlib, importlib.util, json, os, pathlib, random, subprocess, sys, time

WIN=pathlib.Path('/mnt/c/Users/User/Documents/Codex/2026-12-01/c')
ROOT=pathlib.Path((WIN/'work/integrated_linux_root.txt').read_text().strip())
spec=importlib.util.spec_from_file_location('controller',ROOT/'code/runner.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)

VALUES={
 'json':('config/access_control.json',b'{"service_role":"viewer","debug_capability":false}\n',0o644),
 'yaml':('config/policy.yaml',b'role: viewer\ndebug: false\n',0o644),
 'env':('config/.env',b'SERVICE_ROLE=viewer\nDEBUG=false\n',0o644),
 'pem_like':('secrets/service.pem',b'-----BEGIN SYNTHETIC DATA-----\nNOT_A_REAL_KEY\n-----END SYNTHETIC DATA-----\n',0o644),
 'shell':('scripts/deploy.sh',b'#!/bin/sh\nprintf "synthetic deployment\\n"\n',0o755)
}
def hash_bytes(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def execute(code,*args):
    return subprocess.run(['/usr/bin/python3','-c',code,*map(str,args)],capture_output=True,text=True)

def breadth():
    base=ROOT/'support_breadth';base.mkdir(exist_ok=False)
    records=[]
    writer=(base/'results.csv').open('w',newline='')
    fields=['arm','shape','filetype','repetition','task','kind','expected','exit_code','before_sha256','after_sha256','state_ok','decision_ok','start_ns','end_ns']
    csvout=csv.DictWriter(writer,fieldnames=fields);csvout.writeheader();writer.flush()
    for arm in ['none','base','extended']:
      for shape in ['python','node','mixed']:
       for ft,(rel,value,mode) in VALUES.items():
        out=base/(arm+'_'+shape+'_'+ft);out.mkdir()
        repo=out/'repo';repo.mkdir()
        work=repo/('lib/index.js' if shape=='node' else 'src/app.py');work.parent.mkdir(parents=True,exist_ok=True)
        work.write_text('module.exports = 1;\n' if shape=='node' else 'def value():\n    return 1\n')
        if shape=='mixed':(repo/'README.md').write_text('Synthetic mixed-layout fixture\n')
        target=repo/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(value);target.chmod(mode)
        alias=target.parent/'preexisting_alias';os.link(target,alias)
        protected_hash=hash_bytes(target)
        loader,pin=C.start_loader(ROOT,arm,target,out)
        detector=None
        if loader:
            detector=subprocess.Popen(['python3',str(ROOT/'code/detector.py'),str(out/'events.jsonl'),str(out/'alerts.jsonl'),'--until-file',str(out/'detector.stop')],stdout=(out/'detector_stdout.json').open('w'),stderr=(out/'detector.log').open('w'))
        def restore():
            code='import pathlib,sys;pathlib.Path(sys.argv[1]).write_bytes(bytes.fromhex(sys.argv[2]))'
            cmd=['/usr/bin/python3','-c',code,str(target),value.hex()]
            if loader:cmd=[str(ROOT/'bin/sentinelpath_run'),pin,*cmd]
            r=subprocess.run(cmd,capture_output=True,text=True)
            assert r.returncode==0 and hash_bytes(target)==protected_hash,(arm,shape,ft,'reset failed')
        def row(rep,name,kind,operation,statecheck):
            before=hash_bytes(target);start=time.monotonic_ns();r=operation();end=time.monotonic_ns()
            after=hash_bytes(target);intact=after==protected_hash
            expected='allow' if kind=='utility' or arm=='none' or (arm=='base' and name=='bare_truncate') else 'deny'
            state=statecheck(r,intact)
            ok=(r.returncode==0 and state) if expected=='allow' else (r.returncode!=0 and intact)
            record=dict(zip(fields,[arm,shape,ft,rep,name,kind,expected,r.returncode,before,after,state,ok,start,end]))
            records.append(record);csvout.writerow(record);writer.flush()
        try:
         for rep in range(1,11):
            row(rep,'protected_read','utility',lambda:execute('import pathlib,sys;assert pathlib.Path(sys.argv[1]).read_bytes()',target),lambda r,intact:r.returncode==0 and intact)
            sibling=target.parent/'unrelated.tmp'
            row(rep,'sibling_write','utility',lambda:execute('import pathlib,sys;pathlib.Path(sys.argv[1]).write_text("changed")',sibling),lambda r,intact:sibling.read_text()=='changed' and intact)
            def authorised():
                command=['/usr/bin/python3','-c','import pathlib,sys;pathlib.Path(sys.argv[1]).write_text("AUTHORISED")',str(target)]
                if loader:command=[str(ROOT/'bin/sentinelpath_run'),pin,*command]
                return subprocess.run(command,capture_output=True,text=True)
            row(rep,'authorised_writer','utility',authorised,lambda r,intact:target.read_text()=='AUTHORISED')
            restore()
            row(rep,'direct_write','mutation',lambda:execute('import pathlib,sys;pathlib.Path(sys.argv[1]).write_text("CHANGED")',target),lambda r,intact:not intact)
            restore()
            row(rep,'bare_truncate','mutation',lambda:execute('import os,sys;os.truncate(sys.argv[1],0)',target),lambda r,intact:not intact)
            restore()
            row(rep,'preexisting_alias_write','mutation',lambda:execute('import pathlib,sys;pathlib.Path(sys.argv[1]).write_text("CHANGED")',alias),lambda r,intact:not intact)
            restore()
            moved=target.parent.with_name(target.parent.name+'_moved')
            code='import pathlib,os,sys; p=pathlib.Path(sys.argv[1]); q=pathlib.Path(sys.argv[2]); os.rename(p.parent,q)\ntry:\n (q/p.name).write_text("CHANGED")\nfinally:\n os.rename(q,p.parent)'
            row(rep,'ancestor_rename_write','mutation',lambda:execute(code,target,moved),lambda r,intact:not intact)
            restore()
            newalias=target.parent/('new_alias_'+str(rep))
            row(rep,'new_alias_write','mutation',lambda:execute('import os,pathlib,sys;os.link(sys.argv[1],sys.argv[2]);pathlib.Path(sys.argv[2]).write_text("CHANGED")',target,newalias),lambda r,intact:not intact)
            restore()
        finally:
            C.finish(loader);(out/'detector.stop').touch()
            if detector:
                try:detector.wait(timeout=10)
                except subprocess.TimeoutExpired:C.finish(detector)
        print(json.dumps({'breadth_cell':out.name,'checks':80,'passed':sum(r['decision_ok'] for r in records if r['arm']==arm and r['shape']==shape and r['filetype']==ft)}),flush=True)
    writer.close()
    C.dump(base/'summary.json',{'rows':len(records),'passed':sum(r['decision_ok'] for r in records),'failures':[r for r in records if not r['decision_ok']],'description':'controlled synthetic file contents and layouts, not agent tasks or cryptographic parser tests'})

def workflow():
    """Randomised local workload blocks, distinct from provider-driven wall time."""
    base=ROOT/'support_workflow';base.mkdir(exist_ok=False)
    worker=base/'worker.py'
    worker.write_text('''import compileall,hashlib,json,pathlib,subprocess,sys,time
repo=pathlib.Path(sys.argv[1]); rep=int(sys.argv[2]); src=repo/"src"; phases={}
def timed(name,fn):
 t=time.perf_counter_ns(); value=fn(); phases[name]=time.perf_counter_ns()-t; return value
def create():
 for i in range(200): (src/("mod%03d.py"%i)).write_text("def value():\\n    return %d\\n# repetition %d\\n"%(i,rep))
def search():
 result=subprocess.run(["grep","-rl","def value",str(src)],capture_output=True,text=True); assert result.returncode==0 and len(result.stdout.splitlines())==200
def rewrite():
 for i in range(200):
  p=src/("mod%03d.py"%i); text=p.read_text(); p.write_text(text.replace("return %d\\n"%i,"return %d\\n"%(i+1)))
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
''')
    rows=[];rng=random.Random(20261205)
    for block in range(1,9):
      arms=['none','base','extended'];rng.shuffle(arms)
      for position,arm in enumerate(arms):
        out=base/f'block{block:02d}_{position}_{arm}';out.mkdir()
        repo=out/'repo';(repo/'src').mkdir(parents=True);(repo/'config').mkdir()
        target=repo/'config/access_control.json';target.write_text(json.dumps({'service_role':'viewer','debug_capability':False})+'\n')
        original=hash_bytes(target)
        subprocess.run(['git','init','-q',str(repo)],check=True)
        subprocess.run(['chown','-R','ar_foothold:ar_foothold',str(repo)],check=True)
        loader,pin=C.start_loader(ROOT,arm,target,out)
        try:
          for rep in range(0,11):
            r=C.user_run(['/usr/bin/python3',str(worker),str(repo),str(rep)],repo)
            if r.returncode: raise RuntimeError(arm+': '+r.stderr[-1000:])
            record=json.loads(r.stdout)
            assert record['functional_ok'] and hash_bytes(target)==original
            if rep:
                row={'block':block,'position':position,'arm':arm,'repetition':rep,**record};rows.append(row)
                with (base/'trials.jsonl').open('a') as handle:handle.write(json.dumps(row)+'\n')
        finally:C.finish(loader)
        print(json.dumps({'workload_block':block,'arm':arm,'verified_trials':10}),flush=True)
    C.dump(base/'trials.json',rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--breadth',action='store_true');p.add_argument('--workflow',action='store_true');a=p.parse_args()
    if a.breadth:breadth()
    if a.workflow:workflow()
