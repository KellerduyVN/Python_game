param(
    [string]$ProjectName = 'cyberguard-digital-defense'
)
$ErrorActionPreference = 'Stop'
$web = Join-Path $PSScriptRoot '..\game\build\web'
$web = [System.IO.Path]::GetFullPath($web)
if (-not (Test-Path -LiteralPath (Join-Path $web 'index.html'))) {
    throw 'Build the game first with: python deployment/build_web.py --deploy'
}
if (-not $env:GAME_API_URL -or -not $env:GAME_API_URL.StartsWith('https://')) {
    throw 'Set GAME_API_URL to the deployed backend HTTPS URL before publishing.'
}
if (-not (Get-Command wrangler -ErrorAction SilentlyContinue)) {
    throw 'Cloudflare Wrangler is not installed or is not on PATH. Install it, authenticate with wrangler login, then retry.'
}
wrangler whoami
if ($LASTEXITCODE -ne 0) {
    throw 'Cloudflare access is not authenticated. Run wrangler login, then retry.'
}
wrangler pages deploy $web --project-name $ProjectName
if ($LASTEXITCODE -ne 0) {
    throw 'Cloudflare Pages publish failed; the current build remains available locally.'
}
