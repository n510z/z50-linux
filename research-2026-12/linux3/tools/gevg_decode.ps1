# Decode GEVG command words found in a stock capture (GVP1 GV02CMD.BIN or GV01 GV00xx.BIN).
# Prints every op4/op6 register write for the registers of interest, grouped per draw (0x1a6=1).
param([string]$File, [int]$MaxDraws = 400, [switch]$All)
$b = [IO.File]::ReadAllBytes($File)
$n = [int]($b.Length / 4)
$w = New-Object 'uint32[]' $n
for ($i = 0; $i -lt $n; $i++) { $w[$i] = [BitConverter]::ToUInt32($b, $i * 4) }
$interest = @(0x03,0x05,0x06,0x40,0x41,0x5e,0x5f,0x63,0x65,0x80,0x85,0xa0,0xa6,0xc0,0xc1,0x10c,0x115,0x140,0x143,0x14d,0x152,0x153,0x155,0x156,0x158,0x15a,0x184,0x185,0x186,0x1a0,0x1a2,0x1a3,0x1a4,0x1a5,0x1a7,0x1aa,0x1b5)
$cur = [ordered]@{}; $draws = 0
$i = 0
while ($i -lt $n -and $draws -lt $MaxDraws) {
    $h = $w[$i]; $op = $h -band 7; $cnt = (($h -shr 3) -band 255) + 1; $reg = $h -shr 16; $lanes = ($h -shr 12) -band 15
    $valid = ($op -eq 4 -or $op -eq 6) -and (($h -band 0x800) -eq 0) -and $reg -lt 512 -and $lanes -ne 0 -and ($i + $cnt) -lt $n -and (($h -shr 11) -band 1) -eq 0
    if (-not $valid) { $i++; continue }
    for ($k = 0; $k -lt $cnt; $k++) {
        $r = if ($op -eq 6) { $reg + $k } else { $reg }
        $v = $w[$i + 1 + $k]
        if ($All -or $interest -contains $r) { $cur[('{0:x3}' -f $r)] = ('{0:x8}/{1:x}' -f $v, $lanes) }
        if ($r -eq 0x1a6 -and ($v -band 255) -eq 1) {
            $draws++
            "DRAW #$draws @word $i : " + (($cur.GetEnumerator() | % { "$($_.Key)=$($_.Value)" }) -join ' ')
        }
    }
    $i += 1 + $cnt
}
"draws=$draws"
