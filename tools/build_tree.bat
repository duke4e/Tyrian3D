@echo off
rem Builds the game in a second tree beside build\game (build\dev by default), for work and tests while the
rem player's build\game runs: the same flags as tools\build_windows.bat, with vcpkg's libraries taken as
rem they are from build\vcpkg_installed (VCPKG_MANIFEST_INSTALL=OFF: a reinstall can hang for long in
rem "Detecting compiler hash"). Run tools\build_windows.bat once first, for the libraries and shadercross.
rem usage: tools\build_tree.bat [tree, default build\dev]
setlocal
set "ROOT=%~dp0.."
for %%i in ("%ROOT%") do set "ROOT=%%~fi"
set "TREE=%~1"
if "%TREE%"=="" set "TREE=build/dev"
set "VS=%ProgramFiles%\Microsoft Visual Studio\2022\Community"
if not exist "%VS%\VC\Auxiliary\Build\vcvars64.bat" (echo Visual Studio 2022 Community is missing >&2 & exit /b 1)
if not exist "%ROOT%\build\shadercross\shadercross.exe" (echo no shadercross: run tools\build_windows.bat first >&2 & exit /b 1)
call "%VS%\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d "%ROOT%"
if not exist "%TREE%\CMakeCache.txt" (
	cmake -G Ninja -S . -B "%TREE%" -DCMAKE_BUILD_TYPE=RelWithDebInfo ^
		-DCMAKE_TOOLCHAIN_FILE="%VS%/VC/vcpkg/scripts/buildsystems/vcpkg.cmake" ^
		-DVCPKG_TARGET_TRIPLET=x64-windows -DVCPKG_INSTALLED_DIR="%ROOT%/build/vcpkg_installed" ^
		-DVCPKG_MANIFEST_INSTALL=OFF -DSHADERCROSS="%ROOT%/build/shadercross/shadercross.exe" || exit /b 1
)
cmake --build "%TREE%" -j %NUMBER_OF_PROCESSORS% || exit /b 1
echo ready: %TREE%\tyrian3d.exe
