@echo off
REM Place and route + bitstream for fpga_top on the Tang Nano 20K (Windows, OSS CAD Suite).
REM Input : build\fpga_top.json, written by run_synth_sim.sh in the IIC-OSIC-TOOLS container
REM         (same yosys 0.64 and options, -nodsp, as the gate-level simulation).
REM Output: build\fpga_top.fs  -> flash to SRAM with D:\eda\designs\led\flash_sram.bat build\fpga_top.fs
setlocal
cd /d "%~dp0"
set "OSS=d:\tools\oss-cad-suite"
if not exist "%OSS%\environment.bat" (echo OSS CAD Suite not found: %OSS% & exit /b 1)
call "%OSS%\environment.bat"
if not exist build\fpga_top.json (echo build\fpga_top.json missing & exit /b 1)
nextpnr-himbaechel --json build\fpga_top.json --write build\pnr.json ^
  --device GW2AR-LV18QN88C8/I7 --vopt family=GW2A-18C --vopt cst=constraints\tang_nano_20k.cst ^
  --freq 27 --seed 1 -l build\nextpnr.log
if errorlevel 1 (echo NEXTPNR FAILED & exit /b 1)
gowin_pack -d GW2A-18C -o build\fpga_top.fs build\pnr.json
if errorlevel 1 (echo GOWIN_PACK FAILED & exit /b 1)
echo BUILD OK: build\fpga_top.fs
endlocal
