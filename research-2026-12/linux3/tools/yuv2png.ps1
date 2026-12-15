# Render raw YUV buffers from the Z50 to PNG (BT.601 limited range).
# -Layout nv12 | nv16 (Y plane then interleaved UV, half/full height) | yyuv (Y0 Y1 U V per 2 px, JDSDISP LCD)
param([Parameter(Mandatory)][string]$File, [Parameter(Mandatory)][string]$Out,
      [int]$W = 720, [int]$H = 480, [string]$Layout = 'nv16', [int]$Offset = 0)
Add-Type -AssemblyName System.Drawing
if (-not ('Z50Yuv' -as [type])) {
    Add-Type -TypeDefinition @"
using System;
public static class Z50Yuv {
    static byte C(double v) { return (byte)(v < 0 ? 0 : v > 255 ? 255 : v); }
    public static byte[] ToBgr(byte[] b, int off, int w, int h, string layout, int stride) {
        var px = new byte[stride * h];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++) {
                int Y, ci;
                if (layout == "yyuv") { int q = off + y * w * 2 + (x & ~1) * 2; Y = b[q + (x & 1)]; ci = q + 2; }
                else if (layout == "nv12") { Y = b[off + y * w + x]; ci = off + w * h + (y / 2) * w + (x & ~1); }
                else { Y = b[off + y * w + x]; ci = off + w * h + y * w + (x & ~1); }
                int U = b[ci] - 128, V = b[ci + 1] - 128; double c = 1.164 * (Y - 16);
                int o = y * stride + x * 3;
                px[o + 2] = C(c + 1.596 * V); px[o + 1] = C(c - 0.392 * U - 0.813 * V); px[o] = C(c + 2.017 * U);
            }
        return px;
    }
}
"@
}
$b = [IO.File]::ReadAllBytes($File)
$bmp = New-Object System.Drawing.Bitmap($W, $H, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
$bd = $bmp.LockBits((New-Object System.Drawing.Rectangle(0, 0, $W, $H)), [System.Drawing.Imaging.ImageLockMode]::WriteOnly, $bmp.PixelFormat)
$px = [Z50Yuv]::ToBgr($b, $Offset, $W, $H, $Layout, $bd.Stride)
[Runtime.InteropServices.Marshal]::Copy($px, 0, $bd.Scan0, $px.Length)
$bmp.UnlockBits($bd)
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
"saved $Out"