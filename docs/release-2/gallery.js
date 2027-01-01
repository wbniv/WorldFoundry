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

function gallery(section, entries, noun) {
  const find = selector => section.querySelector(selector);
  const visible = entries.filter(([, , , image]) => !disabledCards.has(image.split(".")[0]));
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
      large.src = img.src;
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
    if (title === 'PILOT') {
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
  if (Object.hasOwn(demos, requested) && !disabledCards.has(requested)) {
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
    ? features.filter(row => Object.hasOwn(featureStudies, row[6]))
    : features;
  gallery(get('#features'), featureCards, 'feature');
}
