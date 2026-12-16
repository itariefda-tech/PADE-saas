param(
    [switch]$Rebuild
)

$ErrorActionPreference = 'Stop'

$scriptsRoot = Split-Path -Parent $PSCommandPath
$processRoot = Split-Path -Parent $scriptsRoot
$projectRoot = Split-Path -Parent $processRoot
$assetRoot = Join-Path $projectRoot '02_assets\photos'
$renderRoot = Join-Path $projectRoot '04_output\01_for_review\carousels\carousel_health_it'
$fontRegular = 'C\:/Windows/Fonts/arial.ttf'
$fontBold = 'C\:/Windows/Fonts/arialbd.ttf'

New-Item -ItemType Directory -Force -Path $renderRoot | Out-Null

function Escape-FfText {
    param([string]$Text)

    return $Text.Replace('\', '\\').Replace("'", "\'").Replace(':', '\:').Replace(',', '\,').Replace('%', '\%')
}

function Add-Text {
    param(
        [string]$Text,
        [int]$X,
        [int]$Y,
        [int]$Size = 30,
        [string]$Color = '0x0C1636',
        [switch]$Bold,
        [int]$LineSpacing = 4
    )

    $font = if ($Bold) { $fontBold } else { $fontRegular }
    $safeText = Escape-FfText $Text
    return "drawtext=fontfile='${font}':text='${safeText}':x=${X}:y=${Y}:fontsize=${Size}:fontcolor=${Color}:line_spacing=${LineSpacing}:shadowcolor=0x0C1636@0.12:shadowx=1:shadowy=2"
}

function Add-Box {
    param(
        [int]$X,
        [int]$Y,
        [int]$W,
        [int]$H,
        [string]$Color,
        [string]$Thickness = 'fill'
    )

    return "drawbox=x=${X}:y=${Y}:w=${W}:h=${H}:color=${Color}:t=${Thickness}"
}

function Invoke-Render {
    param(
        [int]$Index,
        [string]$ImageName,
        [string[]]$Filters,
        [switch]$Cover
    )

    $imagePath = Join-Path $assetRoot $ImageName
    if (-not (Test-Path -LiteralPath $imagePath)) {
        throw "Asset tidak ditemukan: $imagePath"
    }

    $outputPath = Join-Path $renderRoot ('slide-{0:00}.png' -f $Index)
    if ((-not $Rebuild) -and (Test-Path -LiteralPath $outputPath)) {
        return
    }

    if ($Cover) {
        $base = "[0:v]scale=1080:1350:force_original_aspect_ratio=increase,crop=1080:1350,eq=contrast=1.08:saturation=1.12,format=rgba[photo];[photo]drawbox=x=0:y=0:w=1080:h=1350:color=0x0C1636@0.72:t=fill[base]"
    } else {
        $base = "[0:v]scale=972:500:force_original_aspect_ratio=increase,crop=972:500,eq=contrast=1.07:saturation=1.12,format=rgba[photo];[1:v]format=rgba[canvas];[canvas][photo]overlay=54:176[bg];[bg]drawbox=x=54:y=176:w=972:h=500:color=0x0C1636@0.10:t=fill[base]"
    }

    $filterGraph = $base + ',[base]' + ($Filters -join ',') + ',format=yuv420p[v]'
    $arguments = @(
        '-hide_banner',
        '-loglevel', 'error',
        '-y',
        '-i', $imagePath,
        '-f', 'lavfi',
        '-i', 'color=c=0xF7F3EB:s=1080x1350:r=1',
        '-filter_complex', $filterGraph,
        '-map', '[v]',
        '-frames:v', '1',
        $outputPath
    )

    & ffmpeg @arguments
    if ($LASTEXITCODE -ne 0) {
        throw "FFmpeg gagal membuat $outputPath"
    }
}

$paper = '0xF7F3EB'
$navy = '0x0C1636'
$amber = '0xF5B72C'
$coral = '0xE86A4A'
$muted = '0x43516A'

$slides = @(
    @{
        Index = 1
        Image = 'IMG_20260119_091056.jpg'
        Cover = $true
        Filters = @(
            (Add-Box 54 64 238 9 $amber),
            (Add-Text 'PADE / DIGITAL WELLBEING' 54 93 25 '0xFFFFFF' -Bold),
            (Add-Text '5 KEBIASAAN SEHAT' 54 472 69 '0xFFFFFF' -Bold),
            (Add-Text 'UNTUK PEKERJA IT' 54 552 69 '0xF5B72C' -Bold),
            (Add-Text 'Biar fokus di depan layar,' 54 688 34 '0xFFFFFF'),
            (Add-Text 'badan tetap terjaga.' 54 730 34 '0xFFFFFF'),
            (Add-Text 'Geser untuk cek checklistnya.' 54 1116 29 '0xFFFFFF'),
            (Add-Text '01 / 08' 892 1262 24 '0xFFFFFF' -Bold)
        )
    },
    @{
        Index = 2
        Image = 'IMG_20260119_091044.jpg'
        Filters = @(
            (Add-Text 'PADE / HEALTHY IT' 54 66 24 $navy -Bold),
            (Add-Text '01 / MATA JUGA' 54 744 54 $navy -Bold),
            (Add-Text 'BUTUH JEDA' 54 808 54 $coral -Bold),
            (Add-Text 'Setiap 20 menit, lihat jauh selama 20 detik.' 54 916 31 $navy -Bold),
            (Add-Text 'Alihkan pandangan dari layar ke objek jauh.' 54 1004 27 $muted),
            (Add-Text 'Atur brightness agar nyaman dan jangan' 54 1042 27 $muted),
            (Add-Text 'menunggu mata terasa perih.' 54 1080 27 $muted),
            (Add-Box 54 1184 220 8 $amber),
            (Add-Text '02 / 08' 896 1210 24 $navy -Bold)
        )
    },
    @{
        Index = 3
        Image = 'IMG_20260119_091056.jpg'
        Filters = @(
            (Add-Text 'PADE / HEALTHY IT' 54 66 24 $navy -Bold),
            (Add-Text '02 / ATUR LAYAR,' 54 744 54 $navy -Bold),
            (Add-Text 'BUKAN LEHER' 54 808 54 $coral -Bold),
            (Add-Text 'Posisikan layar sedikit di bawah garis mata.' 54 916 31 $navy -Bold),
            (Add-Text 'Bahu rileks, siku kira-kira 90 derajat,' 54 1004 27 $muted),
            (Add-Text 'dan punggung tersangga. Setup kecil bisa' 54 1042 27 $muted),
            (Add-Text 'mengurangi tegang leher.' 54 1080 27 $muted),
            (Add-Box 54 1184 220 8 $amber),
            (Add-Text '03 / 08' 896 1210 24 $navy -Bold)
        )
    },
    @{
        Index = 4
        Image = 'IMG_20260122_004746.jpg'
        Filters = @(
            (Add-Text 'PADE / HEALTHY IT' 54 66 24 $navy -Bold),
            (Add-Text '03 / JEDA ITU' 54 744 54 $navy -Bold),
            (Add-Text 'BAGIAN DARI FLOW' 54 808 54 $coral -Bold),
            (Add-Text 'Bangun dan gerak 2-5 menit setiap 45-60 menit.' 54 916 31 $navy -Bold),
            (Add-Text 'Stretch ringan, isi air minum, atau jalan' 54 1004 27 $muted),
            (Add-Text 'sebentar. Otak dan tubuh sama-sama butuh' 54 1042 27 $muted),
            (Add-Text 'reset.' 54 1080 27 $muted),
            (Add-Box 54 1184 220 8 $amber),
            (Add-Text '04 / 08' 896 1210 24 $navy -Bold)
        )
    },
    @{
        Index = 5
        Image = 'IMG_20250825_110601.jpg'
        Filters = @(
            (Add-Text 'PADE / HEALTHY IT' 54 66 24 $navy -Bold),
            (Add-Text '04 / MINUM' 54 744 54 $navy -Bold),
            (Add-Text 'SEBELUM KERING' 54 808 54 $coral -Bold),
            (Add-Text 'Simpan botol air di dekat keyboard.' 54 916 31 $navy -Bold),
            (Add-Text 'Kerja fokus sering membuat kita lupa minum.' 54 1004 27 $muted),
            (Add-Text 'Jadikan minum sebagai ritual setiap selesai' 54 1042 27 $muted),
            (Add-Text 'satu task atau meeting.' 54 1080 27 $muted),
            (Add-Box 54 1184 220 8 $amber),
            (Add-Text '05 / 08' 896 1210 24 $navy -Bold)
        )
    },
    @{
        Index = 6
        Image = 'IMG_20260729_093912.jpg'
        Filters = @(
            (Add-Text 'PADE / HEALTHY IT' 54 66 24 $navy -Bold),
            (Add-Text '05 / JAGA UDARA' 54 744 54 $navy -Bold),
            (Add-Text 'DAN SUHU' 54 808 54 $coral -Bold),
            (Add-Text 'Perangkat panas, tubuh ikut tidak nyaman.' 54 916 31 $navy -Bold),
            (Add-Text 'Beri ruang untuk sirkulasi udara. Bersihkan' 54 1004 27 $muted),
            (Add-Text 'debu berkala dan hindari bekerja terlalu lama' 54 1042 27 $muted),
            (Add-Text 'di ruangan yang pengap.' 54 1080 27 $muted),
            (Add-Box 54 1184 220 8 $amber),
            (Add-Text '06 / 08' 896 1210 24 $navy -Bold)
        )
    },
    @{
        Index = 7
        Image = 'IMG_20261128_152239.jpg'
        Filters = @(
            (Add-Text 'PADE / QUICK CHECK' 54 66 24 $navy -Bold),
            (Add-Text 'CHECKLIST SEBELUM' 54 744 54 $navy -Bold),
            (Add-Text 'LANJUT CODING' 54 808 54 $coral -Bold),
            (Add-Text '[ ] layar nyaman' 84 932 31 $navy -Bold),
            (Add-Text '[ ] bahu rileks' 84 980 31 $navy -Bold),
            (Add-Text '[ ] sudah minum' 84 1028 31 $navy -Bold),
            (Add-Text '[ ] ada jeda gerak' 84 1076 31 $navy -Bold),
            (Add-Text 'Semua tercentang? Lanjutkan dengan ritme' 54 1150 26 $muted),
            (Add-Text 'yang lebih sehat.' 54 1185 26 $muted),
            (Add-Text '07 / 08' 896 1210 24 $navy -Bold)
        )
    },
    @{
        Index = 8
        Image = 'IMG_20260119_091056.jpg'
        Cover = $true
        Filters = @(
            (Add-Box 54 64 238 9 $amber),
            (Add-Text 'SEHAT JUGA BAGIAN' 54 474 65 '0xFFFFFF' -Bold),
            (Add-Text 'DARI PROFESIONAL' 54 550 65 '0xF5B72C' -Bold),
            (Add-Text 'Simpan carousel ini.' 54 716 35 '0xFFFFFF' -Bold),
            (Add-Text 'Bagikan ke teman satu tim.' 54 764 35 '0xFFFFFF'),
            (Add-Text 'Konten edukasi umum, bukan pengganti' 54 1040 25 '0xFFFFFF'),
            (Add-Text 'diagnosis atau konsultasi tenaga kesehatan.' 54 1075 25 '0xFFFFFF'),
            (Add-Text 'PADE / DIGITAL WELLBEING' 54 1240 25 '0xFFFFFF' -Bold),
            (Add-Text '08 / 08' 892 1262 24 '0xFFFFFF' -Bold)
        )
    }
)

foreach ($slide in $slides) {
    Invoke-Render -Index $slide.Index -ImageName $slide.Image -Filters $slide.Filters -Cover:$slide.Cover
}

$manifest = @{
    title = '5 Kebiasaan Sehat untuk Pekerja IT'
    format = 'Instagram carousel 4:5'
    size = '1080x1350 px'
    slides = $slides.Count
    generated_at = (Get-Date).ToString('s')
    note = 'Konten edukasi umum, bukan diagnosis medis.'
} | ConvertTo-Json
Set-Content -LiteralPath (Join-Path $renderRoot 'manifest.json') -Value $manifest -Encoding UTF8

Write-Output "Carousel selesai: $renderRoot"
