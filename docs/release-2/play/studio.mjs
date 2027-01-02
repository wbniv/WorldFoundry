// This fictional studio is identical across the four views. Entries carry
// relative paths, KiB and age in days. No actual file contents are needed.
function project(){
  const files = [['readme.md',4,1],['budget.csv',12,150],['pitch.pdf',55,270],['poster.png',120,30]];
  const departments = [
    ['Characters','Pepe Dragon Gnome Lemur Chameleon','png iff svg',38],
    ['Worlds','Hatchery Plaza Reef Summit','iff png lua',49],
    ['Audio','Foley Voices Forest','wav ogg wav',30],
    ['Films','Teaser Trailer','mp4 png mp4',65],
    ['Code','Camera Actors Tools Tests','cpp lua h',9],
    ['Design','Maps Type Icons','svg png md',17],
    ['Archives','Winter Spring Summer','zip iff zip',42],
    ['Notes','Research Reviews','md pdf md',8]
  ];
  for(const [folder,subjects,types,weight] of departments){
    files.push([folder+'/index.md',3,4],[folder+'/cover.png',weight,82]);
    subjects.split(' ').forEach((subject,n)=>{
      const base=folder+'/'+subject+'/';
      const [main,extra,source]=types.split(' ');
      const size=weight*(1+n%3);
      files.push([base+subject+'.'+main,size,5+n*40],[base+'guide.md',2+n,310],
        [base+'Art/preview.'+extra,weight,15],[base+'Art/detail.png',5+n*3,200],
        [base+'Source/draft.'+source,Math.ceil(size*.6),350-n*67],
        [base+'Source/changes.md',4,2+n]);
    });
  }
  return files;
}

// Append one sector-aligned chunk to the gallery's L4 before compression.
// The desktop standalones keep scanning the user's working directory.
export function withStudio(level){
  const json = Buffer.from(JSON.stringify(project()));
  const chunk = Buffer.alloc(Math.ceil((8+json.length)/2048)*2048,32);
  chunk.write('TREE');
  chunk.writeUInt32LE(chunk.length-8,4);
  json.copy(chunk,8);
  const result = Buffer.concat([level,chunk]);
  result.writeUInt32LE(result.length-8,4);
  return result;
}
