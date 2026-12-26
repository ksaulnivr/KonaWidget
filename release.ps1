# Makes a release of the version named in KonaWidget.cs, signs it, and with -Publish puts it on GitHub, where every copy of him finds it within a day.
param([string]$Notes, [string]$Key, [string]$Out, [switch]$Publish)
$ErrorActionPreference = 'Stop'
if (-not $Key) { $Key = Join-Path (Split-Path $PSScriptRoot) 'Update key - keep private.xml' } # kept outside this folder, so it can't be uploaded
if (-not $Out) { $Out = Join-Path $env:TEMP "KonaWidget release $([Guid]::NewGuid().ToString('N'))" } # a new folder every time, so nothing left lying about can end up in a signed file
if (Test-Path -LiteralPath $Out) { throw "$Out is already there" }
$code = [IO.File]::ReadAllText("$PSScriptRoot\KonaWidget.cs")
$version = [regex]::Match($code, 'const string Version = "(\d+\.\d+\.\d+)"').Groups[1].Value
$public = [regex]::Match($code, 'const string Key = "([^"]+)"').Groups[1].Value
if (-not $version -or -not $public) { throw 'no version or key in KonaWidget.cs' }
# what he says is new, unless other words are given; a version with nothing in news.txt needs some
if (-not $Notes) { $Notes = [regex]::Match([IO.File]::ReadAllText("$PSScriptRoot\news.txt"), "(?m)^$([regex]::Escape($version))\r?\n((?:- .*(?:\r?\n|$))+)").Groups[1].Value.Trim() }
if (-not $Notes) { throw "nothing about $version in news.txt, so give -Notes" }
if ($Publish) {
    function Ask-Git { $said = git -C $PSScriptRoot @args; if ($LASTEXITCODE) { throw "git $args failed, so nothing is certain" }; $said } # no answer is not a yes
    Ask-Git fetch --quiet origin
    if (Ask-Git status --porcelain) { throw 'commit the changes first' }
    if ((Ask-Git rev-parse HEAD) -ne (Ask-Git rev-parse '@{u}')) { throw 'push the changes first' }
    if (Ask-Git ls-remote --tags origin "v$version") { throw "version $version is already out; raise the number in KonaWidget.cs" }
}
New-Item -ItemType Directory $Out | Out-Null
$exe = "$Out\KonaWidget.exe"; $note = "$Out\update.txt"; $pack = "$Out\pack"; $from = $PSScriptRoot
if ($Publish) { # made from exactly what is on GitHub, not from whatever else is in this folder
    git -C $PSScriptRoot archive --format=zip -o "$Out\source.zip" HEAD; if ($LASTEXITCODE) { throw 'could not take the code out of git' }
    $from = "$Out\source"; Expand-Archive -LiteralPath "$Out\source.zip" -DestinationPath $from
}
Push-Location $from; try { python -B pixel.py $pack | Out-Null; if ($LASTEXITCODE) { throw 'drawing failed' } } finally { Pop-Location }
& "$from\build.ps1" -PackDir $pack -OutFile $exe | Out-Null

if (-not $Publish) { "made version $version to try out, not signed, in $Out"; $Notes; return } # only what goes out gets signed

# the note he reads: version, size, SHA-256, and the signature of those three (see Updates.What)
$size = (Get-Item $exe).Length; $hash = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLower()
$what = [Text.Encoding]::UTF8.GetBytes("KonaWidget`n$version`n$size`n$hash")
$rsa = New-Object Security.Cryptography.RSACryptoServiceProvider; $rsa.PersistKeyInCsp = $false; $rsa.FromXmlString([IO.File]::ReadAllText($Key))
$signature = $rsa.SignData($what, 'SHA256')
$check = New-Object Security.Cryptography.RSACryptoServiceProvider; $check.PersistKeyInCsp = $false; $check.FromXmlString($public)
if (-not $check.VerifyData($what, 'SHA256', $signature)) { throw 'this key does not belong to the one in KonaWidget.cs' }
[IO.File]::WriteAllText($note, "$version`n$size`n$hash`n$([Convert]::ToBase64String($signature))`n")
"made version $version, $size bytes, in $Out"; $Notes

& {
    # hidden until both files are up, so nobody finds half a release
    $head = git -C $PSScriptRoot rev-parse HEAD
    $words = "$Out\notes.txt"; [IO.File]::WriteAllText($words, $Notes)
    Push-Location $PSScriptRoot
    try {
        gh release create "v$version" $exe $note --title "Version $version" --notes-file $words --target $head --draft; if ($LASTEXITCODE) { throw 'upload failed' }
        gh release edit "v$version" --draft=false --latest; if ($LASTEXITCODE) { throw 'publishing failed' }
    } finally { Pop-Location }
    # what people get has to be what was signed
    gh release download "v$version" --repo (git -C $PSScriptRoot remote get-url origin) --dir "$Out\check"; if ($LASTEXITCODE) { throw 'could not fetch the release to check it' }
    foreach ($f in $exe, $note) { if ((Get-FileHash -LiteralPath $f).Hash -ne (Get-FileHash -LiteralPath "$Out\check\$(Split-Path $f -Leaf)").Hash) { throw "$(Split-Path $f -Leaf) on GitHub is not the one that was made here" } }
    'checked: the files on GitHub are the ones signed here'
}
