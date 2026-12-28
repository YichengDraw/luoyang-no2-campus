#!/bin/bash
set -e
source ./env
node_modules/.bin/esbuild src/tests/physics.js --bundle --platform=node --format=cjs --outfile=tests/phys.cjs
node tests/phys.cjs
