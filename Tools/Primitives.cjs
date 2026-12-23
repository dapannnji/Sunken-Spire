const T=require(process.argv[2]),fs=require('fs');
for(let [name,g] of Object.entries({Box:new T.BoxGeometry(),Ball:new T.SphereGeometry(1,16,12),Ring:new T.TorusGeometry(1,.031,6,84),Shard:new T.OctahedronGeometry(1)})){
 if(g.index)g=g.toNonIndexed();
 const data=[];
 for(let i=0;i<g.attributes.position.count;i++){
 const n=new T.Vector3().fromBufferAttribute(g.attributes.normal,i);
 const c=.82+.14*n.y+.04*n.z;
 data.push(...new T.Vector3().fromBufferAttribute(g.attributes.position,i).toArray(),...n.toArray(),c,c,c)
 }
 fs.writeFileSync(__dirname+'/../Content/Spire/'+name+'.spm',new Uint8Array(new Float32Array(data).buffer))
}
