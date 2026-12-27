<#
.SYNOPSIS
  Encrypt a local course HTML file with a local-only password (AES-256-GCM) and
  force-push an orphan branch containing ONLY the encrypted index.html + README.md.
  Plaintext course source and local git history remain untouched on disk.
#>
[CmdletBinding()]
param(
  [string]$Slug = 'ict',
  [string]$SourceHtml = 'C:\Users\Luminescence\.gemini\antigravity\scratch\ict-review-guide\index.html',
  [string]$PassFile = 'C:\Users\Luminescence\.gemini\antigravity\scratch\.preview-pass',
  [string[]]$DeleteRemoteTags = @('ict-v2.0.0'),
  [string]$Proxy = 'http://127.0.0.1:7890',
  [string]$RemoteUrl = 'https://github.com/Luminescence114/TGU_AUTOMATION_Speedrun.git',
  [switch]$NoDeploy
)

$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir '..') | Select-Object -ExpandProperty Path
$EncryptScript = Join-Path $ScriptDir 'encrypt_preview.mjs'
$CoursesJsonPath = Join-Path $RepoRoot 'courses.json'

function Test-ProxyListening {
  param([string]$ProxyUrl)
  if ([string]::IsNullOrWhiteSpace($ProxyUrl)) { return $false }
  try {
    $uri = [System.Uri]$ProxyUrl
    $client = New-Object System.Net.Sockets.TcpClient
    $iar = $client.BeginConnect($uri.Host, $uri.Port, $null, $null)
    $ok = $iar.AsyncWaitHandle.WaitOne(800, $false)
    if ($ok -and $client.Connected) {
      $client.EndConnect($iar)
      $client.Close()
      return $true
    }
    $client.Close()
    return $false
  } catch {
    return $false
  }
}

function Invoke-GitRemote {
  param([string]$RepoPath, [string[]]$GitArgs, [bool]$UseProxy)
  $baseArgs = @('-C', $RepoPath, '-c', 'http.version=HTTP/1.1')
  if ($UseProxy) {
    $baseArgs += @('-c', "http.proxy=$Proxy")
  }
  & git @baseArgs @GitArgs
  if ($LASTEXITCODE -ne 0) {
    throw "git command failed (exit $LASTEXITCODE): $($GitArgs -join ' ')"
  }
}

function Read-PassFromFile {
  param([string]$PathToFile)
  if (-not (Test-Path $PathToFile)) { return '' }
  $lines = Get-Content -Path $PathToFile -Encoding UTF8
  foreach ($line in $lines) {
    $t = $line.Trim()
    if ($t -and -not $t.StartsWith('#')) { return $t }
  }
  return ''
}

function Get-RepoSlug {
  param([string]$Url)
  if ($Url -match 'github\.com[:/]([^/]+/[^/\.]+?)(?:\.git)?/?$') {
    return $Matches[1]
  }
  return 'Luminescence114/TGU_AUTOMATION_Speedrun'
}

if (-not (Test-Path $SourceHtml)) {
  throw "Source HTML not found: $SourceHtml"
}
if (-not (Test-Path $EncryptScript)) {
  throw "Encrypt script not found: $EncryptScript"
}

# Look up course title from courses.json
$title = $Slug
if (Test-Path $CoursesJsonPath) {
  $courses = Get-Content -Path $CoursesJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
  $match = $courses | Where-Object { $_.slug -eq $Slug } | Select-Object -First 1
  if ($match -and $match.title) {
    $title = [string]$match.title
  }
}

# Resolve password locally (never echo)
$password = Read-PassFromFile -PathToFile $PassFile
$passSource = 'pass-file'
if (-not $password) {
  $repoLocalPass = Join-Path $RepoRoot '.preview-pass'
  $password = Read-PassFromFile -PathToFile $repoLocalPass
  if ($password) { $passSource = 'repo .preview-pass' }
}
if (-not $password) {
  $secure = Read-Host -Prompt "Enter local preview password for '$Slug' (hidden)" -AsSecureString
  $bstr = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
  try {
    $password = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr)
  } finally {
    [System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
  }
  if ($password) { $password = $password.Trim() }
  $passSource = 'secure prompt'
}
if (-not $password) {
  throw "Password cannot be empty."
}

$useProxy = Test-ProxyListening -ProxyUrl $Proxy
if ($useProxy) {
  Write-Host "Using proxy: $Proxy"
} else {
  Write-Host "Proxy not listening; connecting directly."
}

$tmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("tgu-preview-" + $Slug + "-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
$prevEnvPass = $env:TGU_PREVIEW_PASS
$prevGitPrompt = $env:GIT_TERMINAL_PROMPT

try {
  New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null

  # 1. Encrypt single-file HTML locally
  $env:TGU_PREVIEW_PASS = $password
  $outHtml = Join-Path $tmpDir 'index.html'
  & node $EncryptScript --in $SourceHtml --out $outHtml --title $title --slug $Slug
  if ($LASTEXITCODE -ne 0) {
    throw "Encryption failed (exit $LASTEXITCODE)."
  }
  Write-Host "Encrypted with local password (source: $passSource)."

  # 2. Write minimal README for the encrypted orphan branch
  $readme = "# $title (Encrypted Preview)`n`nThis branch intentionally stores only an AES-256-GCM encrypted preview build of ``index.html``.`nSource files remain local until the course is ready to be made public.`n"
  [System.IO.File]::WriteAllText((Join-Path $tmpDir 'README.md'), $readme, (New-Object System.Text.UTF8Encoding($false)))

  # 3. Create orphan git commit with ONLY index.html and README.md and force-push
  $env:GIT_TERMINAL_PROMPT = '0'
  & git -C $tmpDir init | Out-Null
  & git -C $tmpDir checkout --orphan $Slug | Out-Null
  & git -C $tmpDir add index.html README.md
  if ($LASTEXITCODE -ne 0) { throw "git add failed." }
  & git -C $tmpDir commit -m "chore($Slug): publish AES-256-GCM encrypted preview shell"
  if ($LASTEXITCODE -ne 0) { throw "git commit failed." }

  & git -C $tmpDir remote add origin $RemoteUrl
  if ($LASTEXITCODE -ne 0) { throw "git remote add failed." }

  Invoke-GitRemote -RepoPath $tmpDir -GitArgs @('push', '--force', 'origin', "${Slug}:refs/heads/${Slug}") -UseProxy $useProxy
  Write-Host "Force-pushed encrypted orphan branch 'origin/$Slug'."

  # 4. Delete specified remote tags (local tags remain untouched)
  foreach ($tag in $DeleteRemoteTags) {
    if ([string]::IsNullOrWhiteSpace($tag)) { continue }
    $tagRef = "refs/tags/$tag"
    $baseArgs = @('-c', 'http.version=HTTP/1.1')
    if ($useProxy) { $baseArgs += @('-c', "http.proxy=$Proxy") }
    $lsOut = & git @baseArgs ls-remote --tags $RemoteUrl $tagRef
    if ($LASTEXITCODE -eq 0 -and -not [string]::IsNullOrWhiteSpace(($lsOut -join ''))) {
      Invoke-GitRemote -RepoPath $tmpDir -GitArgs @('push', 'origin', ":$tagRef") -UseProxy $useProxy
      Write-Host "Deleted remote tag '$tag' (local tag preserved)."
    } else {
      Write-Host "Remote tag '$tag' not found; skipping."
    }
  }
} finally {
  if ($null -eq $prevEnvPass) { Remove-Item Env:TGU_PREVIEW_PASS -ErrorAction SilentlyContinue } else { $env:TGU_PREVIEW_PASS = $prevEnvPass }
  if ($null -eq $prevGitPrompt) { Remove-Item Env:GIT_TERMINAL_PROMPT -ErrorAction SilentlyContinue } else { $env:GIT_TERMINAL_PROMPT = $prevGitPrompt }
  $password = $null
  if (Test-Path $tmpDir) {
    Remove-Item -Recurse -Force -Path $tmpDir -ErrorAction SilentlyContinue
  }
}

# 5. Optionally trigger deploy-pages.yml via gh CLI
$repoSlug = Get-RepoSlug -Url $RemoteUrl
if ($NoDeploy) {
  Write-Host "Skipping GitHub Actions trigger (-NoDeploy). Trigger manually at: https://github.com/$repoSlug/actions/workflows/deploy-pages.yml"
  exit 0
}

$ghExe = $null
$cmdGh = Get-Command gh -ErrorAction SilentlyContinue
if ($cmdGh) {
  $ghExe = $cmdGh.Source
} else {
  $pluginGh = 'C:\Users\Luminescence\.gemini\config\plugins\github\skills\github\scripts\gh.cmd'
  if (Test-Path $pluginGh) { $ghExe = $pluginGh }
}

if ($ghExe) {
  $prevHttp = $env:HTTP_PROXY
  $prevHttps = $env:HTTPS_PROXY
  try {
    if ($useProxy) {
      $env:HTTP_PROXY = $Proxy
      $env:HTTPS_PROXY = $Proxy
    }
    & $ghExe workflow run deploy-pages.yml -R $repoSlug
    if ($LASTEXITCODE -eq 0) {
      Write-Host "Triggered GitHub Actions workflow 'deploy-pages.yml' for $repoSlug."
    } else {
      Write-Warning "Failed to trigger deploy-pages.yml via gh. Please trigger manually at: https://github.com/$repoSlug/actions/workflows/deploy-pages.yml"
    }
  } finally {
    if ($null -eq $prevHttp) { Remove-Item Env:HTTP_PROXY -ErrorAction SilentlyContinue } else { $env:HTTP_PROXY = $prevHttp }
    if ($null -eq $prevHttps) { Remove-Item Env:HTTPS_PROXY -ErrorAction SilentlyContinue } else { $env:HTTPS_PROXY = $prevHttps }
  }
} else {
  Write-Host "gh CLI not found. Please trigger deploy manually at: https://github.com/$repoSlug/actions/workflows/deploy-pages.yml"
}
