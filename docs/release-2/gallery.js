const get = selector => document.querySelector(selector);
const imagePath = id => 'media/' + id + '.webp';
const scenes = [['monastery_village', 'Cloudgate Gompa'], ['walden_pond', 'Walden Pond'], ['midnight_painters', 'The Midnight Painters']];
let scene = 0;
function move(step) {
  scene = (scene + step + scenes.length) % scenes.length;
  get('#scene').src = imagePath(scenes[scene][0]);
  get('#caption').textContent = scenes[scene][1];
}
get('#prev').onclick = () => move(-1);
get('#next').onclick = () => move(1);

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
  const cards = entries.map(([category, title, copy, image]) => {
    const card = element(find('.cards'), 'article');
    card.dataset.category = category;
    if (image !== undefined) {
      const button = element(card, 'button');
      button.className = 'photo';
      button.setAttribute('aria-label', 'Enlarge ' + title);
      const img = element(button, 'img');
      img.alt = '';
      img.loading = 'lazy';
      img.src = imagePath(image);
      button.onclick = () => {
        get('dialog img').src = img.src;
        get('#title').textContent = title;
        get('dialog p').textContent = copy;
        dialog.showModal();
      };
    }
    if (examples[title]) {
      const sample = element(card, 'div');
      sample.className = 'sample';
      element(sample, 'span', 'Mailbox 100 → 101');
      element(sample, 'pre', examples[title]);
    } else if (!image) {
      drawSymbol(card, title);
    }
    const body = element(card, 'div');
    body.className = 'copy';
    element(body, 'div', category).className = 'tag';
    element(body, 'h3', title);
    element(body, 'p', copy);
    if (title === 'PILOT') {
      const link = element(body, 'a', 'See PILOT demo ↓');
      link.href = '#demos';
      link.onclick = () => demosGallery.show('PILOT demo');
    }
    return {card, category, keywords: [category, title, copy].join(' ').toLowerCase()};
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

gallery(get('#features'), features, 'feature');
const demosGallery = gallery(get('#demos'), Object.entries(demos).map(([id, row]) => [...row, id]), 'demo');
