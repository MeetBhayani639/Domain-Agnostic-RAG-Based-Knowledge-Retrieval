@echo off
REM Clean up unnecessary documentation files

cd /d "%~dp0"

echo Deleting unnecessary files...

if exist AUDIT_COMPLETE.md del AUDIT_COMPLETE.md && echo ✓ Deleted AUDIT_COMPLETE.md
if exist AUDIT_EXECUTIVE_SUMMARY.md del AUDIT_EXECUTIVE_SUMMARY.md && echo ✓ Deleted AUDIT_EXECUTIVE_SUMMARY.md
if exist CHANGES_DETAILED.md del CHANGES_DETAILED.md && echo ✓ Deleted CHANGES_DETAILED.md
if exist DOCUMENTATION_INDEX.md del DOCUMENTATION_INDEX.md && echo ✓ Deleted DOCUMENTATION_INDEX.md
if exist README_AUDIT.md del README_AUDIT.md && echo ✓ Deleted README_AUDIT.md
if exist .env.example del .env.example && echo ✓ Deleted .env.example

echo.
echo ✓ Cleanup complete! Project files cleaned up.
echo.
pause
