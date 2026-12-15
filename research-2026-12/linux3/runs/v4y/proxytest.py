from pathlib import Path
import hashlib,shutil
p=Path('runs/v4y')
d=p/'Z50CACHE'
d.mkdir(exist_ok=True)
src=Path("userspace/cmd/z50play4k")
s=(src/'movie.go').read_text()
t=(src/'buffer.go').read_text()
q=s[:s.index('// Split only')].replace('"sync/atomic"', '"crypto/sha256";"io"')
q+=t[t.index('func previewFile'):t.index('// A multi-session')].replace('/run/z50-log/Z50CACHE','runs/v4y/Z50CACHE')
h=hashlib.sha256((p/'source.mov').read_bytes()).hexdigest()
shutil.copyfile(p/'DSC_0001-HD.MP4',d/(h+'.mp4'))
q+='''
func main(){
 f,e:=os.Open("runs/v4y/source.mov")
 if e!=nil{panic(e)}
 defer f.Close()
 m,e:=openMovie(f)
 if e!=nil||!m.explicitFlat(){panic("source")}
 a:=previewFile(f,m)
 if a==nil{panic("no preview")}
 t,e:=openMovie(a)
 if e!=nil || len(t.frames)!=300{panic("wrong preview")}
 defer a.Close()
 fmt.Println("PROXY-PASS",m.period,len(m.frames),t.period,len(t.frames))
 m.period*=2
 if previewFile(f,m)!=nil{panic("accepted wrong duration")}
 if previewFile(a,m)!=nil{panic("accepted wrong hash")}
 fmt.Println("IDENTITY-PASS")
}
'''
(p/'proxytest.go').write_text(q)
