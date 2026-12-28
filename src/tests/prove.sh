#!/bin/bash
set -e
source ./env
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.json
export HTML=${HTML:-web/prove.html}
ENTRY=../tests/prove.js SHELLHTML=../tests/prove.html node src/client/pack.cjs
node src/tests/views.cjs
