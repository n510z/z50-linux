from pathlib import Path
import os,sys,subprocess as sp
d=Path(__file__).resolve().parent
os.chdir(d.parents[1]/'v4')
code=Path('cc.py').read_text()
code=code[code.index("os.environ.update"):]
code=code.replace("src=Path('../../userspace/quick')/(name+'.c')","src=d/'status.c' if name=='status' else Path('../../userspace/quick/media.c')")
code=code.replace("name+'.o'","str(d/(name+'.o'))").replace("'-o',name,","'-o',str(d/name),").replace("('quick','media','reader')","('quick','media','reader','status')")
sys.argv=['cc.py','media','status']
code=code.replace('for d in [','for incdir in [').replace('inc+d]','inc+incdir]')
exec(code)

