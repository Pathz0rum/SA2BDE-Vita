from pathlib import Path
import sys,zipfile,tempfile,shutil,json,re
import sa2v_builder as game
from bilingual_assets import ASSETS
base=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
pack=base/'SA2DBE-ModPack.zip'

def save_language_assets(out, language, hash_index):
 for name, hashes in ASSETS.items():
  source=out/name
  if not source.is_file() or game.sha256_file(source)!=hashes[hash_index]:
   raise ValueError(f'{language.upper()} menu file did not match: {name}. Use the original SA2BDE 1.0.1 mod pack.')
  target=out/'language'/language/name
  target.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(source,target)

def migrate(source,out):
 old=Path(source)
 if not old.is_dir():raise ValueError('Previous sa2v folder not found.')
 saved=old/'save'
 if saved.is_dir():shutil.copytree(saved,out/'save',dirs_exist_ok=True)
 original=old/'options.cfg'
 if original.is_file():shutil.copy2(original,out/'options.cfg')
 def read_values(path):
  if not path.is_file():return {}
  result={}
  for line in path.read_text(encoding='utf8',errors='replace').splitlines():
   m=re.fullmatch(r'\s*([A-Za-z0-9_]+)\s*=\s*(-?\d+)\s*',line)
   if m:result[m.group(1)]=m.group(2)
  return result
 defaults=read_values(out/'opt_mod.cfg')
 compatible=set(defaults)-{'version','cfgver','mode','no_dlc'}
 for name in ('opt_mod.cfg','opt_sa2.cfg'):
  dest=out/name
  source=old/name if (old/name).is_file() else original
  values=read_values(source)
  lines=dest.read_text(encoding='utf8').splitlines();seen=set()
  for i,line in enumerate(lines):
   m=re.fullmatch(r'([A-Za-z0-9_]+)=(-?\d+)',line)
   if m:
    key=m.group(1);seen.add(key)
    if key in compatible and key in values:lines[i]=key+'='+values[key]
  for key in sorted((compatible & values.keys())-seen):lines.append(key+'='+values[key])
  dest.write_text('\n'.join(lines)+'\n',encoding='utf8')
 print('Copied saves and matching settings. Other settings use their defaults.')
try:
 if not pack.is_file():raise ValueError('Place SA2DBE-ModPack.zip next to this builder.')
 if (base/'sa2v').exists():raise ValueError('Move your existing sa2v folder elsewhere first to protect your saves.')
 source=Path(input('Enter your Steam game folder or a backup of your Vita sa2v folder: ').strip().strip('"'))
 steam=source if game.is_sa2(str(source)) else None
 vita_source=None
 if steam:
  previous=input('Previous Vita sa2v folder, or press Enter for a fresh install: ').strip().strip('"')
 elif (source/'sonic2app.exe').is_file() and (source/'game'/'resource').is_dir():
  vita_source=previous=source
 else:
  raise ValueError('Choose the Steam game folder or the Vita sa2v folder itself. Both contain sonic2app.exe.')
 with tempfile.TemporaryDirectory(dir=base) as tmp:
  root=Path(tmp);out=root/'sa2v';out.mkdir()
  with zipfile.ZipFile(pack) as z:
   entries=z.infolist()
   for i in entries:
    p=Path(i.filename)
    if p.is_absolute() or '..' in p.parts or '\\' in i.filename:raise ValueError('Invalid mod pack path')
   z.extract('original.zip',root)
   game.make_movies = lambda *args, **kwargs: None
   overlays={i.filename.removeprefix('sa2v/') for i in entries if not i.is_dir() and i.filename.startswith('sa2v/')}
   if not ASSETS.keys() <= overlays or any(p.startswith('language/') for p in overlays):
    raise ValueError('Use your existing French SA2DBE-ModPack.zip from SA2BDE 1.0.1.')
   # Keep the English originals before the French overlays replace them.
   overlays.difference_update(ASSETS)
   try:
    game.convert(steam,str(root/'original.zip'),str(out),True,no_movies=True,french=True,
                 vita_source=vita_source,overlay_paths=overlays)
   except game.Stop as error:
    if not vita_source:raise
    print('The Vita backup is missing an original file or has a different version:',error)
    steam=Path(input('Enter your Steam game folder to supply the missing files: ').strip().strip('"'))
    if not game.is_sa2(str(steam)):raise ValueError('Steam game folder not found.')
    game.convert(steam,str(root/'original.zip'),str(out),True,no_movies=True,french=True,
                 vita_source=vita_source,overlay_paths=overlays)
   save_language_assets(out,'en',0)
   for i in entries:
    if not i.is_dir() and i.filename.startswith('sa2v/'):
     rel=Path(i.filename).relative_to('sa2v');dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True)
     with z.open(i) as src,dst.open('wb') as d:shutil.copyfileobj(src,d)
  save_language_assets(out,'fr',1)
  (out/'language.active').write_bytes(b'f')
  if previous:migrate(previous,out)
  out.rename(base/'sa2v')
 print('Done. Copy sa2v to ux0:data on your Vita.')
except Exception as e:
 print('Error:',e)
 if sys.stdin.isatty():input('Press Enter to close.')
 sys.exit(1)
if sys.stdin.isatty():input('Press Enter to close.')
