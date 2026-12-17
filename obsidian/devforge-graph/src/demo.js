import {createPanel} from './panel.js';
const groups=['Projects','Decisions','Bugs','Knowledge','Sessions','Blueprints','Research'];
const files=[],resolved={};
for(let g=0;g<groups.length;g++)for(let i=0;i<19+g*3;i++){const basename=['Architecture','Material library','Build notes','Workflow','Performance','Testing','Design tokens','Prototype'][i%8]+' '+(i+1);const path=groups[g]+'/'+basename+'.md';files.push({path,basename});resolved[path]={};}
for(let i=0;i<files.length;i++){for(let j of [1,3,7,23]){const k=(i+j+(i%5)*7)%files.length;if(i!==k)resolved[files[i].path][files[k].path]=1;}}
createPanel(document.querySelector('#app'),()=>({files,resolved}),n=>{document.title='Opened: '+n.label});
