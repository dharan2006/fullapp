$ErrorActionPreference = "Stop"

$API_URL = "http://localhost:3000/api/rooms/create"

Write-Host "Hybrid: Generating Plugin Links..." -ForegroundColor Cyan

# 1. Create a HOST link (for the Doctor/Teacher)
$hostBody = @{
    roomName = "Consultation-Room-1"
    participantName = "Dr. Antigravity"
    apiKey = "my-secure-plugin-key"
    role = "host"
}
try {
    $hostResp = Invoke-RestMethod -Uri $API_URL -Method Post -Body ($hostBody | ConvertTo-Json) -ContentType "application/json"
    Write-Host "`n---------- HOST LINK (Camera/Mic ON) ----------" -ForegroundColor Green
    Write-Host $hostResp.meetingUrl
} catch {
    Write-Host "Error creating Host link: $_" -ForegroundColor Red
}

# 2. Create a LISTENER link (for the Student/Patient - Observer only)
$listenerBody = @{
    roomName = "Consultation-Room-1"
    participantName = "Patient-Observer"
    apiKey = "my-secure-plugin-key"
    role = "listener"
}
try {
    $listenerResp = Invoke-RestMethod -Uri $API_URL -Method Post -Body ($listenerBody | ConvertTo-Json) -ContentType "application/json"
    Write-Host "`n---------- LISTENER LINK (Camera/Mic OFF) ----------" -ForegroundColor Yellow
    Write-Host $listenerResp.meetingUrl
} catch {
    Write-Host "Error creating Listener link: $_" -ForegroundColor Red
}

Write-Host "`n-----------------------------------------------"
Write-Host "Done! Copy these links to your browser to test."
