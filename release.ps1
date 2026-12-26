# Makes a release of the version named in KonaWidget.cs, signs it, and with -Publish puts it on GitHub, where every copy of him finds it within a day.
param([string]$Notes, [string]$Key, [string]$Out = "$env:TEMP\KonaWidget release", [switch]$Publish)
$ErrorActionPreference = 'Stop'
if (-not $Key) { $Key = Join-Path (Split-Path $PSScriptRoot) 'Update key - keep private.xml' } # kept outside this folder, so it can't be uploaded
$code = [IO.File]::ReadAllText("$PSScriptRoot\KonaWidget.cs")
$version = [regex]::Match($code, 'const string Version = "(\d+\.\d+\.\d+)"').Groups[1].Value
$public = [regex]::Match($code, 'const string Key = "([^"]+)"').Groups[1].Value
if (-not $version -or -not $public) { throw 'no version or key in KonaWidget.cs' }
# what he says is new, unless other words are given; a version with nothing in news.txt needs some
if (-not $Notes) { $Notes = [regex]::Match([IO.File]::ReadAllText("$PSScriptRoot\news.txt"), "(?m)^$([regex]::Escape($version))\r?\n((?:- .*(?:\r?\n|$))+)").Groups[1].Value.Trim() }
if (-not $Notes) { throw "nothing about $version in news.txt, so give -Notes" }
if ($Publish) {
    if (git -C $PSScriptRoot status --porcelain) { throw 'commit the changes first' }
    if ((git -C $PSScriptRoot rev-parse HEAD) -ne (git -C $PSScriptRoot rev-parse '@{u}')) { throw 'push the changes first' }
    if (git -C $PSScriptRoot ls-remote --tags origin "v$version") { throw "version $version is already out; raise the number in KonaWidget.cs" }
}
New-Item -ItemType Directory -Force $Out | Out-Null
$exe = "$Out\KonaWidget.exe"; $note = "$Out\update.txt"; $pack = "$Out\pack $version"
Push-Location $PSScriptRoot; try { python pixel.py $pack | Out-Null; if ($LASTEXITCODE) { throw 'drawing failed' } } finally { Pop-Location }
& "$PSScriptRoot\build.ps1" -PackDir $pack -OutFile $exe | Out-Null

# the note he reads: version, size, SHA-256, and the signature of those three (see Updates.What)
$size = (Get-Item $exe).Length; $hash = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLower()
$what = [Text.Encoding]::UTF8.GetBytes("KonaWidget`n$version`n$size`n$hash")
$rsa = New-Object Security.Cryptography.RSACryptoServiceProvider; $rsa.PersistKeyInCsp = $false; $rsa.FromXmlString([IO.File]::ReadAllText($Key))
$signature = $rsa.SignData($what, 'SHA256')
$check = New-Object Security.Cryptography.RSACryptoServiceProvider; $check.PersistKeyInCsp = $false; $check.FromXmlString($public)
if (-not $check.VerifyData($what, 'SHA256', $signature)) { throw 'this key does not belong to the one in KonaWidget.cs' }
[IO.File]::WriteAllText($note, "$version`n$size`n$hash`n$([Convert]::ToBase64String($signature))`n")
"made version $version, $size bytes"; $Notes

if ($Publish) {
    # hidden until both files are up, so nobody finds half a release
    $head = git -C $PSScriptRoot rev-parse HEAD
    $words = "$Out\notes.txt"; [IO.File]::WriteAllText($words, $Notes)
    Push-Location $PSScriptRoot
    try {
        gh release create "v$version" $exe $note --title "Version $version" --notes-file $words --target $head --draft; if ($LASTEXITCODE) { throw 'upload failed' }
        gh release edit "v$version" --draft=false --latest; if ($LASTEXITCODE) { throw 'publishing failed' }
    } finally { Pop-Location }
}
