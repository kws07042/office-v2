'use strict'
const actors = {jihyun:'백지현', seoyun:'한서윤', ria:'강리아', yujin:'차유진'}
const outfits = {
  office:{label:'오피스', count:3},
  casual:{label:'사복', count:2},
  home:{label:'실내복', count:1},
  special:{label:'특별복', count:1},
  underwear:{label:'속옷', count:2},
}
const $ = id => document.getElementById(id)
const state = {actor:'jihyun', outfit:'office', pose:1}
const stock = 'stock/CharacterRigs'
function link() {
  const {actor, outfit, pose} = state
  if (outfit === 'home' || outfit === 'special')
    return 'live.html#' + actor + '/' + outfit
  if (outfit === 'underwear')
    return stock + '/sprites-rigface-v006/studio/' + actor + '/index.html#' + pose
  const index = outfit === 'office' ? pose + 1 : pose - 1
  return stock + '/' + actor + '/index.html#' + index
}
function option(value, label) {return new Option(label, value)}
for (const [key, label] of Object.entries(actors)) {
  const button = document.createElement('button')
  button.textContent = label
  button.dataset.actor = key
  button.onclick = () => {state.actor = key; update(true)}
  $('characters').append(button)
}
$('outfit').append(...Object.entries(outfits).map(([key, info]) => option(key, info.label)))
$('outfit').onchange = () => {state.outfit = $('outfit').value; state.pose = 1; update(true)}
$('pose').onchange = () => {state.pose = Number($('pose').value); update(true)}
function update(save) {
  for (const button of $('characters').children) button.setAttribute('aria-pressed', button.dataset.actor === state.actor)
  $('outfit').value = state.outfit
  $('pose').replaceChildren(...Array.from({length:outfits[state.outfit].count}, (_, i) => option(i+1, (i+1)+'번')))
  $('pose').value = state.pose
  const source = link()
  if ($('viewer').getAttribute('src') !== source) {
    // Recreate the studio so reopening a pose in the same HTML starts that pose.
    const next = $('viewer').cloneNode(false)
    next.setAttribute('src', source)
    $('viewer').replaceWith(next)
  }
  if (save) location.hash = [state.actor, state.outfit, state.pose].join('/')
}
function readLocation() {
  const [actor, outfit, pose] = location.hash.slice(1).split('/')
  if (Object.hasOwn(actors, actor) && Object.hasOwn(outfits, outfit)) {
    const n = Number(pose)
    Object.assign(state, {actor, outfit, pose:Number.isInteger(n) && n >= 1 && n <= outfits[outfit].count ? n : 1})
  }
  update(false)
}
addEventListener('hashchange', readLocation)
readLocation()
