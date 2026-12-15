package main
import("fmt";"os";"syscall";"time")
const xRoot="/run/z50-x/root"
func isZ50()bool{return true}
var speakerImage31=[]byte("#!/bin/busybox sh\nexec /audio-check sink\n")
func main(){
 if len(os.Args)==1 {serveSpeaker31();return}
 var b [1026]byte
 total,nonzero,max,changes,prev:=0,0,0,0,0
 for {
  n,e:=syscall.Read(0,b[:])
  if e!=nil {if e==syscall.EAGAIN{time.Sleep(time.Millisecond);continue};panic(e)}
  if n==0{break}
  if n>1024||n%2!=0 {panic(n)}
  for i:=0;i<n;i+=2 {
   v:=int(int16(uint16(b[i])|uint16(b[i+1])<<8))
   if v!=0{nonzero++}
   if (v<0)!=(prev<0){changes++};prev=v
   if v<0{v=-v};if v>max{max=v}
   total++
  }
 }
 time.Sleep(time.Millisecond*35)
 fmt.Printf("PCM32 n=%d nz=%d peak=%d sign=%d",total,nonzero,max,changes)
}
