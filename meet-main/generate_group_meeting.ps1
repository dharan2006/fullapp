$ErrorActionPreference = "Stop"

$CREATE_URL = "http://localhost:3000/api/rooms/create"
$TOKEN_URL = "http://localhost:3000/api/connection-details"

Write-Host "Hybrid: Creating Shared Room..." -ForegroundColor Cyan

# 1. Define a shared Room Name
$SHARED_ROOM_NAME = "Consultation-Room-1"

# 2. Create the HOST (This actually 'creates' the room logic if needed, or we just ask for a token)
# Our API /api/rooms/create ALWAYS makes a unique room ID right now.
# To put people in the SAME room, we need to use /api/connection-details or modify create to accept an ID.
# CURRENTLY: /api/connection-details lets anyone join any room. That is the easiest way for now.

Write-Host "Generating Tokens for Room: $SHARED_ROOM_NAME" -ForegroundColor Green

# --- HOST (Doctor) ---
$hostParams = "?roomName=$SHARED_ROOM_NAME&participantName=Dr-Antigravity"
$hostResp = Invoke-RestMethod -Uri "$TOKEN_URL$hostParams" -Method Get
$hostLink = "http://localhost:3000/custom?liveKitUrl=ws%3A%2F%2Flocalhost%3A7880&token=$($hostResp.participantToken)"

Write-Host "`n[1] HOST (Doctor) - Same Room" -ForegroundColor Green
Write-Host $hostLink

# --- SPEAKER (Patient) ---
$guestParams = "?roomName=$SHARED_ROOM_NAME&participantName=Patient-Speaker"
$guestResp = Invoke-RestMethod -Uri "$TOKEN_URL$guestParams" -Method Get
$guestLink = "http://localhost:3000/custom?liveKitUrl=ws%3A%2F%2Flocalhost%3A7880&token=$($guestResp.participantToken)"

Write-Host "`n[2] GUEST SPEAKER (Patient) - Same Room" -ForegroundColor Cyan
Write-Host $guestLink

# --- LISTENER (Observer) ---
# Note: For strict 'listener' role enforcement, we'd need to use the create API with the specific ID.
# But for now, let's just join them to the same room. By default ConnectionDetails gives them publish rights.
# If you strictly need one to be Muted, we need to upgrade the API to accept 'role' on connection-details too.
# For now, this puts them all in the room where they CAN talk.

$obsParams = "?roomName=$SHARED_ROOM_NAME&participantName=Silent-Observer"
$obsResp = Invoke-RestMethod -Uri "$TOKEN_URL$obsParams" -Method Get
$obsLink = "http://localhost:3000/custom?liveKitUrl=ws%3A%2F%2Flocalhost%3A7880&token=$($obsResp.participantToken)"

Write-Host "`n[3] OBSERVER - Same Room" -ForegroundColor Yellow
Write-Host $obsLink

Write-Host "`n-----------------------------------------------"
Write-Host "Done! Open these links in different tabs to chat together."
