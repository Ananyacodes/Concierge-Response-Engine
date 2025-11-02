Param(
  [string]$HotPath = "data/hot",
  [int]$HotDays = 30
)

Write-Host "Expiring hot files older than $HotDays days under $HotPath"
Get-ChildItem -Path $HotPath -Recurse -File | Where-Object {
    ($_.LastWriteTime -lt (Get-Date).AddDays(-$HotDays))
} | ForEach-Object {
    Write-Host "Removing:" $_.FullName
    Remove-Item -LiteralPath $_.FullName -Force
}
