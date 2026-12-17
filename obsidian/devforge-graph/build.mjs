import { build } from 'esbuild';
await build({ entryPoints:['src/main.js'], outfile:'main.js', bundle:true, external:['obsidian','electron'], format:'cjs', platform:'browser', target:'es2020', treeShaking:true, minify:true, legalComments:'linked', logLevel:'info' });
await build({ entryPoints:['src/demo.js'], outfile:'demo/demo.js', bundle:true, format:'iife', platform:'browser', target:'es2020', minify:true, legalComments:'linked' });
