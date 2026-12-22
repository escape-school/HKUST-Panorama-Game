# 在项目中重新生成 Windows 漫游程序。编译前请先退出游戏。
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$root = Split-Path -Parent $source
$launch = Join-Path $root '启动文件'
$exe = Join-Path $launch 'Clearwater79.exe'
$archive = Join-Path $source 'Windows编译工具.zip'
if (!(Test-Path -LiteralPath $launch -PathType Container)) { throw '缺少启动文件目录。' }
if (Get-Process -Name Clearwater79 -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $exe }) {
    throw '请先退出正在运行的游戏，再重新编译。'
}
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne '7f4f41e01cde4ff5cbb032204ce00600e443debe320ea9e34c9fde50a87fe0d3') {
    throw '编译工具文件不完整。'
}
$work = Join-Path $source ('build-' + [guid]::NewGuid().ToString('N'))
$originalGlobal = $env:ZIG_GLOBAL_CACHE_DIR
$originalLocal = $env:ZIG_LOCAL_CACHE_DIR
$null = New-Item -ItemType Directory -Path $work
try {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [System.IO.Compression.ZipFile]::ExtractToDirectory($archive, (Join-Path $work 'compiler'))
    $env:ZIG_GLOBAL_CACHE_DIR = Join-Path $work 'global'
    $env:ZIG_LOCAL_CACHE_DIR = Join-Path $work 'local'
    $out = Join-Path $work 'Clearwater79.exe'
    $code = Join-Path $source 'campus79.cpp'
    $options = @(
        'c++', '-std=c++17', '-O2', '-DNDEBUG', '-DUNICODE', '-D_UNICODE',
        '-fno-exceptions', '-fno-rtti', '-Wno-unknown-pragmas', '-s',
        '-Wl,/subsystem:windows', '-o', $out, $code,
        '-lgdi32', '-luser32', '-ld3d11', '-ldxgi', '-ld3dcompiler_47',
        '-lwindowscodecs', '-lole32', '-luuid'
    )
    & (Join-Path $work 'compiler\zig.exe') @options
    if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $out -PathType Leaf)) {
        throw "编译失败，原程序保持不变。退出码 $LASTEXITCODE"
    }
    if (Test-Path -LiteralPath $exe) {
        [System.IO.File]::Replace($out, $exe, (Join-Path $work 'previous.exe'))
    } else {
        [System.IO.File]::Move($out, $exe)
    }
    Write-Output "已生成 $exe"
} finally {
    $env:ZIG_GLOBAL_CACHE_DIR = $originalGlobal
    $env:ZIG_LOCAL_CACHE_DIR = $originalLocal
    $actual = (Resolve-Path -LiteralPath $work).Path
    $item = Get-Item -LiteralPath $actual -Force
    if ($actual -eq $work -and $item.Parent.FullName -eq $source -and
        $item.Name -match '^build-[a-f0-9]{32}$' -and
        !($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        Remove-Item -LiteralPath $actual -Recurse -Force
    }
}
