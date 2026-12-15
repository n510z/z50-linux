import sys,time
t=time.monotonic()
def mark(s):print("%.2fs"%(time.monotonic()-t),s,flush=True)
sys.path.insert(0,'/opt/z50')
from browser import Browser, Gtk,GLib
mark('GTK')
b=Browser(deferred=True)
b.address.set_text("https://www.google.com/search?q=Linux")
b.navigate(b.address)
b.show_all()
b.maximize()
mark('window')
def check():
 if not b.view:return True
 if not b.view.get_uri():return True
 mark(("page",b.view.is_loading(),b.status.get_text()[:65]))
 def result(view,task,*_):
  try:mark(view.evaluate_javascript_finish(task).to_string())
  except Exception as e:mark(str(e)[:150])
 b.view.evaluate_javascript("JSON.stringify({google:location.hostname==='www.google.com',headings:document.querySelectorAll('h3').length,links:document.links.length,style:document.styleSheets.length,search:!!document.querySelector('[name=q]'),js:2+3})",-1,None,None,None,result,None)
 return time.monotonic()-t<155
GLib.timeout_add(8500,check)
Gtk.main()
