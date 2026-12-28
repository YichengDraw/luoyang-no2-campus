// Build via esbuild --platform=node. Compare decoded coordinates with NumPy
// input before the two trajectory differences were taken.
import {decodeTracks} from '../client/hydro.js';
import {gunzipSync} from 'node:zlib';
import {readFileSync} from 'node:fs';
const files=process.argv.slice(2),hydro=files.shift(),buf=gunzipSync(readFileSync(hydro)),b=decodeTracks(buf);
let count=0,errors=0;
if(files.length!==3)throw Error('Three input banks required');
for(const [group,npy] of files.entries()){
    const a=readFileSync(npy),sz=b.rows*64*3;
    const expected=new Int16Array(a.buffer,a.byteOffset+a.byteLength-sz*2,sz);
    for(let i=0;i<sz;i++){
        if(expected[i]!==b.data[4*Math.floor(count/3)+i%3])errors++;
        count++;
    }
}
console.log(JSON.stringify({count,errors,peaks:b.peaks}));
if(errors)throw Error('different trajectories');
