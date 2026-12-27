// The same click recipe as the video script: a few ringing tones + a tiny bit of noise.
let ac,on=true;export const setSound=v=>on=v;export const wake=()=>{ac??=new (window.AudioContext||window.webkitAudioContext)();ac.state==='suspended'&&ac.resume()}
function hit(t,g,v,tones,ac){const sr=ac.sampleRate,n=.18*sr|0,b=ac.createBuffer(1,n,sr),d=b.getChannelData(0);for(let i=0;i<n;i++){const s=i/sr;let x=(Math.random()*2-1)*Math.exp(-s*420)*.8;for(const[f,a,k,p]of tones)x+=a*Math.sin(6.2832*f*v*s+p)*Math.exp(-s*k);d[i]=x*g}const q=ac.createBufferSource();q.buffer=b;q.connect(ac.destination);q.start(t)}
const C=[[1850,.5,95,0],[3120,.38,140,1],[640,.55,60,.4],[5200,.16,220,2]],TH=[[150,.7,45,0],[310,.25,70,1]]
export function play(kind){if(on&&ac)at(ac,ac.currentTime,kind)}
// the clicks of the whole video, made in one go
export async function clicksAt(list,sec){const o=new OfflineAudioContext(2,Math.ceil(sec*48000),48000);for(const c of list)at(o,c.t,c.sound);return o.startRendering()}
function at(ac,t,kind){if(kind==='small')hit(t,.34,1,C,ac);if(kind==='big')[0,.022,.05,.075].forEach((d,i)=>hit(t+d,.3,[1,1.07,.94,1.03][i],C,ac));if(kind==='plug'){hit(t,.3,.62,C,ac);hit(t,.25,1,TH,ac)}if(kind==='bump')hit(t,.22,1,TH,ac)}
