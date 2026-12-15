# Decode GVR2 captures from nka/z50_gevg_trace.c (passive stock GEVG queue observer).
# Usage: gvr_decode.ps1 -File runs\gevg-stock\GVR00.BIN [-Match '1a2/f=00000105'] [-Summary]
param([Parameter(Mandatory)][string]$File, [string]$Match = '', [switch]$Summary)

$b = [IO.File]::ReadAllBytes($File)
function U([int]$o) { [BitConverter]::ToUInt32($b, $o) }

function Get-Ch([int]$s, [int]$n) {
    $k = 0
    $out = New-Object System.Collections.Generic.List[string]
    while ($k -lt $n) {
        $hh = U ($s + 4 * $k); $k++
        if ($hh -eq 0) { continue }
        $op = $hh -band 7
        $cnt = (($hh -shr 3) -band 255) + 1
        $reg = $hh -shr 16
        $ln = ($hh -shr 12) -band 15
        if ($op -eq 2) {
            $vals = @()
            for ($j = 0; $j -lt $cnt -and $k + $j -lt $n; $j++) { $vals += ('{0:x}' -f (U ($s + 4 * ($k + $j)))) }
            $out.Add(('DATA[{0}]' -f ($vals -join ',')))
            $k += $cnt
            continue
        }
        if ($op -ne 4 -and $op -ne 6) { $out.Add(('?{0:x8}' -f $hh)); continue }
        $v = @()
        for ($j = 0; $j -lt $cnt -and $k -lt $n; $j++) { $v += ('{0:x8}' -f (U ($s + 4 * $k))); $k++ }
        $out.Add(('{0:x3}/{1:x}={2}' -f $reg, $ln, ($v -join ',')))
    }
    return ($out -join ' ')
}

$used = U 8
'magic={0:x8} records={1} lists={2} dup={3} rejected={4} video={5} status={6} dur={7}ms' -f (U 0), (U 12), (U 16), (U 32), (U 36), (U 40), (U 52), ((U 48) - (U 44))
$o = 64; $idx = 0
while ($o + 12 -le $used) {
    $ty = U $o; $ms = U ($o + 4); $len = U ($o + 8); $p = $o + 12
    if ($ty -eq 1) {
        $w0 = U ($p + 8); $w1 = U ($p + 20 - 4)
        $c0 = Get-Ch ($p + 20) $w0
        $c1 = Get-Ch ($p + 20 + 4 * $w0) $w1
        if (-not $Match -or $c1 -match $Match -or $c0 -match $Match) {
            if ($Summary) {
                $tex = if ($c1 -match '152/f=(\w+)') { $Matches[1] } else { '-' }
                $fmt = if ($c1 -match '156/\w=(\w+)') { $Matches[1] } else { '-' }
                $tgt = if ($c1 -match '1a4/f=(\w+)') { $Matches[1] } else { '-' }
                $tf = if ($c1 -match '1a2/\w=(\w+)') { $Matches[1] } else { '-' }
                '{0,4} {1,6}ms job={2:x8} w0={3} w1={4} tex={5} fmt={6} tgtfmt={7} tgt={8}' -f $idx, $ms, (U $p), $w0, $w1, $tex, $fmt, $tf, $tgt
            } else {
                '=== rec {0} ms={1} job={2:x8} a0={3:x8} w0={4} a1={5:x8} w1={6}' -f $idx, $ms, (U $p), (U ($p + 4)), $w0, (U ($p + 12)), $w1
                'CH0: ' + $c0
                'CH1: ' + $c1
            }
        }
    } else {
        '{0,4} {1,6}ms type={2} len={3}' -f $idx, $ms, $ty, $len
    }
    $o = $p + $len; $idx++
}
