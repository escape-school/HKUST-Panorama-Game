import os,subprocess,struct
from PIL import Image
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
p=Path('check/native');p.mkdir(exist_ok=True)
subprocess.run(['node','scripts/native.cjs'],check=True)
for f in p.glob('*.rgba'):
 d=f.read_bytes();w,h=struct.unpack_from('<2I',d)
 im=Image.frombytes('RGBA',(w,h),d[8:])
 if im.getextrema()[-1][0]<128:im.save(f.with_suffix('.png'),compress_level=1)
 else:im.convert('RGB').save(f.with_suffix('.jpg'),quality=98,subsampling=0)
 f.unlink()
print('native done',len(list(p.iterdir())))
