# Windows PowerShell 5.1 / PowerShell 7
[CmdletBinding()]
param([switch]$Play, [switch]$AllModels, [switch]$Verify)

$ErrorActionPreference = 'Stop'
$models = Join-Path $PSScriptRoot 'Blender模型'
$launch = Join-Path $PSScriptRoot '启动文件'
$game = Join-Path $launch 'Clearwater79.exe'
if (!(Test-Path -LiteralPath $game -PathType Leaf)) { throw '未找到启动程序，请保留项目的目录结构。' }
$entries = @(
    @{ Name='清水湾79_生活实验室与咖啡廊.blend'; Bytes=2361985506L; Sha='071e0d487a38196a9e5f64d798970ca5d8fd1ea256da20b9d4c1c9ed8f3f4b7b' }
)
if ($AllModels) {
    $entries += @(
        @{ Name='HKUST_校园.blend'; Bytes=568764739L; Sha='24f4d5435cf1cdfc6b79c66b06768044be732cbd1ff9c573914860fde5193973' }
        @{ Name='HKUST_清水湾主楼.blend'; Bytes=1415230389L; Sha='9e3285cf5b123e4807cd0fd87c421f64895be7a9a958aa20e1a9fca860bd3c7f' }
        @{ Name='独立样间_全景机位.blend'; Bytes=165803211L; Sha='7389845196f20bbf8d50e26775595327e47f551ed223dcd153ca4ad7540454f7' }
    )
    $library = Join-Path $models '清水湾79_校园场景.blend'
    if (!(Test-Path -LiteralPath $library) -or (Get-Item -LiteralPath $library).Length -lt 1024) {
        throw '未下载校园场景库。请在项目根目录运行 git lfs pull。'
    }
}
foreach ($entry in $entries) {
    $out = Join-Path $models $entry.Name
    if (Test-Path -LiteralPath $out) {
        if ($Verify -and (Get-FileHash -LiteralPath $out -Algorithm SHA256).Hash -ne $entry.Sha) {
            throw "现有模型与发布版本不同，保留原文件。请先备份自己的修改。$out"
        }
        Write-Host "保留现有模型  $($entry.Name)"
        continue
    }
    $archive = $out + '.gz'
    if (!(Test-Path -LiteralPath $archive -PathType Leaf) -or (Get-Item -LiteralPath $archive).Length -lt 1024) {
        throw "缺少完整模型 $($entry.Name).gz。请安装 Git LFS，并在项目根目录运行 git lfs pull。"
    }
    $tmp = $out + '.' + [Guid]::NewGuid().ToString('N') + '.restore-tmp'
    Write-Host "正在还原  $($entry.Name)"
    try {
        $inputFile = [IO.File]::OpenRead($archive)
        try {
            $stream = [IO.Compression.GZipStream]::new($inputFile, [IO.Compression.CompressionMode]::Decompress)
            try {
                $outputFile = [IO.File]::Open($tmp, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
                try { $stream.CopyTo($outputFile, 1048576) } finally { $outputFile.Dispose() }
            } finally { $stream.Dispose() }
        } finally { $inputFile.Dispose() }
        if ((Get-Item -LiteralPath $tmp).Length -ne $entry.Bytes -or
            (Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash -ne $entry.Sha) {
            throw "校验失败，请重新下载 $archive"
        }
        [IO.File]::Move($tmp, $out)
    } finally {
        if (Test-Path -LiteralPath $tmp -PathType Leaf) { Remove-Item -LiteralPath $tmp }
    }
}
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut((Join-Path $launch '启动游戏.lnk'))
$shortcut.TargetPath = $game
$shortcut.WorkingDirectory = $launch
$shortcut.Arguments = ''
$shortcut.IconLocation = $game + ',0'
$shortcut.Description = '香港科技大学清水湾校园漫游'
$shortcut.Save()
if ($Play) {
    Start-Process -FilePath $game -WorkingDirectory $launch
} else {
    Write-Host "游戏已就绪  $game"
}
