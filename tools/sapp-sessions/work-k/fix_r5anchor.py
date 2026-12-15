p = r'Z:\proshivka\линукс\kernel\apply_z50_stage_led.py'
s = open(p, encoding='utf-8').read()
bs = chr(92)
old = ('    edit(t, "static enum vdso_clock_mode vdso_default = VDSO_CLOCKMODE_NONE;' + bs + 'n#endif' + bs + 'n",\n'
       '         "static enum vdso_clock_mode vdso_default = VDSO_CLOCKMODE_NONE;' + bs + 'n#endif' + bs + 'n' + bs + 'n"\n'
       '         "static bool arch_timer_z50_cntpct __ro_after_init;' + bs + 'n")\n')
new = ('    edit(t, "static bool arch_counter_suspend_stop __ro_after_init;' + bs + 'n",\n'
       '         "static bool arch_counter_suspend_stop __ro_after_init;' + bs + 'n"\n'
       '         "static bool arch_timer_z50_cntpct __ro_after_init;' + bs + 'n")\n')
assert s.count(old) == 1
s = s.replace(old, new)
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
