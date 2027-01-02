// Unpack a gallery-only TREE into this player's isolated Emscripten filesystem.
// Hand the engine the original L4, including its original sector boundaries.
export function mountStudio(bytes,fs){
  const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  let offset=8;
  while(offset+8<=bytes.length){
    const end=offset+8+view.getUint32(offset+4,true);
    if(end===bytes.length && view.getUint32(offset)===0x54524545){ // TREE
      const files=JSON.parse(new TextDecoder().decode(bytes.subarray(offset+8)));
      let remaining=8192;
      const now=Date.now();
      for(const [path,kib,days] of files){
        if(!/^(?:[a-z\d_-]+\/)*[a-z\d_-]+\.[a-z\d]+$/i.test(path) ||
           !Number.isInteger(kib) || kib<1 || (remaining-=kib)<0 ||
           !Number.isInteger(days) || days<0 || days>365) throw Error('Invalid studio file');
        const name='/Studio/'+path;
        fs.mkdirTree(name.slice(0,name.lastIndexOf('/')));
        fs.writeFile(name,new Uint8Array(kib*1024),{canOwn:true});
        fs.utime(name,now,now-days*86400000);
      }
      // The engine resolves its font relative to cwd. All four scans skip symlinks.
      fs.symlink('/ui-font.wfga','/Studio/ui-font.wfga');
      fs.chdir('/Studio');
      view.setUint32(4,offset-8,true);
      return bytes.subarray(0,offset);
    }
    offset=end;
  }
  return bytes;
}
