from pathlib import Path
import json,hashlib,shutil
P=Path(__file__).resolve().parents[1];files=['index.html','style.css','app.js','study.json']+[f'states/{i}.json' for i in range(50)]
assert {str(f.relative_to(P/'site')) for f in (P/'site').rglob('*') if f.is_file()}==set(files)
out=P/'_site';shutil.rmtree(out,ignore_errors=True)
for name in files:
 dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(P/'site'/name,dest)
(P/'PUBLICATION_MANIFEST.json').write_text(json.dumps({'files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in files}},indent=2)+'\n');print('Built54runtimefiles')
