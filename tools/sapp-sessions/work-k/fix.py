from pathlib import Path
p=Path('k/apply.py')
t=p.read_text(encoding='utf-8')
a=t.index('    edit(tree / "arch/arm/include/asm/fixmap.h"'); b=t.index('    i = tree / "init/main.c"')
BS=chr(92)
fixed=('    edit(tree / "arch/arm/include/asm/fixmap.h", "TFIX_EARLYCON_MEM_BASE,N",\n'
       '         "TFIX_EARLYCON_MEM_BASE,N#ifdef CONFIG_Z50_STAGE_LEDNTFIX_Z50_SD,NTFIX_Z50_GATE,N#endifN")\n')
fixed=fixed.replace('T',BS+'t').replace('N',BS+'n') if False else fixed
fixed=fixed.replace('"TFIX','"'+BS+'tFIX').replace('NTFIX',BS+'n'+BS+'tFIX').replace(',N',','+BS+'n').replace('LEDN','LED'+BS+'n').replace('endifN','endif'+BS+'n')
print(fixed)
p.write_text(t[:a]+fixed+t[b:],encoding='utf-8')
