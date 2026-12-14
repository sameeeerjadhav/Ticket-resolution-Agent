param(
    [Parameter(Mandatory = $true)]
    [string]$ApiKey
)

$envPath = Join-Path $PSScriptRoot "..\.env"
if (-not (Test-Path $envPath)) {
    Copy-Item (Join-Path $PSScriptRoot "..\.env.example") $envPath
}

$content = Get-Content $envPath -Raw
if ($content -match "(?m)^GEMINI_API_KEY=.*$") {
    $content = [regex]::Replace($content, "(?m)^GEMINI_API_KEY=.*$", "GEMINI_API_KEY=$ApiKey")
} else {
    $content = $content.TrimEnd() + "`r`nGEMINI_API_KEY=$ApiKey`r`n"
}
Set-Content -Path $envPath -Value $content -NoNewline
Write-Output "Updated GEMINI_API_KEY in backend/.env"
Write-Output "Restart the backend server for the change to take effect."
