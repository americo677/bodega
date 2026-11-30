#!/usr/bin/env bash
# Cross-compiles the Windows test programs into fixtures/build/.
# Requires mingw-w64 (on macOS, typically `brew install mingw-w64`; not verified here).
# -static avoids needing the MinGW runtime DLLs inside the bottle.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build

x86_64-w64-mingw32-gcc -O1 -static -o build/hello64.exe hello.c
i686-w64-mingw32-gcc   -O1 -static -o build/hello32.exe hello.c
x86_64-w64-mingw32-gcc -O1 -static -o build/avx64.exe   avx.c

echo "built: $(ls build | tr '\n' ' ')"
