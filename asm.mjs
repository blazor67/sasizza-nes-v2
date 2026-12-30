// Optional WebAssembly build when native cc65 is unavailable.
import fs from 'node:fs'
import ca65 from './.work/node_modules/romdev-toolchain-cc65/wasm/ca65.js'
import ld65 from './.work/node_modules/romdev-toolchain-cc65/wasm/ld65.js'
const files = ['player.s','layout.inc','splits.bin','filters.bin','palette.bin','player.cfg']
const a=await ca65({noInitialRun:true})
const l=await ld65({noInitialRun:true})
for (let name of files){
  const bytes=fs.readFileSync(name==='player.s'||name==='player.cfg'?name:'.work/'+name)
  for(const tool of [a,l]) tool.FS.writeFile(name,bytes)
}
if (a.callMain(['-g','-o','code.o','-l','code.lst','player.s'])) process.exit(1)
l.FS.writeFile('code.o',a.FS.readFile('code.o'))
if (l.callMain(['-C','player.cfg','-o','code.bin','-Ln','code.lbl','code.o'])) process.exit(1)
for(let name of ['code.lbl','code.bin','code.lst'])fs.writeFileSync('.work/'+name,(name.endsWith('lst')?a:l).FS.readFile(name))
