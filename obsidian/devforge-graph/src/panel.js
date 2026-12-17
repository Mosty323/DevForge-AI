import {ForgeEngine} from './engine.js';
import {collectGraph,folderOf,QUALITY} from './graph.js';
function el(doc,tag,cls,text){const x=doc.createElement(tag);if(cls)x.className=cls;if(text!==undefined)x.textContent=text;return x;}
function button(doc,label,cb){const b=el(doc,'button','ef-button',label);b.type='button';b.addEventListener('click',cb);return b;}
export function createPanel(container,provider,onOpen,initial={},onSettings=()=>{}){
  const doc=container.ownerDocument;let settings={quality:'balanced',motion:false,search:'',folder:'',...initial};if(!QUALITY[settings.quality])settings.quality='balanced';
  let timer=0,engine=null,destroyed=false;
  const root=el(doc,'div','ef-root');container.appendChild(root);
  const head=el(doc,'header','ef-head');root.append(head);
  const brand=el(doc,'div','ef-brand');const icon=el(doc,'span','ef-brand-icon');brand.append(icon);
  const title=el(doc,'div','ef-title');title.append(el(doc,'strong','', 'DevForge Graph'),el(doc,'span','','Constellation view'));brand.append(title);head.append(brand);
  const stats=el(doc,'div','ef-stats');head.append(stats);
  const anvil=button(doc,'',()=>engine?.reset());anvil.classList.add('ef-anvil-action');anvil.title='Amboss zentrieren';anvil.setAttribute('aria-label','Amboss zentrieren');anvil.innerHTML='<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M8 25h48v9h35L74 48l-20 5-6 15 13 13h12v10H25V81h12l9-15-9-17-20-9Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/></svg>';head.append(anvil);
  const toolbar=el(doc,'div','ef-toolbar');root.append(toolbar);
  const search=el(doc,'input','ef-search');search.type='search';search.placeholder='Find a note…';search.setAttribute('aria-label','Find a note');search.value=settings.search;toolbar.append(search);
  const folder=el(doc,'select','ef-select');folder.setAttribute('aria-label','Filter top-level folder');toolbar.append(folder);
  const quality=el(doc,'select','ef-select');quality.setAttribute('aria-label','Render quality');for(const [v,l] of [['fast','Fast'],['balanced','Balanced'],['high','High detail']]){const o=el(doc,'option','',l);o.value=v;quality.append(o);}quality.value=settings.quality;toolbar.append(quality);
  const motion=button(doc,'Orbit off',()=>{settings.motion=!settings.motion;if(engine)settings.motion=engine.setOrbit(settings.motion);syncMotion();onSettings(settings)});toolbar.append(motion);
  toolbar.append(button(doc,'Reset view',()=>engine?.reset()));
  const stage=el(doc,'div','ef-stage');root.append(stage);
  const info=el(doc,'div','ef-info');info.setAttribute('aria-live','polite');stage.append(info);
  const fallback=el(doc,'div','ef-fallback');fallback.hidden=true;stage.append(fallback);
  const legend=el(doc,'footer','ef-legend');root.append(legend);
  legend.append(el(doc,'span','ef-legend-item','✦ Stars = notes'),el(doc,'span','ef-legend-item','— Links = connections'),el(doc,'span','ef-hint','Drag · Zoom · Click a star to open'));
  function syncMotion(){motion.textContent=settings.motion?'Orbit on':'Orbit off';motion.setAttribute('aria-pressed',String(settings.motion));}
  function setupEngine(){try{engine=new ForgeEngine(stage,{quality:settings.quality,onOpen});settings.motion=engine.setOrbit(settings.motion);syncMotion()}catch(e){fallback.hidden=false;fallback.append(el(doc,'p','ef-error','3D acceleration unavailable. Notes are still accessible below.'));console.warn('DevForge Graph 3D unavailable',e);}}
  function refresh(fit=false){if(destroyed)return;const {files,resolved}=provider();const names=[...new Set(files.map(x=>folderOf(x.path)))].sort();const old=settings.folder;folder.replaceChildren();const all=el(doc,'option','','All folders');all.value='';folder.append(all);for(const n of names){const o=el(doc,'option','',n);o.value=n;folder.append(o);}settings.folder=names.includes(old)?old:'';folder.value=settings.folder;
    const graph=collectGraph(files,resolved,settings);stats.textContent=graph.nodes.length.toLocaleString()+' / '+graph.total.toLocaleString()+' notes  ·  '+graph.links.length.toLocaleString()+' links';
    info.textContent=graph.limited?'Large vault: showing '+graph.nodes.length.toLocaleString()+' of '+graph.matched.toLocaleString()+' matching notes. Search or filter to explore more.':graph.linksLimited?'Link limit active. Filter a folder to inspect more connections.':graph.nodes.length?'Click a star to open its note.':'No matching notes.';
    if(engine){engine.setQuality(settings.quality);engine.setGraph(graph,fit);}
    else{fallback.replaceChildren(el(doc,'p','ef-error','3D acceleration unavailable. Click a note below.'));for(const n of graph.nodes.slice(0,200)){fallback.append(button(doc,n.label+' · '+n.folder,()=>onOpen(n)));}}
  }
  function schedule(fit=false,delay=350){clearTimeout(timer);timer=setTimeout(()=>refresh(fit),delay);}
  search.addEventListener('input',()=>{settings.search=search.value;schedule(true,180);});
  folder.addEventListener('change',()=>{settings.folder=folder.value;schedule(true,0);});
  quality.addEventListener('change',()=>{settings.quality=quality.value;onSettings(settings);schedule(false,0);});
  setupEngine();refresh(true);
  return {refresh:()=>schedule(false,450),destroy(){destroyed=true;clearTimeout(timer);engine?.destroy();root.remove();}};
}
