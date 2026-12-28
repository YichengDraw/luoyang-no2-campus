// Render the same short non-musical contact sounds as the real-time simulation.
import {makeHit} from '../client/acoustics.js';
import fs from 'node:fs';
fs.mkdirSync('film/audio',{recursive:true});
const buffer={createBuffer(c,n,r){let data=new Float32Array(n);return {data,getChannelData:()=>data,length:n,sampleRate:r};}};
for(const name of ['switch','cradle','slide','ball','swish','stone','leaves','throw','door','drip','cricket','pedal','splash','wood','book']){
    for(let i=0;i<3;i++){
        const b=makeHit(buffer,name,859715+i*533957);
        fs.writeFileSync('film/audio/'+name+'-'+i+'.f32',Buffer.from(b.data.buffer));
    }
}
