import test from 'node:test';
import assert from 'node:assert/strict';
import {collectGraph,layoutGraph,QUALITY} from '../src/graph.js';
function data(n){const files=[],resolved={};for(let i=0;i<n;i++){const path='Folder '+(i%12)+'/Note '+i+'.md';files.push({path,basename:'Note '+i});resolved[path]={};}for(let i=0;i<n;i++){for(let j of [1,8,19,32]){resolved[files[i].path][files[(i+j)%n].path]=1;}}return {files,resolved}}
test('deduplicates undirected links and removes self links',()=>{const {files,resolved}=data(2);resolved[files[0].path][files[0].path]=1;const g=collectGraph(files,resolved);assert.equal(g.links.length,1);assert.deepEqual(g.nodes.map(n=>n.degree),[1,1]);});
test('filters by search and folder',()=>{const {files,resolved}=data(100);const g=collectGraph(files,resolved,{folder:'Folder 1',search:'Note 1'});assert.ok(g.nodes.length);assert.ok(g.nodes.every(n=>n.folder==='Folder 1'&&n.label.includes('Note 1')));});
test('bounded large graph layout',()=>{const {files,resolved}=data(25000);for(const quality of Object.keys(QUALITY)){const start=performance.now();const graph=collectGraph(files,resolved,{quality});const layout=layoutGraph(graph);assert.equal(graph.nodes.length,QUALITY[quality].maxNodes);assert.ok(graph.links.length<=QUALITY[quality].maxLinks);assert.ok(graph.nodes.every(n=>n.position.every(Number.isFinite)));assert.ok(layout.maxRadius>0);console.log(quality,graph.nodes.length,graph.links.length,Math.round(performance.now()-start)+'ms');}});
test('deterministic positions',()=>{const {files,resolved}=data(60),a=collectGraph(files,resolved),b=collectGraph(files,resolved);layoutGraph(a);layoutGraph(b);assert.deepEqual(a.nodes,b.nodes);});
test('many-folder layouts stay bounded and fit portrait and landscape cameras',async()=>{
  const {frameGraph}=await import('../src/graph.js');
  const files=Array.from({length:6000},(_,i)=>({path:'Folder '+i+'/Note.md',basename:'Note'}));
  const graph=collectGraph(files,{}, {quality:'high'}), layout=layoutGraph(graph);
  assert.ok(layout.maxRadius<300, 'Folder count must not stretch the scene beyond a usable scale');
  for(const aspect of [.4,1,2.4]){
    const frame=frameGraph(layout.maxRadius,aspect);
    const half=Math.min(21*Math.PI/180,Math.atan(Math.tan(21*Math.PI/180)*aspect));
    assert.ok(frame.distance*Math.sin(half)>layout.maxRadius, 'Every node must fit in the viewport');
    assert.ok(frame.far>frame.distance+layout.maxRadius, 'Far plane must include the complete graph');
  }
});
