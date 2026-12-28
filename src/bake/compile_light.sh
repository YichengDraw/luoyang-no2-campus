#!/bin/bash
set -e
source ./env
bash src/bake/rayheaders.sh
L=$(python -c 'import embreex,pathlib;print(pathlib.Path(embreex.__file__).parent.parent/"embreex.libs")')
suffix=$(python -c 'import sysconfig;print(sysconfig.get_config_var("EXT_SUFFIX"))')
g++ -O3 -std=c++17 -march=native -fPIC -shared -fopenmp -Wno-attributes -fno-math-errno -ffp-contract=fast \
  $(python -m pybind11 --includes) -Itools/hdr src/bake/radiosity.cpp "$L"/libembree4-*.so.* "$L"/libtbb-*.so.* \
  -Wl,--disable-new-dtags,-rpath,"$L" -o "tools/radiosity$suffix"
