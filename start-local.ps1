# 로컬 실행 스크립트
Write-Host "🚀 온라인 리터러시 평가 시스템 로컬 실행" -ForegroundColor Green

# 기존 프로세스 정리
Write-Host "📦 기존 프로세스 정리 중..." -ForegroundColor Yellow
Get-Process | Where-Object {$_.ProcessName -like "*node*" -or $_.ProcessName -like "*python*"} | Stop-Process -Force -ErrorAction SilentlyContinue

# 백엔드 실행
Write-Host "🔧 백엔드 실행 중..." -ForegroundColor Yellow
Start-Process PowerShell -ArgumentList "-NoExit", "-Command", "cd '$PWD\backend'; python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

# 잠시 대기
Start-Sleep -Seconds 5

# 프론트엔드 실행
Write-Host "🎨 프론트엔드 실행 중..." -ForegroundColor Yellow
Start-Process PowerShell -ArgumentList "-NoExit", "-Command", "cd '$PWD\frontend'; npm start"

# 잠시 대기
Start-Sleep -Seconds 3

Write-Host "✅ 시작 완료!" -ForegroundColor Green
Write-Host "🌐 프론트엔드: http://localhost:3000" -ForegroundColor Cyan
Write-Host "🔧 백엔드 API: http://localhost:8000/docs" -ForegroundColor Cyan

# 브라우저 열기
Start-Sleep -Seconds 10
Start-Process "http://localhost:3000" 