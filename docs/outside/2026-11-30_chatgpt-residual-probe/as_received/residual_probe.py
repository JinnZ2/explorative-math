# CC0; isolated stdlib fixtures. Pass path to original restart.py.
import importlib.util,sys,tempfile,pathlib,json,contextlib,io,itertools
s=importlib.util.spec_from_file_location('restart',sys.argv[1]); r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
results={}
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d); parser=r.build_parser()
 def seed(tag,extra):
  a=parser.parse_args(['seed','--native',str(p/(tag+'n')),'--specs',str(p/(tag+'s')),'--statement','test','--experiment','geometry']+extra)
  with contextlib.redirect_stdout(io.StringIO()) as b:r.cmd_seed(a)
  return json.loads(b.getvalue())
 results['R01']=[seed('a',['--fill-condition','A']),seed('a',['--fill-condition','B'])]
 results['R02']=[seed('b',['--params','{"a":1,"b":2}']),seed('b',['--params','{"b":2,"a":1}'])]
 results['R03']=[seed('c',['--params',v]) for v in ['[]','42','"x"']]
 results['R04']=seed('d',['--experiment','nonexistent'])
 original=r.append_jsonl
 def fail(path,row):
  if str(path).endswith('es'):raise OSError('injected write failure')
  original(path,row)
 r.append_jsonl=fail
 try:seed('e',[])
 except OSError:pass
 finally:r.append_jsonl=original
 results['R05']={'retry':seed('e',[]),'spec_exists':(p/'es').exists()}
 results['R06']=r.scan_register([{'id':'g','repo':'r','native_state':'unowned','fill_condition':'x','search_state':'searched','last_searched':'2026-11-30'}])
 ds=p/'dataset';ds.mkdir();
 for i,v in enumerate([True,False,None]):original(ds/'observers.jsonl',{'id':str(i),'entry_id':'x','slot':'ai_interest','value':v})
 results['R07']=r.scan_dataset(str(ds))
 original(ds/'divergence.jsonl',{'id':'event1','entry_id':'x','event':'opened'})
 a=parser.parse_args(['seed','--native',str(p/'fn'),'--specs',str(p/'fs'),'--statement','test','--parent','event1'])
 try:r.cmd_seed(a)
 except SystemExit as e:results['R08']=str(e)
 (p/'empty').touch();results['R09']=[r.load_jsonl(p/'missing'),r.load_jsonl(p/'empty')]
# finite GF(2) projection, same compressed value, different source relation
results['math']={'fibers':{str(a):[(a,b) for b in range(2)] for a in range(2)},'kernel':[(0,0),(0,1)],'derived_from_a':{'0':['a XOR 1 = 1'],'1':['a XOR 1 = 0']},'reseeds':{'zero_map_kernel_size':2,'identity_map_kernel_size':1}}
print(json.dumps(results,indent=2))
