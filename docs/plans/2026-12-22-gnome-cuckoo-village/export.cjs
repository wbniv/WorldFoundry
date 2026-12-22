// Reuse the layout primitives without a browser or graphics context.
const fs=require('fs'),vm=require('vm');
const T=require('./vendor/three.min.js');
const read=file=>fs.readFileSync(__dirname+'/'+file,'utf8');
const batches=vm.runInNewContext(read('geometry.js')+';blockout(T,layout)',{T,layout:JSON.parse(read('layout.json'))});
const models=[];
for(const {shape,layer,parts} of batches.values()){
 const pos=shape.getAttribute('position');
 const indices=shape.index?Array.from(shape.index.array):Array.from({length:pos.count},(_,i)=>i);
 models.push({layer,vertices:Array.from(pos.array),indices,items:parts.map(([m,c,joint,clockInk])=>[m.elements,c.getHex(),joint,clockInk])});
}
fs.writeFileSync(process.argv[2],JSON.stringify(models));
