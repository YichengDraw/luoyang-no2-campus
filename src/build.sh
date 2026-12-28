#!/bin/bash
set -e
source ./env
export PYTHONPATH=$PWD/src/model
python -u src/model/build.py "$@"
python -u src/bake/prep.py "${OUT:-model.json}"
