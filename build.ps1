# Builds KonaWidget.exe from KonaWidget.cs and the packed scenes (python pixel.py <PackDir>).
param([Parameter(Mandatory)][string]$PackDir, [Parameter(Mandatory)][string]$OutFile)
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$odd = Get-ChildItem $PackDir | Where-Object { $_.PSIsContainer -or $_.Name -notmatch '^[\w~@-]+\.(set|room|map|eyes|txt|ico)$' }; if ($odd) { throw "not one of his pictures: $($odd[0].Name)" }
$list = [IO.Path]::GetTempFileName() # there are too many picture files to name on the command line
Get-ChildItem $PackDir -File | Where-Object Name -ne 'cat.ico' | ForEach-Object { "/resource:`"$($_.FullName)`",$($_.Name)" } | Set-Content $list -Encoding UTF8
"/resource:`"$PSScriptRoot\news.txt`",news.txt" | Add-Content $list -Encoding UTF8
& $csc /nologo /target:winexe /optimize+ /platform:x64 "/win32icon:$PackDir\cat.ico" "@$list" `
    /r:System.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.Web.Extensions.dll "/out:$OutFile" "$PSScriptRoot\KonaWidget.cs"
$failed = $LASTEXITCODE -ne 0; Remove-Item $list
if ($failed) { throw "compile failed" }
Get-Item $OutFile | Select-Object Name, @{n = 'MB'; e = { [math]::Round($_.Length / 1MB, 2) } }
