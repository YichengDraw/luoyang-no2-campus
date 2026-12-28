#!/bin/bash
set -e
cd "$(dirname "$0")"
g++ -Wall -O3 -march=native -ffp-contract=fast -fno-math-errno -shared -std=c++17 -fPIC $(python -m pybind11 --includes) surface.cpp -o surface$(python -c "import sysconfig;print(sysconfig.get_config_var('EXT_SUFFIX'))")
