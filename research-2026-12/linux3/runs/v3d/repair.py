import lab
lab.run('repair','''for f in /dev/vda /dev/vdb; do
  e2fsck -fp "$f" || test $? = 1
  e2fsck -fn "$f"
done''',[(f,'off') for f in ('HOME95.IMG','BTSTORE.IMG')])
