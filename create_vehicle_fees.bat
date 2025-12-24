@echo off
REM -------------------------------------------
REM Batch file: create_vehicle_fees.bat
REM Tạo phí gửi xe đầu tháng cho tháng đó
REM -------------------------------------------

REM 1. Đường dẫn Python
set PYTHON_PATH=C:\Users\ADMIN\AppData\Local\Microsoft\WindowsApps\python.exe

REM 2. Thư mục project Django (nơi có manage.py)
set PROJECT_PATH=E:\bluemoon-thao

REM 3. Chuyển đến thư mục project
cd /d %PROJECT_PATH%

REM 4. Lấy tháng và năm hiện tại
for /f %%i in ('powershell -Command "(Get-Date).Month"') do set CURR_MONTH=%%i
for /f %%i in ('powershell -Command "(Get-Date).Year"') do set CURR_YEAR=%%i

echo Thang hien tai: %CURR_MONTH%, Nam: %CURR_YEAR%

REM 5. Chạy Django management command
%PYTHON_PATH% manage.py create_vehicle_fees --month=%CURR_MONTH% --year=%CURR_YEAR%

pause
