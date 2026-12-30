from pathlib import Path
import sys,zipfile,tempfile,shutil,json
import sa2v_builder as game
base=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
pack=base/'SA2DBE-ModPack.zip'
try:
 if not pack.is_file():raise ValueError('Place SA2DBE-ModPack.zip next to this builder.')
 if (base/'sa2v').exists():raise ValueError('Move your existing sa2v folder elsewhere first to protect your saves.')
 steam=Path(input('Enter the Sonic Adventure 2 Steam game folder: ').strip().strip('"'))
 if not game.is_sa2(str(steam)):raise ValueError('Steam game folder not found.')
 with tempfile.TemporaryDirectory(dir=base) as tmp:
  root=Path(tmp);out=root/'sa2v';out.mkdir()
  with zipfile.ZipFile(pack) as z:
   entries=z.infolist()
   for i in entries:
    p=Path(i.filename)
    if p.is_absolute() or '..' in p.parts or '\\' in i.filename:raise ValueError('Invalid mod pack path')
   z.extract('original.zip',root)
   game.make_movies = lambda *args, **kwargs: None
   game.convert(str(steam),str(root/'original.zip'),str(out),True,no_movies=True,french=True)
   for i in entries:
    if i.filename.startswith('sa2v/'):
     rel=Path(i.filename).relative_to('sa2v');dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True)
     with z.open(i) as src,dst.open('wb') as d:shutil.copyfileobj(src,d)
  out.rename(base/'sa2v')
 print('Done. Copy sa2v to ux0:data on your Vita.')
except Exception as e:
 print('Error:',e)
 if sys.stdin.isatty():input('Press Enter to close.')
 sys.exit(1)
if sys.stdin.isatty():input('Press Enter to close.')
