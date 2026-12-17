// Pure graph selection/layout functions. No Obsidian or WebGL dependencies.
export const QUALITY = {
  fast: { maxNodes:1200, maxLinks:3200, pixelRatio:1, glow:false, antialias:false },
  balanced: { maxNodes:3000, maxLinks:8500, pixelRatio:1.35, glow:true, antialias:false },
  high: { maxNodes:6000, maxLinks:16000, pixelRatio:1.75, glow:true, antialias:true }
};
export const PALETTE = ['#e9a15d','#67b8b2','#8a78d4','#c8ae69','#d57765','#8ca8c6','#aab878','#bd75a7'];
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
export function layoutGraph(graph){
  const buckets=new Map();
  for(let i=0;i<graph.nodes.length;i++){const f=graph.nodes[i].folder;if(!buckets.has(f))buckets.set(f,[]);buckets.get(f).push(i);}
  const groups=[...buckets.entries()].sort((a,b)=>b[1].length-a[1].length||a[0].localeCompare(b[0]));
  const radiusBoost=Math.max(0,Math.sqrt(groups.length)-2)*13;
  let maxRadius=45;
  const clusters=[];
  groups.forEach(([name,ids],gi)=>{
    const ratio=groups.length>1?gi/groups.length:0;
    const angle=ratio*Math.PI*2+Math.PI*.16;
    const r=48+radiusBoost+(gi%3)*7;
    const center=[Math.cos(angle)*r,(gi%3-1)*11,Math.sin(angle)*r];
    const color=PALETTE[hash(name)%PALETTE.length];
    const spread=Math.max(7,Math.cbrt(ids.length)*3.2);
    clusters.push({name,center,color,count:ids.length,spread});
    ids.sort((a,b)=>hash(graph.nodes[a].id)-hash(graph.nodes[b].id));
    ids.forEach((idx,j)=>{
      const n=graph.nodes[idx], u=(j+.5)/ids.length, t=j*2.39996323+(hash(name)%100)/100;
      const y=1-2*u, rr=Math.sqrt(Math.max(0,1-y*y));
      const dist=spread*(.43+.57*Math.cbrt(u));
      n.position=[center[0]+Math.cos(t)*rr*dist,center[1]+y*dist*.8,center[2]+Math.sin(t)*rr*dist];
      n.color=color;n.scale=Math.min(2.2,.9+Math.log2(1+n.degree)*.25);
      maxRadius=Math.max(maxRadius,Math.hypot(...n.position)+5);
    });
  });
  return {clusters,maxRadius};
}
