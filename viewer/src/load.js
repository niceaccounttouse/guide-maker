export const bytes=s=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a}
export const gunzip=async s=>new Uint8Array(await new Response(new Blob([bytes(s)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
export const bitmap=(s,o={})=>createImageBitmap(new Blob([bytes(s)],{type:'image/webp'}),{colorSpaceConversion:'none',premultiplyAlpha:'none',...o})
export async function layers(list,size,tick){const out=new Uint8Array(size*size*4*list.length),c=document.createElement('canvas');c.width=c.height=size;const g=c.getContext('2d',{willReadFrequently:true});
  for(let i=0;i<list.length;i++){const b=await bitmap(list[i]);g.drawImage(b,0,0,size,size);b.close();out.set(g.getImageData(0,0,size,size).data,i*size*size*4);tick&&tick()}return out}
