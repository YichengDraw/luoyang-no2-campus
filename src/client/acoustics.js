// Original procedural campus sound. Web Audio is created only by enable().
// Metres, seconds, world +X right, +Y forward, +Z up. The ambient beds are packed inside the offline client.
const SR = 24000, TAU = 2 * Math.PI;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const rand = (a, b) => a + (b - a) * Math.random();
const pos = (x, y, z) => ({x, y, z});
const spray = [pos(-1.41, 11.774, .44), pos(0, 12.76, .78), pos(1.41, 13.746, .43)];
const kindInfo = {
    // Lifetime of the generated sample, peak limit, audible radius, minimum retrigger time.
    door:    [.64, .212, 23, .070], slide:   [.83, .167, 22, .115],
    switch:  [.17, .121,  8, .052], sit:     [.56, .135,  9, .140],
    ball:    [.51, .279, 31, .039], kick:    [.38, .262, 24, .044],
    swish:   [.49, .142, 14, .115], book:    [.46, .148, 11, .065],
    chair:   [.68, .197, 17, .096], jump:    [.32, .154, 12, .125],
    land:    [.44, .199, 16, .112], cradle:  [.13, .124, 10, .025],
    bell:    [1.38,.163, 38, .280], pickup:  [.22, .098,  7, .041],
    bike:    [.58, .154, 15, .104], throw:   [.37, .123, 11, .064],
    stone:   [.32, .153,  7, .084], wood:    [.41, .154,  8, .084],
    grass:   [.37, .132,  7, .084], rubber:  [.32, .138,  7, .084],
    splash:  [.37, .150,  6, .083], pedal:   [.17, .048,  7, .088],
    bird:    [1.24,.095, 47, .998], cricket: [.85, .049, 36, .477],
    drop:    [.24, .043,  9, .047], leaves:  [1.66,.086, 27, .726],
    drip:    [.39, .036, 11, .072]
};

// Short sound models use a local pseudo-random generator to keep variations
// independent of the application's timing and its physics simulation.
function randomStream(seed) {
    let n = seed | 0;
    return () => {
        n = (Math.imul(n, 1664525) + 1013904223) | 0;
        return (n >>> 0) / 4294967296;
    };
}
function noiseBand(freq, q, random) {
    // Constant-peak bandpass. Balance broad and narrow bands for impact synthesis.
    const w = TAU * clamp(freq, 38, SR * .44) / SR;
    const a = Math.sin(w) / (2 * q), k = a / (1 + a);
    const b = 2 * Math.cos(w) / (1 + a), c = (a - 1) / (1 + a);
    const energy = .40 * Math.sqrt(k);
    let y1 = 0, y2 = 0, x1 = 0, x2 = 0;
    return () => {
        const x = random() * 2 - 1;
        const y = energy * (x - x2) + b * y1 + c * y2;
        x2 = x1; x1 = x; y2 = y1; y1 = y;
        return y;
    };
}

export function makeHit(ctx, kind, seed) {
    const [duration, peak] = kindInfo[kind];
    const stream = randomStream(seed), r = (lo, hi) => lo + (hi - lo) * stream();
    const buf = ctx.createBuffer(1, Math.ceil(SR * duration), SR);
    const out = buf.getChannelData(0), n = out.length;
    // An impulse followed by a relaxation towards a resonant mode. The
    // frequency offset falls off faster than the envelope, as on a flexing shell.
    function ring(t, f, decay, amp, offset = 0, attack = .0008) {
        const start = Math.round(t * SR);
        const len = Math.min(n - start, Math.ceil(SR * decay * 6.6));
        const fall = Math.exp(-1 / (SR * decay)), relax = Math.exp(-3.4 / (SR * decay));
        let ph = 0, mod = offset * TAU / SR;
        for (let i = 0; i < len; i++) {
            ph += f * TAU / SR + mod;
            out[start+i] += amp * Math.min(1, i / (attack * SR)) * Math.sin(ph);
            amp *= fall;
            mod *= relax;
        }
    }
    function friction(t, length, amp, f, q = .75, rise = .04) {
        const band = noiseBand(f, q, stream);
        const start = Math.round(t * SR), len = Math.min(n-start, Math.ceil(length * SR));
        for (let j = 0; j < len; j++) {
            const u = j / len;
            const env = u < rise ? u / rise : ((1-u)/(1-rise)) ** 2;
            out[start+j] += amp * env * band();
        }
    }
    function chirp(t, length, a, b, strength, bend = 0, flutter = 0) {
        const start = Math.round(t * SR), len = Math.min(n-start, Math.ceil(length * SR));
        let ph = 0;
        for (let i = 0; i < len; i++) {
            const u = i / len;
            const arc = Math.sin(Math.PI * u);
            ph += TAU * (a + (b-a)*u + bend*arc + flutter*Math.sin(i*TAU*31/SR)) / SR;
            out[start+i] += strength * arc*arc * Math.sin(ph);
        }
    }
    function knock(t, amp, f) {
        ring(t,f,.037,amp*.73,f*.08);
        ring(t+.002,f*r(1.41,1.56),.028,.37*amp);
        ring(t,f*2.39,.018,.23*amp);
        friction(t,.079,1.19*amp,f*3.8,.86);
        friction(t+.005,.107,.777*amp,f*1.3,1.76);
    }
    function catchClick(t, amp, f) {
        friction(t, .025, amp*1.52, f, .82);
        ring(t, f*.69, .009, amp*.54, 55);
        ring(t, f*1.74, .004, amp*.24);
    }
    function grit(t, length, count, amp, f) {
        for (let i = 0; i < count; i++) {
            const u = stream();
            friction(t + length*u, r(.006,.043), amp*(1-u*.68)*r(.28,1), f*r(.63,1.85), r(.56,2.68));
        }
    }
    function bubble(t, amp, f) {
        ring(t, f, r(.006,.019), amp, -f*.337);
        friction(t, .037, amp, f*1.6);
    }
    function shoe(t, gain, surface) {
        const toe = t + r(.079,.135), heel = t + r(.002,.016);
        const firm = surface==='stone' || surface==='wood';
        const f = r(69,98), mass = gain * r(.77,1.04);
        // A heel briefly loads the ground, with a softer contact on the forefoot.
        // Looser surfaces break that contact into many small, overlapping grains.
        friction(t,.133,mass*.83,192,.79,.127);
        friction(heel,.073,mass*.71,412,.68,.103);
        ring(heel,f,.029,mass*(firm ? .46 : .32),13,.004);
        ring(heel+.013,f*1.73,.019,.126*gain);
        friction(toe,.123,gain*r(.247,.419),r(234,405),.61,.117);
        friction(toe+.018,.141,gain*.171,r(362,566),.69,.355);
        switch(surface) {
            case 'grass':
                friction(t,.241,.66*gain,831,.8,.276);
                grit(heel,.107,12,.82*gain,2267);
                grit(toe,.161,17,.64*gain,2746);
                grit(toe+.019,.12,8,.53*gain,839);
                break;
            case 'wood':
                ring(heel,r(120,168),.052,.414*gain,4);
                ring(heel+.004,r(213,249),.029,.165*gain);
                ring(toe,r(112,171),.038,.21*gain);
                friction(heel,.041,.387*gain,1684,.74,.083);
                friction(toe,.111,.24*gain,971);
                if (stream()<.37) chirp(toe,.079,529,353,.047*gain,153,22);
                break;
            case 'rubber':
                friction(heel,.122,.628*gain,538,.83,.155);
                friction(toe,.098,.245*gain,1277,.87,.27);
                if (stream()<.30) chirp(toe,.058,722,834,.072*gain,171,24);
                break;
            case 'splash':
                friction(heel,.22,.942*gain,1234,.517,.14);
                for (let i=0; i<21; i++) bubble(t+r(.005,.19),r(.031,.126)*gain,r(461,3240));
                grit(toe,.132,14,.51*gain,3242);
                break;
            default:
                friction(heel,.039,.578*gain,1542,.66,.129);
                friction(toe,.093,.331*gain,1195,.63,.155);
                grit(heel,.038,5,.35*gain,2702);
                grit(toe,.096,6,.199*gain,2640);
        }
    }
    switch (kind) {
        case 'stone': case 'wood': case 'grass': case 'rubber': case 'splash':
            shoe(.001,1,kind); break;
        case 'door':
            catchClick(.003, .72, 1277);
            knock(.018, .62, 174);
            ring(.016,737,.031,.14);
            friction(.038,.41,.237,343,1.04,.342);
            grit(.058,.218,13,.167,759);
            chirp(.056,.194,r(201,243),r(270,320),.018,54,4.8);
            knock(.303, .79, 89);
            catchClick(.322, .39, 2081);
            ring(.342, 381, .027, .15);
            break;
        case 'slide':
            catchClick(.003, .52, 1402);
            friction(.009,.729,.824,251,1.27,.26);
            friction(.081,.597,.371,1221,.92,.21);
            for (let k=0;k<9;k++) {
                const t=.049+k*.065+r(-.011,.012);
                knock(t,r(.094,.22),r(142,211));
                grit(t,.043,7,r(.091,.33),r(451,1850));
            }
            knock(.622,.48,148);
            ring(.636,710,.036,.123);
            break;
        case 'switch':
            catchClick(.001,1,2586);
            catchClick(.019,.63,1461);
            knock(.024,.32,319);
            break;
        case 'sit':
            friction(.001,.371,.81,927,.51,.267);
            friction(.094,.416,1.14,327,.56,.18);
            knock(.146,.671,107);
            chirp(.217,.117,267,183,.107,71,5);
            break;
        case 'ball': {
            const f=r(108,125);
            // Deforming ball shell, brief high-frequency contact, rebound body.
            ring(.001,f,.056,1,64);
            ring(.001,f*1.92,.027,.47,51);
            ring(.004,f*3.87,.023,.102);
            friction(.001,.054,1.62,1291,.63);
            friction(.003,.126,.866,432,.91,.12);
            ring(.014,61,.049,.43,12);
            break;
        }
        case 'kick':
            knock(.001,.67,79);
            ring(.004,141,.039,.72,73);
            friction(.002,.123,1.77,728,.59);
            friction(.027,.238,.47,1861,.57,.174);
            grit(.012,.084,9,.42,2811);
            break;
        case 'swish':
            // Sliding cord against the ball, followed by individual net snaps.
            friction(.001,.309,1.47,2130,.69,.30);
            friction(.018,.383,.88,776,.58,.257);
            grit(.085,.18,25,1.23,3197);
            break;
        case 'book':
            friction(.003,.172,.92,2148,.69,.219);
            knock(.058,.62,179);
            friction(.058,.092,1.35,793,.77);
            friction(.116,.242,.53,3808,.78,.336);
            grit(.12,.109,8,.33,2679);
            break;
        case 'chair':
            knock(.001,.61,114);
            friction(.024,.453,.974,514,.75,.187);
            friction(.03,.431,.337,1230,1.87,.171);
            grit(.026,.307,19,.48,658);
            chirp(.073,.21,417,308,.067,104,18);
            knock(.369,.55,158);
            knock(.405,.37,124);
            break;
        case 'jump':
            shoe(0,.69,'rubber');
            friction(.044,.253,.83,1211,.61,.385);
            break;
        case 'land':
            shoe(0,1,'stone');
            knock(.033,.75,73);
            friction(.038,.238,.55,1144,.51,.134);
            break;
        case 'cradle':
            // Very short, inharmonic contact of two polished steel spheres.
            friction(.001,.013,1.8,4697,1.29,.042);
            ring(.001,2568,.011,.85,113,.00024);
            ring(.001,4123,.007,.49,217,.00021);
            ring(.001,6847,.004,.21,124,.0002);
            ring(.003,775,.016,.121);
            break;
        case 'bell':
            // A bicycle thumb lever and two strikes of the same metal shell.
            catchClick(0,.42,1937);
            for (const [t,a] of [[.009,1],[.049,.36],[.091,.69],[.137,.49]]) {
                friction(t,.024,.93*a,2838);
                ring(t,1412,.197,.51*a);
                ring(t,1423,.204,.32*a);
                ring(t,3288,.106,.42*a);
                ring(t,3311,.117,.28*a);
                ring(t,4912,.081,.23*a);
                ring(t,6872,.04,.102*a);
            }
            break;
        case 'pickup':
            friction(.001,.152,1.26,792,.75,.204);
            grit(.022,.078,7,.453,2153);
            knock(.027,.376,163);
            break;
        case 'bike':
            friction(.003,.29,.67,766,.66,.08);
            knock(.034,.63,141);
            catchClick(.078,.58,2317);
            ring(.093,612,.052,.35);
            for (let k=0;k<6;k++) catchClick(.191+.034*k,r(.08,.26),r(1415,1891));
            break;
        case 'pedal':
            for (let k=0;k<4;k++) {
                const t=.008+k*.021+r(0,.004);
                friction(t,.017,r(.38,.984),r(1310,3383),1.5);
                ring(t,1788,.007,.144);
            }
            friction(.012,.079,.728,589,2.61);
            break;
        case 'throw':
            friction(.002,.302,1.05,473,.48,.43);
            friction(.057,.217,.92,1620,.61,.393);
            break;
        case 'bird': {
            let t=.003;
            for (let n=0, count=Math.floor(r(1.1,3.8));n<count;n++) {
                const d=r(.093,.194), f=r(1925,3258), b=r(1756,2977);
                chirp(t,d,f,b,r(.42,.73),r(313,1130),r(16,53));
                chirp(t,d,f*2,b*2,.055,r(508,1581));
                t+=d+r(.043,.159);
            }
            break;
        }
        case 'cricket':
            for (let k=0;k<7;k++) {
                const t=k*.063;
                friction(t,.041,.366,4121,12,.236);
                chirp(t,.036,3984,4095,.174,37,13);
            }
            break;
        case 'drop':
            friction(.001,.071,1.19,r(2151,5136),.69);
            bubble(.003,.37,r(422,1830));
            break;
        case 'drip':
            for (let i=0;i<6;i++) bubble(r(.006,.176),r(.228,.712),r(697,2426));
            friction(.009,.28,.76,1314,.62,.141);
            break;
        case 'leaves':
            friction(.001,1.42,.621,1162,.69,.313);
            for(let k=0;k<11;k++) grit(r(.042,1.221),.241,14,r(.147,.87),r(983,3912));
            break;
    }
    let high = .0001;
    for (let i = 0; i < n; i++) {
        // Smooth the start and the end even for a truncated late impulse.
        out[i] *= Math.min(1, i/9, (n-i-1)/154);
        high = Math.max(high, Math.abs(out[i]));
    }
    for (let i = 0; i < n; i++) out[i] *= peak / high;
    return buf;
}


// The same stochastic excitation can be read at unrelated rates and offsets.
// Each layer is coloured and modulated separately by the environment.
function airBuffer(ctx) {
    const b = ctx.createBuffer(2, Math.round(SR*7.361), SR);
    const rng = randomStream(389577);
    for (let c=0; c<2; c++) {
        const a = b.getChannelData(c);
        for (let i=0;i<a.length;i++) a[i]=2*rng()-1;
    }
    return b;
}
// Independent fine impacts on paving. The broad rain bed carries through the
// windows, while these small high-frequency transients vanish more quickly.
function rainTexture(ctx) {
    const b=ctx.createBuffer(2,Math.round(SR*6.741),SR), rng=randomStream(529531);
    for (let c=0;c<2;c++) {
        const a=b.getChannelData(c);
        for (let j=0;j<1230;j++) {
            let k=Math.floor(rng()*a.length);
            const f=719+(rng()**2)*4088, tone=TAU*f/SR, decay=.0026+rng()*.009;
            const fall=Math.exp(-1/(SR*decay));
            let e=.041+.257*(rng()**4);
            for (let i=0;i<decay*SR*5;i++) {
                const body=.318*Math.sin(i*tone);
                a[k]+=e*(body+rng()*2-1)*Math.min(1,i/11);
                e*=fall;
                if (++k===a.length) k=0;
            }
        }
    }
    return b;
}
function roomImpulse(ctx) {
    const sr = ctx.sampleRate;
    const b = ctx.createBuffer(2, Math.ceil(.674*sr), sr);
    const rng = randomStream(314039);
    for (let c=0; c<2; c++) {
        const a = b.getChannelData(c);
        // Initial wall, floor and ceiling reflections, then a short diffuse tail.
        for (const [arrival, amp] of [[.011,.56],[.019,-.403],[.027,.31],[.042,.24],[.071,-.195]]) {
            a[Math.round((arrival + .002*rng())*sr)] = amp;
        }
        let y = 0;
        for (let i=Math.floor(.026*sr);i<a.length;i++) {
            const t=i/sr-.026;
            y = .76*y + .24*(2*rng()-1);
            a[i] += y * .048 * Math.sqrt(48000/sr) * Math.min(1,60*t) * Math.exp(-10.3*t);
        }
        let power = .00001;
        for (const s of a) power+=s*s;
        const k = .88 / Math.sqrt(power);
        for (let i=0;i<a.length;i++) a[i]*=k;
    }
    return b;
}

const rideSurface = {stone: 605, grass: 1327, rubber: 355, wood: 488};

export class Acoustics {
    constructor() {
        this.enabled = false;
        this.ctx = null;
        this.eye = pos(0,0,1.62);
        this.front = pos(0,1,0);
        this.rx=1; this.ry=0;
        this.voices=new Set();
        this.cache=new Map();
        this.last=new Map();
        this.steps=0; this.left=false;
        this.elapsed=0; this.sinceMix=1;
        this.birdAt=rand(4,9); this.breezeAt=rand(1,6);
        this.dropAt=0; this.dripAt=.55; this.pedalAt=0;
        this.indoor=0; this.pace=0;
    }
    _init(ctx) {
        const gain = (value=0) => {
            const g=ctx.createGain();
            g.gain.value=value;
            return g;
        };
        const filter = (f,q=.71,type='bandpass') => {
            const b=ctx.createBiquadFilter();
            b.type=type; b.frequency.value=f; b.Q.value=q;
            return b;
        };
        const master=this.master=gain();
        const limit=ctx.createDynamicsCompressor();
        limit.threshold.value=-7;
        limit.knee.value=7;
        limit.ratio.value=5;
        limit.attack.value=.003;
        limit.release.value=.16;
        const high=filter(34,.67,'highpass');
        high.connect(limit); limit.connect(master); master.connect(ctx.destination);
        this.bus=gain(1);
        this.bus.connect(high);
        const wet=this.wet=gain();
        const refl=ctx.createConvolver();
        refl.normalize=false;
        refl.buffer=roomImpulse(ctx);
        const diffuse=filter(4420,.38,'lowpass');
        this.bus.connect(refl); refl.connect(diffuse); diffuse.connect(wet); wet.connect(high);
        const outside=this.outside=filter(9000,.43,'lowpass');
        outside.connect(high);
        const air=airBuffer(ctx);
        const start=ctx.currentTime;
        const layer=(f,q,rate,offset,stereo=true,output=outside,excitation=air) => {
            const src=ctx.createBufferSource();
            src.buffer=excitation; src.loop=true; src.playbackRate.value=rate;
            const band=filter(f,q), level=gain();
            src.connect(band); band.connect(level);
            let pan=null;
            if (!stereo) {
                level.channelCountMode='explicit'; level.channelCount=1;
                pan=ctx.createStereoPanner();
                level.connect(pan); pan.connect(output);
            } else level.connect(output);
            src.start(start,offset);
            return {src,level:level.gain,filter:band.frequency,pan:pan?.pan};
        };
        this.beds={};
        this.interiorBus=high;
        this.air = layer(163,.729,.71,0);
        this.canopy = layer(1517,.813,.93,3.227);
        this.rain = layer(2973,.582,1.013,.977);
        this.rainGrains=layer(2428,.542,.941,.553,true,outside,rainTexture(ctx));
        this.downpour = layer(397,.574,.816,1.53);
        this.vents = layer(149,1.62,.88,2.1,true,high);
        this.wheels = layer(633,.824,.94,1.127,true,high);
        this.spray = [
            layer(693,.79,.827,4.05,false),
            layer(1567,.613,.944,5.41,false),
            layer(2716,.713,1.097,.24,false)
        ];
    }
    async enable() {
        const Context=globalThis.AudioContext || globalThis.webkitAudioContext;
        if (!Context) return false;
        clearTimeout(this.pauseTimer);
        try {
            if (!this.ctx || this.ctx.state==='closed') {
                const ctx = new Context({latencyHint:'interactive'});
                this._init(ctx);
                this.ctx=ctx;
            }
            const ctx=this.ctx;
            const ready=ctx.resume();
            this.enabled=true;
            this.sinceMix=1;
            this.steps=0;
            this.last.clear();
            this.master.gain.setTargetAtTime(.72,ctx.currentTime,.033);
            await ready;
            return this.enabled && ctx.state==='running';
        } catch {
            this.enabled=false;
            return false;
        }
    }
    disable() {
        this.enabled=false;
        const ctx=this.ctx;
        if (!ctx || ctx.state==='closed') return;
        this.master.gain.setTargetAtTime(0,ctx.currentTime,.009);
        for (const v of this.voices) v.source.stop(ctx.currentTime+.058);
        clearTimeout(this.pauseTimer);
        this.pauseTimer=setTimeout(()=>{
            if (!this.enabled && ctx.state==='running') ctx.suspend().catch(()=>{});
        },126);
    }
    _sample(kind) {
        let bank=this.cache.get(kind);
        if (!bank) {
            bank={data:[],index:0};
            this.cache.set(kind,bank);
        }
        const variations=kind==='cradle' || kind==='switch' || kind==='bell' ? 2 : 5;
        let index=bank.index;
        if (index>=bank.data.length) {
            bank.data[index]=makeHit(this.ctx,kind,Math.floor(Math.random()*0x100000000));
        }
        bank.index = bank.data.length < variations
            ? bank.data.length
            : (index+1+Math.floor(Math.random()*(variations-1)))%variations;
        return bank.data[index];
    }
    _locate(location,radius) {
        const x=location.x-this.eye.x, y=location.y-this.eye.y, z=location.z-this.eye.z;
        const d=Math.hypot(x,y,z);
        if (!(d<radius)) return null;
        const front=(x*this.front.x+y*this.front.y+z*this.front.z) / (d+.15);
        const rear=Math.max(0,-front);
        const pan=clamp(.91*(x*this.rx+y*this.ry)/Math.sqrt(d*d+.17),-.91,.91);
        const atten=(1-(d/radius)**2)**2 / (1+Math.max(0,d-1.45)*.253);
        const cutoff=(15400-8780*rear)/(1+d*.053);
        return {d,pan,level:atten*(1-.144*rear),cutoff};
    }
    _position(v,t,instant=false) {
        const p=this._locate(v.p,v.radius);
        const set=(param,value)=>{
            if (instant) param.value=value;
            else param.setTargetAtTime(value,t,.026);
        };
        set(v.gain.gain,p ? p.level*v.volume : 0);
        if (p) {
            set(v.pan.pan,p.pan);
            set(v.filter.frequency,Math.min(this.ctx.sampleRate*.463,p.cutoff));
        }
    }
    one(kind, location, gain=1) {
        if (!this.enabled || !this.ctx || !Array.isArray(kindInfo[kind]) || !(gain>0)) return false;
        const ctx=this.ctx, t=ctx.currentTime;
        const [, ,radius,hold]=kindInfo[kind];
        const e=location ? this._locate(location,radius) : null;
        if (location && (!e || e.level*gain<.007)) return false;
        if (t-(this.last.get(kind) ?? -99)<hold || this.voices.size>=28) return false;
        this.last.set(kind,t);
        if (kind==='land' || kind==='jump') this.steps=0;
        const source=ctx.createBufferSource(), level=ctx.createGain();
        source.buffer=this._sample(kind);
        const precise=kind==='cradle' || kind==='bell';
        const stride=rideSurface[kind] || kind==='splash';
        source.playbackRate.value=precise ? rand(.995,1.005) : stride ? rand(.931,1.077)+this.pace : rand(.95,1.052);
        source.connect(level);
        const volume=clamp(gain,0,1.78)*rand(.911,1.016);
        const v={source,volume,gain:level,radius};
        if (location) {
            // Snapshot the impact point: callers often reuse a scratch Vector3.
            v.p=pos(location.x,location.y,location.z);
            v.filter=ctx.createBiquadFilter();
            v.filter.type='lowpass';
            v.filter.Q.value=.4;
            v.pan=ctx.createStereoPanner();
            level.connect(v.filter); v.filter.connect(v.pan); v.pan.connect(this.bus);
            this._position(v,t,true);
        } else {
            level.gain.value=volume;
            level.connect(this.bus);
        }
        this.voices.add(v);
        source.onended=()=>{
            this.voices.delete(v);
            source.disconnect();
            level.disconnect();
            v.filter?.disconnect();
            v.pan?.disconnect();
        };
        source.start(t+.001+(e ? e.d/343 : 0));
        return true;
    }


    // Decode a bed only when it can actually be heard. The scene does not
    // need a network, a media server or permission to read neighbouring files.
    _bed(id,gain,pan=0,cutoff=14000) {
        const t=this.ctx.currentTime;
        let b=this.beds[id];
        if(!b && gain>.003) {
            const asset=document.getElementById('asset-bed-'+id+'.mp3');
            b=this.beds[id]={};
            if(!asset)return;
            const ctx=this.ctx, src=ctx.createBufferSource(), level=ctx.createGain();
            const filter=ctx.createBiquadFilter(),panner=ctx.createStereoPanner();
            filter.type='lowpass';filter.frequency.value=cutoff;
            panner.pan.value=pan;
            src.loop=true;level.gain.value=0;
            src.connect(filter);filter.connect(level);level.connect(panner);
            panner.connect(id==='room'?this.interiorBus:this.outside);
            b.gain=level.gain;b.tone=filter.frequency;b.pan=panner.pan;
            const code=asset.textContent.trim();asset.remove();
            const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(code):Uint8Array.from(atob(code),s=>s.charCodeAt(0));
            ctx.decodeAudioData(bytes.buffer).then(decoded=>{
                if(this.ctx!==ctx||ctx.state==='closed')return;
                src.buffer=decoded;
                src.start(ctx.currentTime,(id==='wet'?.1:Math.random()*decoded.duration*.414));
                b.source=src;
            }).catch(()=>{b.failed=true;});
        }
        if(!b?.gain)return;
        const v=gain<.0001?0:gain;
        if(!b.last||Math.abs(v-b.last[0])>.00025||(v===0&&b.last[0]!==0)||Math.abs(pan-b.last[1])>.009||Math.abs(cutoff-b.last[2])>70) {
            b.gain.setTargetAtTime(v,t,id==='wet'?.138:.406);
            b.pan.setTargetAtTime(pan,t,.065);
            b.tone.setTargetAtTime(cutoff,t,.202);
            b.last=[v,pan,cutoff];
        }
    }
    _environment(s,speed) {
        const t=this.ctx.currentTime, i=this.indoor, u=this.elapsed;
        const low=clamp((this.eye.z-10)/48), outside=(1-.89*i)*(1-.82*low);
        const water=s.rain??(s.mode==='rain'?10:0),wet=water>0;
        const drizzle=Math.min(1.75,Math.pow(water*.1,.373)),snow=s.snow||0;
        const breeze=Math.min(3.31,.11+.83*Math.pow((s.wind??2)*.5,.615));
        const riding=s.riding && !s.fly && s.grounded;
        const gust=.776 + .135*Math.sin(u*.631)+.108*Math.sin(1.021*u+.8)+.071*Math.cos(u*.157);
        const shift=(p,v,time=.216)=>p.setTargetAtTime(v,t,time);
        const airSpeed=Math.min(1,speed*.103);
        const pool=s.water?this._locate(spray[1],29):null;
        const twilight=s.mode==='blue'?1:s.mode==='gold'?.38:0;
        this._bed('air',outside*(1-twilight)*(wet?.004:.119)*(.92+.11*gust)*(.41+.59*Math.min(breeze,1))*(1-.46*snow),0,14300-5600*low);
        this._bed('dusk',outside*twilight*.115);
        this._bed('room',i*.050);
        this._bed('rain',wet?.307*drizzle*(1-.66*i)*(1-.56*low):0);
        this._bed('wet',pool?pool.level*.421*(1-.943*i):0,pool?.pan||0,pool?.cutoff||10600);
        shift(this.wet.gain,.014+.249*i,.18);
        shift(this.outside.frequency,Math.min(this.ctx.sampleRate*.44,14300*Math.exp(-2.35*i)),.116);
        shift(this.air.level,(wet ? .061 : .034)*(gust*breeze+.37*airSpeed)*(1-.82*i));
        shift(this.air.filter,97+131*gust*breeze+airSpeed*84,.514);
        shift(this.canopy.level,.0068*gust*gust*outside*breeze*(s.mode==='blue' ? .72 : 1));
        shift(this.canopy.filter,1031+638*gust*breeze,.47);
        shift(this.rain.level,wet ? .022*drizzle*outside : 0,.42);
        shift(this.rainGrains.level,wet ? .126*drizzle*outside : 0,.35);
        shift(this.downpour.level,wet ? .047*drizzle*drizzle*(1-.668*i)*(1-.86*low) : 0,.52);
        shift(this.vents.level,.027*i+.003,.264);
        shift(this.wheels.level,riding ? .049*clamp(speed/6)**.774 : 0,.069);
        shift(this.wheels.filter,(rideSurface[s.surface]||605)*(.70+.51*airSpeed),.168);
        shift(this.wheels.src.playbackRate,.43+airSpeed*.85,.111);
        for (let j=0;j<this.spray.length;j++) {
            const e=s.water ? this._locate(spray[j],40) : null;
            const lane=this.spray[j];
            const amount=[.060,.052,.033][j]*(1+.14*Math.sin(u*1.14+j*2.381));
            shift(lane.level,e ? e.level*amount*.803*(1-.857*i) : 0,.113);
            if (e) shift(lane.pan,e.pan,.047);
        }
        for (const v of this.voices) if (v.p) this._position(v,t);
    }
    update(dt,state) {
        if (!state) return;
        const eye=state.eye, f=state.forward;
        if (eye) {
            this.eye.x=eye.x; this.eye.y=eye.y; this.eye.z=eye.z;
        }
        if (f) {
            const n=Math.hypot(f.x,f.y);
            const len=Math.hypot(n,f.z)||1;
            this.front.x=f.x/len; this.front.y=f.y/len; this.front.z=f.z/len;
            if (n>1e-5) { this.rx=f.y/n; this.ry=-f.x/n; }
        }
        this.indoor=clamp(state.indoors||0)*(1-.68*clamp(state.aperture||0));
        if (!this.enabled || !this.ctx || this.ctx.state!=='running') return;
        const step=clamp(dt||0,0,.2), speed=clamp(state.speed||0,0,40);
        this.pace=.117*clamp((speed-1.7)/3.9);
        this.elapsed+=step;
        this.sinceMix+=step;
        const t=this.elapsed;
        if (this.sinceMix>=1/27) {
            this._environment(state,speed);
            this.sinceMix=0;
        }
        const loc=this.eye, interior=this.indoor;
        const atHeight=clamp((loc.z-10)/30);
        const open=(1-interior)*(1-atHeight);
        const wet=state.mode==='rain';
        const around=(r,z)=>{
            const a=rand(0,TAU);
            return pos(loc.x+Math.cos(a)*r,loc.y+Math.sin(a)*r,loc.z+z);
        };
        if (state.grounded && !state.fly && speed>.18) {
            if (state.riding) {
                this.steps=0;
                if (speed>.6 && t>=this.pedalAt) {
                    this.one('pedal',pos(loc.x+.19*this.rx,loc.y+.19*this.ry,loc.z-1.12),clamp(speed/6,.27,.76));
                    this.pedalAt=t+clamp(1.865/speed,.227,.849)*rand(.91,1.139);
                }
            } else {
                // Integrate distance, with longer strides at the start of a run.
                this.steps+=Math.min(3.47,speed/(.469+.189*speed))*step;
                if (this.steps>=1) {
                    this.steps%=1;
                    this.left=!this.left;
                    const side=this.left ? -.19 : .19;
                    const foot=pos(loc.x+side*this.rx,loc.y+side*this.ry,loc.z-1.509);
                    const wading=state.water && Math.abs(foot.x)<3.043 && Math.abs(foot.y-12.76)<2.226 && Math.abs(foot.z)<.45;
                    const surface=wading ? 'splash' : rideSurface[state.surface] ? state.surface : 'stone';
                    const amount=clamp(.341+.138*speed,.29,1.079);
                    this.one(surface,foot,amount);
                    if (wet && !wading && open>.43 && surface!=='grass') this.one('splash',foot,amount*.27);
                }
            }
        } else {
            this.steps=state.grounded && !state.fly ? .579 : 0;
        }
        if (open>.23 && t>=this.birdAt && !wet) {
            const evening=state.mode==='blue' || (state.mode==='gold' && Math.random()<.372);
            const radius=evening ? rand(4.2,12.5) : rand(6.1,16.9);
            this.one(evening?'cricket':'bird',around(radius,evening ? -1.12 : rand(1.5,6.6)),open*rand(.33,.61));
            this.birdAt=t+(evening ? rand(4.5,13.7) : rand(9.4,24.3));
        }
        if (open>.20 && t>=this.breezeAt) {
            this.one('leaves',around(rand(4.1,11),rand(.6,3.3)),open*(wet ? .38 : .69));
            this.breezeAt=t+rand(3.8,13.8);
        }
        if (wet && open>.12 && t>=this.dropAt) {
            this.one('drop',around(rand(.96,4.42),rand(-1.424,.22)),open*rand(.26,.686));
            this.dropAt=t+rand(.073,.318);
        }
        if (state.water && Math.abs(loc.x)<11 && Math.abs(loc.y-12.76)<11 && loc.z<9 && t>=this.dripAt) {
            this.one('drip',pos(rand(-1.63,1.63),rand(11.62,13.904),.137),(.99-.865*interior)*rand(.632,1.041));
            this.dripAt=t+rand(.109,.381);
        }
    }
}

