@echo off
cd C:\SentinelOS
call .venv\Scripts\activate
start /B pythonw daemon.py
exit