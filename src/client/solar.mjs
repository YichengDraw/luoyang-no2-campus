// Model +Y has a true bearing of approximately 151.7 degrees, +X is to its right.
// Use a fixed on-site position, the China standard meridian and civil minutes.
// NOAA GML, General Solar Position Calculations, solareqns.PDF.
const {cos,sin,asin,atan2,PI,min,max,round}=Math;
const deg=PI/180,lat=34.55921*deg,lon=112.36548,axis=151.7;
function declination(date,t){
    const y=Number(date.slice(0,4)),from=Date.UTC(y,0,1);
    const year=Date.UTC(y+1,0,1)-from;
    const a=2*PI*(Date.parse(date+'T00:00:00Z')-from+(t-720)*60000)/year;
    const eq=229.18*(.000075+.001868*cos(a)-.032077*sin(a)-.014615*cos(2*a)-.040849*sin(2*a));
    const dec=.006918-.399912*cos(a)+.070257*sin(a)-.006758*cos(2*a)+.000907*sin(2*a)-.002697*cos(3*a)+.00148*sin(3*a);
    return [dec,eq+4*lon-480];
}
export function sunlight(date,t){
    const [d,tc]=declination(date,t),h=(t+tc-720)*deg*.25;
    const east=-cos(d)*sin(h);
    const north=cos(lat)*sin(d)-sin(lat)*cos(d)*cos(h);
    const alt=asin(sin(lat)*sin(d)+cos(lat)*cos(d)*cos(h))/deg;
    const bearing=(atan2(east,north)/deg+360)%360;
    return {bearing,elevation:alt,azimuth:axis+90-bearing};
}
export function dayBounds(date){
    const crossing=side=>{
        let t=720+side*360;
        for(let i=0;i<3;i++){
            const [d,tc]=declination(date,t);
            const cosH=(sin(-.833*deg)-sin(lat)*sin(d))/(cos(lat)*cos(d));
            t=720-tc+side*4*Math.acos(cosH)/deg;
        }
        return round(t);
    };
    return [crossing(-1),crossing(1)];
}
export function hhmm(t){return String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0')}
export function lightPreset(date,t){
    const {azimuth,elevation,bearing}=sunlight(date,t);
    const el=max(.04,elevation),cap=x=>min(1,max(0,x));
    const smooth=(a,b,x)=>{const k=cap((x-a)/(b-a));return k*k*(3-2*k)};
    const daylight=smooth(3,32,el),gain=smooth(-1.2,10,el);
    const tint=smooth(2,39,el);
    const high=smooth(14,39,el);
    const intensity=(.24+.76*gain)*(1.91-.35*tint);
    const color=[intensity,intensity*(.441+.529*tint),intensity*(.197+.716*tint)];
    const skyScale=.36+.8*smooth(-1,17,el);
    const mist=[.695-.113*high,.452+.26*high,.292+.577*high].map(v=>v*(.51+.49*gain));
    return {bearing,elevation:el,azimuth,sky:'day',color,skyScale,mist,
        daylight:.19+.46*gain+.29*daylight,lamp:.83*(1.-smooth(0,21,el)),
        ev:1.27-.20*daylight,haze:.00128-.0007*daylight,solarBlend:high};
}
