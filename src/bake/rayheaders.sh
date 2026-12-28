#!/bin/bash
# Exact C ABI used for the single ray interface of embreex 4.4.0 wheels.
set -e
mkdir -p tools/hdr/embree4;cd tools/hdr/embree4
fetch(){
 test -s "$2" && return 0
 curl --fail --noproxy '*' -sSL --max-time 25 https://raw.githubusercontent.com/RenderKit/embree/v4.4.0/"$1" -o "$2" || curl -sSfL --max-time 35 --noproxy '*' https://cdn.jsdelivr.net/gh/RenderKit/embree@v4.4.0/"$1" -o "$2"
}
for h in rtcore rtcore_{device,buffer,common,ray,geometry,quaternion,scene,builder};do fetch "include/embree4/$h.h" "$h.h";done
fetch kernels/rtcore_config.h.in rtcore_config.h.in
sed -e '/^#cmakedefine /d' -e 's/^#cmakedefine01 \(.*\)/#define \1 0/' \
-e 's/@EMBREE_VERSION_MAJOR@/4/g;s/@EMBREE_VERSION_MINOR@/4/g;s/@EMBREE_VERSION_PATCH@/0/g;s/@EMBREE_VERSION_NUMBER@/40400/g;s/@EMBREE_VERSION_NOTE@//g;s/@EMBREE_MAX_INSTANCE_LEVEL_COUNT@/1/g;s/@EMBREE_API_NAMESPACE@//g' rtcore_config.h.in >rtcore_config.h
