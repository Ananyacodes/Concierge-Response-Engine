Param(
  [string]$HotPath = "data/hot",
  [string]$MinioEndpoint = "http://minio:9000",
  [string]$Bucket = "qinsight-cold"
)

Write-Host "Moving expired hot files to cold storage (stub)."
Get-ChildItem -Path $HotPath -Recurse -File | Where-Object {
    ($_.LastWriteTime -lt (Get-Date).AddDays(-30))
} | ForEach-Object {
    Write-Host "Would move to cold: " $_.FullName
    # In production, call AWS CLI or MinIO client to upload then remove.
}
