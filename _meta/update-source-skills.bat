@echo off
REM ============================================================
REM  Weekly auto-update for skill source repos
REM  - pulls Charles Skills + botble-codex-skills
REM  - syncs their skills into the library (repo version wins)
REM  - files everything, rebuilds skill-catalog.html, commits & pushes
REM  Scheduled via Windows Task Scheduler (see AGENTS.md)
REM ============================================================
setlocal
set "GIT=C:\Program Files\Git\cmd\git.exe"
set "LIB=D:\My Projects\Skills"
set "ARC=%LIB%\New_Skills\_source_archives"
set "LOG=%LIB%\_meta\update-sources.log"

echo [%DATE% %TIME%] === source update start === >> "%LOG%"

REM -- 1. pull source repos --
"%GIT%" -C "%ARC%\Charles Skills\charles-skills" pull --ff-only >> "%LOG%" 2>&1
echo [%DATE% %TIME%] charles pull exit: %errorlevel% >> "%LOG%"
"%GIT%" -C "%ARC%\botble-codex-skills" pull --ff-only >> "%LOG%" 2>&1
echo [%DATE% %TIME%] botble pull exit: %errorlevel% >> "%LOG%"

REM -- 2. copy botble skills into the New_Skills inbox (overwrites = repo wins) --
if exist "%ARC%\botble-codex-skills\skills" (
    robocopy "%ARC%\botble-codex-skills\skills" "%LIB%\New_Skills" /E /NFL /NDL /NJH /NJS >> "%LOG%"
    echo [%DATE% %TIME%] botble skills copied (robocopy code %errorlevel%) >> "%LOG%"
)

REM -- 3. charles skills -> categories (repo wins) --
python "%LIB%\_meta\sync_charles.py" >> "%LOG%" 2>&1

REM -- 4. file everything + rebuild catalog --
python "%LIB%\_meta\process_new_skills.py" >> "%LOG%" 2>&1

REM -- 5. commit & push the library --
"%GIT%" -C "%LIB%" add -A >> "%LOG%" 2>&1
"%GIT%" -C "%LIB%" -c user.name=dannyzia -c user.email=dannyzia@users.noreply.github.com commit -m "Weekly auto-update from source repos" >> "%LOG%" 2>&1
if %errorlevel%==0 (
    "%GIT%" -C "%LIB%" push >> "%LOG%" 2>&1
    echo [%DATE% %TIME%] pushed to github >> "%LOG%"
) else (
    echo [%DATE% %TIME%] nothing new to commit >> "%LOG%"
)

echo [%DATE% %TIME%] === source update done === >> "%LOG%"
endlocal
exit /b 0
