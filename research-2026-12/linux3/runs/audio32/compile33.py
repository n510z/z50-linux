from pathlib import Path
import os
root=Path('linux4').resolve()
folder=Path('linux3/runs/audio32').resolve()
os.environ.update(TEMP=str(folder),TMP=str(folder))
code=(root/'tools/audio31/build.py').read_text().replace("out=root/'runs/v4z'","out=folder").replace("root/'runs/v4/cache'","folder/'cache'").split("    image=out/")[0]
for name,path in [('pcm33',root/'tools/audio31/speaker31.c'),('listen33',folder/'listen.c')]:
 exec(code.replace("root/'tools/audio31/speaker31.c'","path").replace("speaker31",name))
 overlay(root)
