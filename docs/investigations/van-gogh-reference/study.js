const byId = id => document.getElementById(id)
const entry = id => 'https://vangoghworldwide.org/artwork/' + encodeURIComponent(id)
const images = {
  809: 'Van_Gogh_-_Feld_mit_Korngarben.jpeg',
  425: 'Van_Gogh_-_Heuschober_in_der_Provence.jpeg',
  1425: 'Vincent_van_Gogh_-_Haystacks_near_a_Farm_%28Q108927152%29.jpg',
  563: 'Van_Gogh_-_Heuschober_an_einem_Regentag.jpeg',
  565: 'Farmhouse_in_Provence%2C_1888%2C_Vincent_van_Gogh%2C_NGA.jpg',
  412: 'Vincent_van_Gogh_-_De_oogst_-_Google_Art_Project.jpg',
  799: 'Gezicht_op_Auvers_-_s0105V1962_-_Van_Gogh_Museum.jpg',
  464: 'Vincent_van_Gogh_-_The_yellow_house_%28%27The_street%27%29.jpg',
  467: 'Van_Gogh_-_Terrace_of_a_Caf%C3%A9_at_Night_%28Place_du_Forum%29_1888.jpg',
  717: 'Vincent_van_Gogh_-_Wheat_Field_with_Cypresses_-_Google_Art_Project.jpg',
  683: 'Vincent_van_Gogh_-_Road_with_Cypress_and_Star_-_c._12-15_May_1890.jpg',
  612: 'TheStarryNightByVincentVanGogh.jpg'
}
function figure(k, title, date, note, source) {
  const f = document.createElement('figure')
  const url = 'art/' + k + '.jpg'
  f.innerHTML = `<a href="${url}"><img src="${url}" alt="${title}"></a>
    <figcaption><h3>${title}</h3><span>F${k} &nbsp; · &nbsp; ${date}</span><p>${note}</p>
    <a href="${source || entry('F'+k)}">Work record ↗</a>
    <a href="https://commons.wikimedia.org/wiki/File:${images[k]}">Image source ↗</a></figcaption>`
  return f
}
function pair(section, left, right) {
  const wrap = document.createElement('div')
  wrap.className = 'pair'
  wrap.append(left,right)
  byId(section).append(wrap)
}
const lead = figure(809,'Field with Wheat Stacks','Auvers-sur-Oise · July 1890',
  'Look along the bottom of the yellow heaps. The same looping marks build the stack, break its edge and run into the green field. From a distance the whole group reads as a single wave.',
  'https://vggallery.com/painting/p_0809.htm')
lead.className = 'lead'
byId('stacks').append(lead)
byId('stacks').insertAdjacentHTML('beforeend','<h2>One farm, two ways of making a stack</h2>')
pair('stacks',
  figure(425,'Wheat Stacks in Provence','Arles · June 1888',
    'The left stack almost swallows the farmhouse. A darker cap leans over its yellow body. On the right, a ladder is enough to tell us how enormous these shapes are.',
    'https://www.krollermuller.nl/en/collection/vincent-van-gogh-wheat-stacks-in-provence-km-108-785'),
  figure(1425,'Meules de blé','Arles · June 1888 · Watercolour and drawing',
    'The light centre is full of gaps. A few changes in the direction of the short marks turn the broad face into a rounded shoulder. Compare the scale of the two bent figures.',
    'https://www.christies.com/en/lot/lot-6341124'))
pair('fields',
  figure(565,'Farmhouse in Provence','Arles · 1888',
    'The wall zigzags and the gate cuts into the stack behind it. The house, trees and stacks sit in one narrow band. Notice how much space the road takes up.',
    'https://www.nga.gov/artworks/52178-farmhouse-provence'),
  figure(412,'The Harvest','Arles · June 1888',
    'The foreground fence, dark hedge, cart and distant farms sit at different depths. For a sideways camera move, the fence could pass quickly while the hills barely shift.',
    'https://www.vangoghmuseum.nl/en/collection/s0030V1962'))
pair('fields',
  figure(563,'Wheat Stack under a Cloudy Sky','Saint-Rémy-de-Provence · October 1889',
    'A low loaf of yellow floats above a great blue patch. The blue occupies more space than the stack. The museum revised the location and date after studying the canvas weave.',
    'https://www.krollermuller.nl/en/collection/vincent-van-gogh-wheat-stack-under-a-cloudy-sky-km-109-773'),
  figure(799,'View of Auvers-sur-Oise','Auvers-sur-Oise · 1890',
    'The roofline dips, rises and disappears into green. A strip of houses separates the restless foreground from a hillside painted in broad, quiet planes.',
    'https://www.vangoghmuseum.nl/en/collection/s0105V1962'))
pair('houses',
  figure(464,'The Yellow House (The Street)','Arles · September 1888',
    'A nearly empty street wraps around the corner. Count the few coloured rectangles that give the façade its rhythm. The dark blue sky makes the whole house luminous.',
    'https://www.vangoghmuseum.nl/en/collection/s0032V1962'),
  figure(467,'Terrace of a Café at Night','Arles · September 1888',
    'The awning throws one wedge of yellow across a dark street. Follow the cobbles as their strokes narrow towards the figures in the distance.'))
pair('skies',
  figure(717,'Wheat Field with Cypresses','Saint-Rémy-de-Provence · 1889',
    'The long curves change character at every height. Wheat bends sideways, cypresses climb and the clouds fold over the ridge.',
    'https://www.metmuseum.org/art/collection/search/436535'),
  figure(683,'Country Road in Provence by Night','Saint-Rémy-de-Provence · May 1890',
    'The road curls around a huge dark cypress. Tiny travellers anchor its scale. Cover the sky and the road still has the same rhythm.'))
byId('skies').append(figure(612,'The Starry Night','Saint-Rémy-de-Provence · June 1889',
  'The village is a handful of low, dark planes. The steeple echoes the cypress. The compressed strip of roofs leaves the sky room to move.',
  'https://www.moma.org/collection/works/79802'))

const inputs = ['search','type','place','status','order'].map(byId)
const [search, type, place, statusFilter, order] = inputs
for (const [menu,col] of [[type,2],[place,3]]) {
  const values = new Set(works.map(row => row[col]).filter(Boolean))
  for (const value of Array.from(values).sort()) menu.add(new Option(value,value))
}
const normalize = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/\b(jh|f)\s+(?=\d)/g,'$1')
const data = works.map(row => ({row,text:normalize(row.join(' '))}))
const references = new Set(Object.keys(images).map(k => 'F'+k))
let mode = ''
function render() {
  const terms = normalize(search.value).trim().split(/\s+/)
  const hits = data.filter(({row:r,text}) =>
    (!statusFilter.value || r[6] === statusFilter.value) &&
    (!type.value || r[2] === type.value) && (!place.value || r[3] === place.value) &&
    (mode !== 'selected' || references.has(r[0])) &&
    (mode !== 'straw' || /haystack|hayrick|wheat stack|stack.*(grain|wheat)|sheaf|sheaves|straw.heap|meules/.test(text)) &&
    terms.every(q => /^(f|jh)\d+[a-z]?$/.test(q) ? [normalize(r[0]),normalize(r[7])].includes(q) : text.includes(q)))
  if (order.value === 'title') hits.sort((a,b) => a.row[1].localeCompare(b.row[1]))
  if (order.value === 'date') hits.sort((a,b) => (a.row[5]||'9999').localeCompare(b.row[5]||'9999'))
  byId('count').textContent = hits.length.toLocaleString('en') + ' of 2,168 records'
  for (const id of ['selected','straw']) byId(id).setAttribute('aria-pressed',String(mode === id))
  const rows = document.createDocumentFragment()
  for (const {row:r} of hits) {
    const tr = document.createElement('tr')
    const number = tr.insertCell()
    number.textContent = r[0]
    if (r[7]) number.appendChild(document.createElement('span')).textContent = r[7]
    const title = document.createElement('a')
    title.href = entry(r[0])
    title.textContent = r[1] || 'Title unavailable'
    const cell = tr.insertCell()
    cell.append(title)
    if (r[8]) cell.appendChild(document.createElement('span')).textContent = r[8]
    for (const i of [2,3,4,6]) tr.insertCell().textContent = r[i] || '—'
    rows.append(tr)
  }
  byId('rows').replaceChildren(rows)
  document.querySelector('.scroll').scrollTop = 0
}
for (const el of inputs) el.addEventListener('input',render)
for (const id of ['selected','straw','reset']) byId(id).onclick = () => {
  mode = mode === id || id === 'reset' ? '' : id
  for (const el of inputs) el.value = el === order ? 'catalogue' : ''
  render()
}
render()
