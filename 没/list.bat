@echo off
@chcp 65001 >nul

REM MiDaS で深度推定
python MiDaS\run.py --model_type dpt_large_384 --input_path input --output_path output

REM 出力を depth/ にコピー & fix.py 実行
for %%f in (output\*.png) do (
    copy %%f depth\%%~nxf
    python fix.py %%f depth\%%~nxf
)

REM rgb.txt, depth.txt 更新
del Depth\rgb.txt
del Depth\depth.txt

setlocal enabledelayedexpansion
set counter=0
for %%f in (rgb\*.png) do (
    echo !counter!.0 rgb/%%~nxf >> Depth\rgb.txt
    echo !counter!.0 depth/%%~nxf >> Depth\depth.txt
    set /a counter+=1
)

REM アソシエート & 点群生成
python associate.py Depth\rgb.txt Depth\depth.txt

REM 最初の行を読み取って点群生成
for /f "tokens=2" %%a in (Depth\rgb.txt) do (
    set first_rgb=%%a
    goto :found
)
:found
for /f "tokens=2" %%a in (Depth\depth.txt) do (
    set first_depth=%%a
    goto :found2
)
:found2

python generate_pointcloud.py %first_rgb% %first_depth% sample1.ply
python show
