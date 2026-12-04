import pathlib,json,time,subprocess
root=pathlib.Path('/mnt/c/Users/User/Documents/Codex/2026-12-01/c')
paths=[root/'work/integrated_status.json',root/'work/adaptive_status.json']
deadline=time.monotonic()+10800
while time.monotonic()<deadline:
 states=[]
 for p in paths:
  try:states.append(json.loads(p.read_text()).get('phase'))
  except (FileNotFoundError,json.JSONDecodeError):states.append('pending')
 if any(s=='infrastructure_error' for s in states):raise RuntimeError('agent infrastructure error needs inspection')
 if all(s=='complete' for s in states):break
 time.sleep(5)
else:raise TimeoutError('agent batches did not finish within three hours')
(root/'work/workflow_status.json').write_text(json.dumps({'phase':'running'}))
r=subprocess.run(['python3',str(root/'work/sentinel_supporting_experiments.py'),'--workflow'])
(root/'work/workflow_status.json').write_text(json.dumps({'phase':'complete' if r.returncode==0 else 'error','returncode':r.returncode}))
raise SystemExit(r.returncode)
