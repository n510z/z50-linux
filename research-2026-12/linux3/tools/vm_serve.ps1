param(
    [string]$Root = 'C:\Users\user\.gemini\antigravity\scratch\z50-vm\share',
    [int]$Port = 8088
)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path (Join-Path $Root 'up') | Out-Null

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://127.0.0.1:$Port/")
$listener.Start()
Write-Host "Serving $Root on http://127.0.0.1:$Port/"

try {
    while ($listener.IsListening) {
        $ctx = $listener.GetContext()
        $req = $ctx.Request
        $resp = $ctx.Response
        try {
            $rel = $req.Url.AbsolutePath.TrimStart('/').Replace('/', '\')
            if ([string]::IsNullOrEmpty($rel) -or $rel.Contains('..')) {
                $resp.StatusCode = 400
                $resp.Close()
                continue
            }
            if ($req.HttpMethod -eq 'PUT') {
                $name = [System.IO.Path]::GetFileName($rel)
                $dest = Join-Path (Join-Path $Root 'up') $name
                $fs = [System.IO.File]::Create($dest)
                try {
                    $req.InputStream.CopyTo($fs)
                } finally {
                    $fs.Close()
                }
                $resp.StatusCode = 201
                $resp.Close()
                Write-Host "PUT $name ($((Get-Item $dest).Length) bytes)"
            } elseif ($req.HttpMethod -eq 'GET') {
                $path = Join-Path $Root $rel
                if (Test-Path -LiteralPath $path -PathType Leaf) {
                    $bytes = [System.IO.File]::ReadAllBytes($path)
                    $resp.ContentLength64 = $bytes.Length
                    $resp.StatusCode = 200
                    $resp.OutputStream.Write($bytes, 0, $bytes.Length)
                    $resp.Close()
                } else {
                    $resp.StatusCode = 404
                    $resp.Close()
                }
            } else {
                $resp.StatusCode = 405
                $resp.Close()
            }
        } catch {
            try { $resp.StatusCode = 500; $resp.Close() } catch {}
        }
    }
} finally {
    $listener.Stop()
}
