@echo off
setlocal
cd /d "%~dp0"
docker info >nul 2>&1 || goto offline
docker compose version || goto offline
if not exist .env (
  powershell.exe -NoProfile -Command "$rng=[Security.Cryptography.RandomNumberGenerator]::Create(); function NewLocalSecret { $b=New-Object byte[] 32; $rng.GetBytes($b); [BitConverter]::ToString($b).Replace('-','') }; $lines=Get-Content -LiteralPath '.env.example'; $lines=$lines -replace '^POSTGRES_PASSWORD=$',('POSTGRES_PASSWORD='+(NewLocalSecret)); $lines=$lines -replace '^SECRET_KEY=$',('SECRET_KEY='+(NewLocalSecret)); Set-Content -LiteralPath '.env' -Value $lines -Encoding Ascii" || goto fail
)
docker compose config --quiet || goto fail
docker compose up --build -d --wait --wait-timeout 180 || goto fail
docker compose exec -T backend python -m backend.demo || goto fail
echo Save the two demo sign-ins printed above on first launch.
echo Create your own customer account in the browser.
for /f "tokens=2 delims=:" %%P in ('docker compose port nginx 80') do start "" "http://127.0.0.1:%%P/"
pause
exit /b 0
:offline
echo Start Docker Desktop in Linux container mode with Docker Compose v2.
pause
exit /b 1
:fail
echo Startup failed. Check .env, port availability and docker compose logs.
docker compose ps -a
pause
exit /b 1
