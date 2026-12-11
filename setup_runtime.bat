@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "UV_CACHE_DIR=%~dp0..\runtime\uv-cache"
set "UV_PYTHON_INSTALL_DIR=%~dp0..\runtime\python"
set "UV=%~dp0..\runtime\uv-0.11.8.data\scripts\uv.exe"
set "PY=.venv-windows\Scripts\python.exe"
if exist "%UV%" goto python
curl.exe -fLsS --retry 3 -o "..\runtime\uv.whl" "https://files.pythonhosted.org/packages/f9/9b/a91a9c60dcae0e1e3da06377d38f32118a523697d461fe41bc9f117ecf59/uv-0.11.8-py3-none-win_amd64.whl" || exit /b 1
certutil -hashfile "..\runtime\uv.whl" SHA256 | findstr /i "306c624c68d95dd7ea3647675323d72c1abc25f91c3e92ae4cd6f0f11b508726" >nul || exit /b 1
tar.exe -xf "..\runtime\uv.whl" -C "..\runtime" "uv-0.11.8.data/scripts/uv.exe" || exit /b 1
:python
if not exist "%PY%" (
    "%UV%" venv --managed-python --python 3.12 ".venv-windows" || exit /b 1
)
"%UV%" pip install --python "%PY%" "torch==2.10.0+cu128" --index-url https://download.pytorch.org/whl/cu128 || exit /b 1
"%UV%" pip install --python "%PY%" -r windows-requirements.txt || exit /b 1
"%PY%" -c "import tkinter,torch,triton,av"
exit /b %errorlevel%
