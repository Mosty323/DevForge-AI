import {Plugin,ItemView,TFile,Notice,addIcon} from 'obsidian';
import {createPanel} from './panel.js';
const VIEW='devforge-graph';
class ForgeView extends ItemView {
  constructor(leaf,plugin){super(leaf);this.plugin=plugin;}
  getViewType(){return VIEW;}
  getDisplayText(){return 'DevForge Graph';}
  getIcon(){return 'devforge-anvil';}
  async onOpen(){
    this.contentEl.empty();this.contentEl.addClass('ef-obsidian-view');
    this.panel=createPanel(this.contentEl,()=>({files:this.app.vault.getMarkdownFiles(),resolved:this.app.metadataCache.resolvedLinks}),
      async n=>{const f=this.app.vault.getAbstractFileByPath(n.id);if(f instanceof TFile){try{await this.app.workspace.getLeaf('split').openFile(f,{active:true});}catch{new Notice('DevForge Graph: note could not be opened');}}},
      this.plugin.settings,s=>{this.plugin.settings={quality:s.quality,motion:s.motion};void this.plugin.saveData(this.plugin.settings);});
    const update=()=>this.panel?.refresh();
    this.registerEvent(this.app.vault.on('create',update));this.registerEvent(this.app.vault.on('delete',update));this.registerEvent(this.app.vault.on('rename',update));this.registerEvent(this.app.metadataCache.on('resolved',update));
  }
  async onClose(){this.panel?.destroy();this.panel=null;}
}
export default class DevForgeGraph extends Plugin{
  async onload(){addIcon('devforge-anvil','<path fill="currentColor" stroke="none" d="M5 8h46l5 8h39L79 33 60 39 52 54 65 72h13v17H19V72h14l10-17-10-15L10 32Z"/>');const data=await this.loadData();this.settings={quality:'balanced',motion:false,...data};this.registerView(VIEW,leaf=>new ForgeView(leaf,this));const ribbon=this.addRibbonIcon('devforge-anvil','Open DevForge Graph',()=>this.activate());ribbon.addClass('devforge-graph-ribbon');this.addCommand({id:'open-devforge-graph',name:'Open graph',callback:()=>this.activate()});}
  async activate(){let leaf=this.app.workspace.getLeavesOfType(VIEW)[0];if(!leaf){leaf=this.app.workspace.getLeaf('tab');await leaf.setViewState({type:VIEW,active:true});}await this.app.workspace.revealLeaf(leaf);}
  onunload(){for(const leaf of this.app.workspace.getLeavesOfType(VIEW)){leaf.detach();}}
}
