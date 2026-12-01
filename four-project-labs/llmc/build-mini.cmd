@echo off
setlocal
pushd "%~dp0" || exit /b 1
cl /nologo /std:c11 /O2 /utf-8 /I upstream\dev mini_train.c /Fe:mini_train.exe /link Ws2_32.lib
if errorlevel 1 (
  popd
  exit /b 1
)
mini_train.exe %*
set "TRAIN_RESULT=%ERRORLEVEL%"
popd
exit /b %TRAIN_RESULT%
