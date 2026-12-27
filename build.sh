#!/bin/bash
# usage: build.sh src/x.cpp -> bin/x
EMB=${EMB:-/tmp/claude-0/s/765087100334/scratchpad/dl/embree}; OI=${OI:-/tmp/claude-0/s/765087100334/scratchpad/dl/oidn/oidn-2.3.3.x86_64.linux}
mkdir -p bin; n=$(basename $1 .cpp)
g++ -O3 -march=native -ffast-math -fno-finite-math-only -std=c++20 -w $1 -o bin/$n.new -I$EMB/include -I$OI/include -L$EMB/lib -L$OI/lib -lembree4 -lOpenImageDenoise -lpthread -Wl,-rpath,$EMB/lib -Wl,-rpath,$OI/lib && mv bin/$n.new bin/$n
