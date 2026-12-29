@echo off
setlocal
pushd "%~dp0..\..\.." || exit /b 1
".\qwen3-tts\.venv\Scripts\python.exe" -B -X utf8 "production\batches\sakurai-258\open_review.py" %1
if errorlevel 1 (
  echo Check the project drive and external drive E: before opening the review again.
  pause
  popd
  exit /b 1
)
popd
