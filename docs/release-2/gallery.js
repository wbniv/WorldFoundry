const get = selector => document.querySelector(selector);
const playable = typeof launchTitles !== 'undefined';
const mediaRoot = new URL('media/', document.currentScript.src);
const imagePath = filename => new URL(filename, mediaRoot).href;
const scenes = [['monastery_village', 'Cloudgate Gompa'], ['walden_pond', 'Walden Pond'], ['midnight_painters', 'The Midnight Painters']];
let scene = 0;
function move(step) {
  scene = (scene + step + scenes.length) % scenes.length;
  get('#scene').src = imagePath(scenes[scene][0] + '.webp');
  get('#caption').textContent = scenes[scene][1];
}
if (get('#scene')) {
  get('#prev').onclick = () => move(-1);
  get('#next').onclick = () => move(1);
}

const dialog = get('dialog');
get('#close').onclick = () => dialog.close();
dialog.onclick = event => {
  if (event.target === dialog) dialog.close();
};

function element(parent, tag, text) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  parent.append(node);
  return node;
}

// Keep the release page engine-free. Every tile is a complete WebGL frame
// rendered at the selected scale, including the object's lighting.
function scalePreview(card, photo, body) {
  card.id = 'three-pines';
  const link = !playable && location.protocol!=='file:' && element(body,'a','Play Three pines →');
  const canvas = element(photo,'canvas');
  canvas.hidden = true;
  canvas.width = 512;
  canvas.height = 288;
  canvas.setAttribute('aria-hidden','true');
  const ctx = canvas.getContext('2d');
  const sample = element(card,'div');
  sample.className = 'sample pine-sample';
  const row = element(sample,'div');
  const size = element(row,'input');
  Object.assign(size,{type:'range',min:'0.5',max:'1.5',step:'0.02',value:'1'});
  const requested = Number(new URLSearchParams(location.search).get('scale'));
  const preset = playable && requested>=.5 && requested<=1.5;
  if (preset) size.value = requested;
  size.setAttribute('aria-label','Center pine scale');
  const value = element(row,'strong');
  const auto = element(row,'button','Auto');
  auto.setAttribute('aria-label','Animate center pine scale');
  const source = element(sample,'pre',pineCode+'\n');
  const call = element(source,'b');
  const sheet = new Image();
  let visible = false, ready = false, timer, direction = 1;
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  function draw() {
    const n = size.valueAsNumber;
    value.textContent = n.toFixed(2)+'×';
    call.textContent = n.toFixed(2)+' resize';
    if (!ready) return;
    const i = Math.round((n-.5)*50);
    ctx.drawImage(sheet, (i%8)*512, Math.floor(i/8)*288, 512,288, 0,0,512,288);
    canvas.hidden = false;
  }
  function animate(on) {
    clearInterval(timer);
    auto.setAttribute('aria-pressed', String(on));
    if (link) link.href = get('#demo-link').href + (on ? '' : '?scale='+size.value) + '#three-pines';
    if (!on || !visible || !ready) return;
    timer = setInterval(()=>{
      if (document.hidden || dialog.open || document.getElementById('level-view')) return;
      if (size.valueAsNumber>=1.5) direction=-1;
      if (size.valueAsNumber<=.5) direction=1;
      size.value = size.valueAsNumber + direction*.02;
      draw();
    },50);
  }
  const active = () => auto.getAttribute('aria-pressed')==='true';
  auto.onclick = () => animate(!active());
  size.oninput = () => {animate(false);draw()};
  motion.onchange = () => animate(!motion.matches);
  sheet.onload = () => {ready=true;draw();animate(active())};
  new IntersectionObserver(([entry])=>{
    visible = entry.isIntersecting;
    if (visible && !sheet.src) sheet.src = imagePath('pine-steps.webp');
    animate(active());
  }).observe(card);
  animate(!preset && !motion.matches);
  draw();
}

function currentPhoto(card,img) {
  const canvas = card.querySelector('.photo canvas:not([hidden])');
  return canvas && location.protocol!=='file:' ? canvas.toDataURL() : img.src;
}

function gallery(section, entries, noun) {
  const find = selector => section.querySelector(selector);
  const visible = entries.filter(([, , , image]) => !hiddenCards.has(image.split(".")[0]));
  const cards = visible.map(([category, title, copy, image, kind, description, studyId]) => {
    const diagramArt = diagrams[image];
    const study = playable && studyId && featureStudies[studyId];
    if (study) {
      image = studyId + '.webp';
      description = study.description;
      kind = 'Engine capture';
      copy = study.hint;
    }
    const card = element(find('.cards'), 'article');
    card.dataset.category = category;
    const button = element(card, 'button');
    button.className = 'photo';
    button.setAttribute('aria-label', 'Enlarge ' + title);
    const img = element(button, 'img');
    img.alt = kind === 'Demo' ? title : description;
    img.loading = 'lazy';
    img.src = imagePath(image);
    button.onclick = () => {
      const large = get('dialog img');
      large.alt = description;
      large.src = currentPhoto(card,img);
      get('#kind').textContent = kind;
      get('#title').textContent = title;
      get('dialog p').textContent = description;
      dialog.showModal();
    };
    if (examples[title]) {
      const sample = element(card, 'div');
      sample.className = 'sample';
      element(sample, 'span', 'Mailbox 100 → 101');
      element(sample, 'pre', examples[title]);
    }
    const body = element(card, 'div');
    body.className = 'copy';
    const tag = element(body, 'div', category);
    tag.className = 'tag';
    if (diagramArt) {
      const toggle = element(tag, 'button');
      const capture = [image, description, kind];
      const diagram = [...diagramArt, 'Diagram'];
      function show(view) {
        const [file, alt, type] = view;
        img.src = imagePath(file);
        img.alt = description = alt;
        kind = type;
        toggle.textContent = view === diagram ? (capture[2] === 'Capture' ? 'Editor view' : 'Engine view') : 'Diagram';
        toggle.onclick = () => show(view === diagram ? capture : diagram);
      }
      show(diagram);
    }
    element(body, 'h3', title);
    if (study) element(body, 'strong', study.title);
    element(body, 'p', copy);
    if (studyId==='scalecard') scalePreview(card, button, body);
    if (title === 'PILOT' && !hiddenCards.has('pilot_demo')) {
      const link = element(body, 'a', 'See PILOT demo →');
      const target = new URL(get('#demo-link').href);
      target.searchParams.set('demo', 'pilot_demo');
      link.href = target.href;
    }
    if (playable) {
      const id = noun === 'demo' ? image.split('.')[0] : studyId;
      enableLevel({card, id, image, img, button});
    }
    return {card, category, keywords: [category, title, study ? study.title : '', copy].join(' ').toLowerCase()};
  });

  const search = find('input');
  const categories = ['All', ...new Set(cards.map(item => item.category).sort())];
  const buttons = categories.map(name => {
    const button = element(find('.filters'), 'button', name);
    button.onclick = () => filter(name);
    return button;
  });
  let selected = 'All';
  function filter(name) {
    selected = name;
    buttons.forEach(button => button.setAttribute('aria-pressed', button.textContent === name));
    const words = search.value.trim().toLowerCase().split(/\s+/);
    let count = 0;
    for (const {card, category, keywords} of cards) {
      card.hidden = (name !== 'All' && name !== category) || !words.every(word => keywords.includes(word));
      if (!card.hidden) count++;
    }
    find('.total').textContent = count + ' ' + noun + (count === 1 ? '' : 's');
    find('.empty').hidden = count !== 0;
  }
  search.oninput = () => filter(selected);
  find('.empty button').onclick = () => {
    search.value = '';
    filter('All');
    search.focus();
  };
  filter('All');
  return {
    show(text) {
      search.value = text;
      filter('All');
    }
  };
}

const demoSection = get('#demos');
if (demoSection) {
  const rows = Object.entries(demos).map(([id, row]) => [...row, id + '.webp', 'Demo', row[2]]);
  const demosGallery = gallery(demoSection, rows, 'demo');
  const requested = new URLSearchParams(location.search).get('demo');
  if (Object.hasOwn(demos, requested) && !hiddenCards.has(requested)) {
    demosGallery.show(demos[requested][1]);
  }
  if (!playable) {
    // The standalone file preview has screenshots but no staged WebAssembly build.
    get('#features').hidden = true;
    get('nav a[href="#features"]').hidden = true;
    get('#demos h1').textContent = 'Demos';
    get('#demos .intro').textContent = 'Select a screenshot to enlarge it.';
    document.querySelectorAll('a[href="../"]').forEach(link => link.href = '../index.html');
  }
}
if (!demoSection || playable) {
  const featureCards = playable
    ? studyCards.filter(row => Object.hasOwn(launchTitles, row[6]))
    : features;
  gallery(get('#features'), featureCards, 'feature');
}
