// Stage only published cards, the shared player shell and the web release build.
import {readFileSync, writeFileSync, mkdirSync, copyFileSync, statSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {gzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
import {runInNewContext} from 'node:vm';

const here = fileURLToPath(new URL('.', import.meta.url));
const root = resolve(here, '../../..');
const out = resolve(process.argv[2]);
const site = resolve(process.argv[3] || join(root, '../worldfoundry.org'));
const player = join(site, 'node_modules/@wbniv/browser-game-player');
const {renderFrame} = await import(join(player, 'src/bundle.mjs'));
const runtime = join(root, 'build-docker/gallery-web');
const read = path => readFileSync(path, 'utf8');
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const stamp = JSON.parse(read(join(runtime, 'wf-build-stamp.json')));
if (!stamp.container || stamp.wasm_sha256 !== hash(readFileSync(join(runtime,'wf_game.wasm'))))
  throw Error('Rebuild with task build-web -- --out /build/gallery-web');
const {config} = JSON.parse(read(join(site,'browser-player.json')));
const {features, demos, disabledCards, pineCode} = runInNewContext(
  ['features.js','demos.js','visibility.js'].map(f=>read(join(here,'..',f))).join('\n')+'\n;({features,demos,disabledCards,pineCode})'
);
const levels = {}, files = {};
const gallery = join(out, 'play');
const dir = join(gallery, 'engine');
mkdirSync(join(dir,'adapters'),{recursive:true});
const loader = read(join(runtime,'wf_game.js'));
const packed = new Set(Array.from(loader.matchAll(/\b([\w-]+)-standalone\.iff/g), m=>m[1]));
if (!loader.includes('Module["postMainLoop"]') || !loader.includes('Module["FS_createDataFile"]'))
  throw Error('Web build lacks frame or virtual filesystem hooks');
if (!packed.has('moon_site01')) throw Error('Unrecognized web preload list');
const catalog = JSON.parse(read(join(here,'studies.json')));
const studies = {};
const {levels:firstPiece, pieces} = JSON.parse(read(join(here,'music/pieces.json')));
const musicLevels = Object.keys(firstPiece);
for (const id of musicLevels) if (!Object.hasOwn(demos,id) && !catalog[id]?.enabled) throw Error('Music for an unknown demo '+id);
const assigned = new Set();
for (const [,title,,image,,,id] of features) {
  if (!id) continue;
  // The starter level is itself the feature. Package it once under Demos.
  if (id==='baseline' && image==='baseline.webp') {
    if (!demos[id] || disabledCards.has(id)) throw Error('Missing Baseline demo');
    continue;
  }
  // A study with music also has a card of its own among the demos.
  if (assigned.has(id) || (Object.hasOwn(demos,id) && !firstPiece[id]) || !Object.hasOwn(catalog,id))
    throw Error('Invalid study for '+title);
  assigned.add(id);
  const row = catalog[id];
  if (!row.enabled || disabledCards.has(image.split('.')[0])) continue;
  if (!row.hint || !row.description || !row.title) throw Error('Incomplete study '+id);
  readFileSync(join(here,'../media',id+'.webp'));
  studies[id] = row;
}
for (const [id,row] of Object.entries(catalog)) {
  if (row.replacedBy && !row.enabled && demos[row.replacedBy]) continue;
  if (!assigned.has(id)) throw Error('Unassigned study '+id);
}
if ((studies.study_depth || musicLevels.length) && (!loader.includes('_wf_read_mailbox') || !loader.includes('_wf_write_mailbox')))
  throw Error('Rebuild the web player with the level mailbox API for Bathysphere and the music');
const payloads = new Set();
const examples = Object.entries(studies).map(([id,row])=>[id,row.title]);
const names = Object.entries(demos).filter(([id])=>!disabledCards.has(id) && !studies[id]).map(([id,row])=>[id,row[1]]);
for (const [id,title] of [...names,...examples]) {
  if (!/^[\w-]+$/.test(id)) throw Error('Invalid level ID');
  const slug = id+'-standalone';
  const filename = slug+'.iff';
  const args = config.levels[slug]?.arguments || ['-L/'+filename];
  // These older studies predate the per-level VRAM dimensions.
  if (['yak_gait_study','style_geom_anime','style_geom_realistic'].includes(id)) {
    args.unshift('--vram-width=4096','--vram-height=2048',
      '--vram-slot-width=1024','--vram-slot-height=1024',
      '--vram-perm-width=1024','--vram-perm-height=1024');
  }
  if (!args.includes('-L/'+filename)) throw Error('Wrong target for '+id);
  if (musicLevels.includes(id)) args.push('--property=LevelSettings.Show framerate=0');
  levels[id] = {title,arguments:args};
  if (packed.has(id)) continue;
  const base = Object.hasOwn(studies,id) ? join(root,'build/feature-studies') :
    ['crab_tanks','crab_choir','signal_cathedral'].includes(id) ? join(root,'build',id) : join(root,'wflevels');
  const input = readFileSync(join(base,filename));
  if (id==='scalecard') {
    if (!input.includes(pineCode)) throw Error('Scale sample differs from the compiled director');
    studies[id].code = pineCode;
  }
  if (input[0]!==76 || input.readUInt32LE(4)+8 !== input.length) throw Error('Invalid standalone '+id);
  const digest = hash(input);
  if (studies[id] && payloads.has(digest)) throw Error('Duplicate study payload '+id);
  payloads.add(digest);
  const compressed = gzipSync(input, {level: 3});
  if (compressed.length > 24*1024*1024) throw Error('Too large for preview '+id);
  files[id] = id+'-'+hash(compressed).slice(0,16)+'.bin';
  writeFileSync(join(dir,files[id]),compressed);
}
Object.assign(config,{levels,defaultLevel:'snowgoons',files,arguments:[],fallbackUrl:'/v2/play/',
  canvasLabel:'World Foundry level',keyboardHint:'Arrow keys move · Space for action',
  help:['Use the arrow keys or joystick to move. Space for action. Controls vary by level.']});
const frame = renderFrame(config).replace('</head>','<link rel="stylesheet" href="frame.css"></head>');
writeFileSync(join(dir,'index.html'),frame);
for(const f of ['wf_game.js','wf_game.data','wf_game.wasm']) copyFileSync(join(runtime,f),join(dir,f));
for(const f of ['player.css','player.js','adapters/snes.js','adapters/snes-loader.js'])
  copyFileSync(join(player,'shell',f),join(dir,f));
for(const f of ['LICENSE','NOTICE']) copyFileSync(join(player,f),join(dir,f));
copyFileSync(join(player,'src/embed.mjs'),join(dir,'embed.js'));
copyFileSync(join(here,'meter.js'),join(dir,'adapters/meter.js'));
copyFileSync(join(here,'music.js'),join(dir,'adapters/music.js'));
mkdirSync(join(dir,'music'),{recursive:true});
for (const {file} of pieces) copyFileSync(join(here,'music',file),join(dir,'music',file));
const shown = pieces.map(({file,title,credit,source,page})=>({file,title,credit,source,page}));
writeFileSync(join(dir,'adapters/music-list.js'),'export const firstPiece = '+JSON.stringify(firstPiece)+';\nexport const pieces = '+JSON.stringify(shown)+';\n');
copyFileSync(join(here,'study-controls.js'),join(dir,'adapters/study-controls.js'));
if (studies.study_striker) {
  const src = 'wflevels/feature_studies/stack';
  const files = ['blocks.js','blocks.wasm'];
  const built = name=>join(root,'build-docker/stack',name);
  const inputs = [src+'/stack.cpp',src+'/build.sh','build-docker/web-tree/libJolt.a'];
  const newest = Math.max(...inputs.map(f=>statSync(join(root,f)).mtimeMs));
  if (files.some(f=>!(statSync(built(f),{throwIfNoEntry:false})?.mtimeMs >= newest))) {
    execFileSync('scripts/in-linux-container.sh',['bash',src+'/build.sh'],{cwd:root,stdio:'inherit'});
  }
  for (const file of files) copyFileSync(built(file),join(dir,'adapters',file));
  copyFileSync(join(here,'stack.js'),join(dir,'adapters/stack.js'));
  copyFileSync(join(root,'engine/vendor/jolt-physics-5.5.0/LICENSE'),join(dir,'Jolt-LICENSE.txt'));
}
if (studies.study_flipbook) copyFileSync(join(here,'study_flipbook.mp4'),join(dir,'study_flipbook.mp4'));
writeFileSync(join(dir,'adapters/studies.js'),'export const studies = '+JSON.stringify(studies)+';\n');
copyFileSync(join(here,'adapter.js'),join(dir,'adapters/worldfoundry.js'));
copyFileSync(join(here,'frame.css'),join(dir,'frame.css'));
const titles = Object.fromEntries(Object.entries(levels).map(([id,value])=>[id,value.title]));
writeFileSync(join(gallery,'launch.js'),'const launchTitles = '+JSON.stringify(titles)+';\nconst musicLevels = '+JSON.stringify(musicLevels)+';\nconst featureStudies = '+JSON.stringify(studies)+';\n'+read(join(here,'launch.js')));
copyFileSync(join(here,'index.html'),join(gallery,'index.html'));
// Keep the public player link in file previews, which have no local server.
const index = read(join(here,'../index.html'))
  .replace('href="play/index.html"', 'href="play/"')
  .replace('https://worldfoundry.org/v2/play/', 'play/');
writeFileSync(join(out,'index.html'),index);
console.log('Gallery player:',names.length,'demos and',examples.length,'feature studies');
