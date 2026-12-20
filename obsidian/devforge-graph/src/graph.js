// Pure graph selection/layout functions. No Obsidian or WebGL dependencies.
export const QUALITY = {
  fast: { maxNodes:1200, maxLinks:3200, pixelRatio:1, glow:false, antialias:false },
  balanced: { maxNodes:3000, maxLinks:8500, pixelRatio:1.35, glow:true, antialias:false },
  high: { maxNodes:6000, maxLinks:16000, pixelRatio:1.75, glow:true, antialias:true }
};
export const PALETTE = ['#8dbbff','#bb9aef','#78d6d3','#e6b7ed','#a9b5ed','#9cd9f1','#c4c6ff','#f0cba3'];
export function hash(str) {
  let h=2166136261;
  for(let i=0;i<str.length;i++){h^=str.charCodeAt(i);h=Math.imul(h,16777619)}
  return h>>>0;
}
export function folderOf(path){return path.includes('/')?path.split('/')[0]:'Unfiled';}
export function collectGraph(files, resolved, options={}){
  const q=QUALITY[options.quality]||QUALITY.balanced, search=(options.search||'').trim().toLowerCase(), folder=options.folder||'';
  const matches=files.filter(f=>(!folder||folderOf(f.path)===folder)&&(!search||f.path.toLowerCase().includes(search)));
  // Prioritize well-connected notes, then stable hash so a very large vault shows representative nodes.
  const degrees=new Map(),hashes=new Map();
  for(const f of matches){degrees.set(f.path,Object.keys(resolved[f.path]||{}).length);hashes.set(f.path,hash(f.path));}
  const selected=matches.slice().sort((a,b)=>degrees.get(b.path)-degrees.get(a.path)||hashes.get(a.path)-hashes.get(b.path)).slice(0,q.maxNodes);
  const nodes=selected.map(f=>({id:f.path,label:f.basename||f.path.split('/').pop().replace(/\.md$/i,''),folder:folderOf(f.path),degree:0,outgoing:degrees.get(f.path)}));
  const byId=new Map(nodes.map((n,i)=>[n.id,i])),seen=new Set(), links=[];
  outer: for(const n of nodes){
    const from=byId.get(n.id);
    for(const toId of Object.keys(resolved[n.id]||{})){
      const to=byId.get(toId);if(to===undefined||from===to)continue;
      const key=from<to?from+':'+to:to+':'+from;
      if(seen.has(key))continue;seen.add(key);
      nodes[from].degree++;nodes[to].degree++;links.push([from,to]);
      if(links.length>=q.maxLinks)break outer;
    }
  }
  return {nodes,links,total:files.length,matched:matches.length,limited:matches.length>nodes.length,linksLimited:links.length===q.maxLinks};
}
export function frameGraph(radius,aspect=1){
  const vertical=21*Math.PI/180;
  const horizontal=Math.atan(Math.tan(vertical)*Math.max(.1,aspect));
  const distance=Math.max(45,radius)*1.12/Math.sin(Math.min(vertical,horizontal));
  return {distance,far:Math.max(1800,distance+radius*3),maxDistance:distance*4};
}
export function layoutGraph(graph){
  const buckets=new Map();
  for(let i=0;i<graph.nodes.length;i++){const f=graph.nodes[i].folder;if(!buckets.has(f))buckets.set(f,[]);buckets.get(f).push(i);}
  const groups=[...buckets.entries()].sort((a,b)=>b[1].length-a[1].length||a[0].localeCompare(b[0]));
  const radiusBoost=Math.min(52,Math.max(0,Math.sqrt(groups.length)-2)*13);
  let maxRadius=45;
  const clusters=[];
  groups.forEach(([name,ids],gi)=>{
    const r=65+Math.min(85,groups.length*9)*gi/Math.max(1,groups.length-1)+radiusBoost;
    const tilt=(gi%2===0?1:-1)*(.18+gi*.055),offset=gi*.83;
    const project=(angle,radial,height)=>[Math.cos(angle)*radial,Math.sin(angle)*radial*Math.sin(tilt)+height,Math.sin(angle)*radial*Math.cos(tilt)];
    const center=project(offset,r,0),color=PALETTE[hash(name)%PALETTE.length];
    const spread=13;
    clusters.push({name,center,color,count:ids.length,spread});
    ids.sort((a,b)=>hash(graph.nodes[a].id)-hash(graph.nodes[b].id));
    ids.forEach((idx,j)=>{
      const n=graph.nodes[idx],h=hash(n.id),angle=offset+j*2.39996323;
      const radial=r+((h%1000)/1000-.5)*13;
      n.position=project(angle,radial,(((h>>>10)%1000)/1000-.5)*9);
      n.color=color;n.scale=Math.min(1.8,.72+Math.log2(1+n.degree)*.18);
      maxRadius=Math.max(maxRadius,Math.hypot(...n.position)+5);
    });
  });
  return {clusters,maxRadius};
}
