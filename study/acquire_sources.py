"""Acquire the exact original source inputs without executing downloaded code."""
from pathlib import Path
import json,hashlib,urllib.request,tarfile,io
P=Path(__file__).resolve().parents[1];source=P/'sources';source.mkdir(exist_ok=True)
pdf=urllib.request.urlopen('https://arxiv.org/pdf/1811.04170v3').read();(source/'augmented-synthetic-control-v3.pdf').write_bytes(pdf)
blob=urllib.request.urlopen('https://api.github.com/repos/ebenmichael/augsynth/tarball/7e70072232fe75057aa8b5d7af08c7e1aef53ae8').read();archive=tarfile.open(fileobj=io.BytesIO(blob))
for member in archive.getmembers():
 name='/'.join(member.name.split('/')[1:])
 if not name or not member.isfile():continue
 assert '..' not in Path(name).parts and not Path(name).is_absolute()
 dest=P/'upstream'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archive.extractfile(member).read())
for n,digest in json.loads((P/'STUDY_FREEZE.json').read_text())['files'].items():assert hashlib.sha256((P/n).read_bytes()).hexdigest()==digest,n
print('All original frozen source inputs match. No original source code executed.')
