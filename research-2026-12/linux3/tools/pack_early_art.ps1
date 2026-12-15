# Compile the existing 0-degree reference frame into the loader's YYUV lookup table and tile indices.
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$root=Split-Path $PSScriptRoot
$ref=Join-Path $root 'runs\v4u\proof-0.png'
if ((Get-FileHash $ref).Hash -ne '579958B7414F1029E4B06A350B831B386820D0A157990DB8FC61D9FC38B50B33'){throw 'reference changed'}
$rgb=@(0x121820,0x24292e,0x393a3e,0x545356,0x777c83,0xa7b1c0,0xd8dde2,0x414831,0x72765b,0x492d26,0x775147,0xa6725c,0xe5ac8e,0x8c2823,0xb82526,0xd44645)
$lut=@($rgb | ForEach-Object {[Drawing.Color]::FromArgb($_)})
$b=[Collections.Generic.List[byte]]::new()
foreach($c in $lut){
 $y=(19595*$c.R+38470*$c.G+7471*$c.B+32768) -shr 16
 $u=(-11056*$c.R-21712*$c.G+32768*$c.B+(257 -shl 15)) -shr 16
 $v=(32768*$c.R-27440*$c.G-5328*$c.B+(257 -shl 15)) -shr 16
 $b.AddRange([byte[]]@($y,$y,$u,$v))
}
$src=[Drawing.Bitmap]::new($ref)
try {
 for($y=64;$y -lt 452;$y+=4){
  for($x=0;$x -lt 368;$x+=4){
   $r=$g=$bl=0
   for($j=0;$j -lt 4;$j++){
    for($i=0;$i -lt 4;$i++){
     $p=$src.GetPixel(($x+$i),($y+$j))
     $r+=$p.R
     $g+=$p.G
     $bl+=$p.B
    }
   }
   $min=[int]::MaxValue
   for($k=0;$k -lt 16;$k++){
    $c=$lut[$k]
    $a=$r-16*$c.R
    $d=$g-16*$c.G
    $e=$bl-16*$c.B
    $score=2*$a*$a+3*$d*$d+$e*$e
    if($score -lt $min){$min=$score;$best=$k}
   }
   if($x -band 4){$b.Add(($best -shl 4) -bor $low)}else{$low=$best}
  }
 }
}finally{$src.Dispose()}
if($b.Count -ne 4526){throw 'bad tile count'}
[IO.File]::WriteAllBytes((Join-Path $PSScriptRoot 'early_art.bin'),$b.ToArray())