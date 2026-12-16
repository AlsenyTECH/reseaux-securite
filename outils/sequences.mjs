// Dessine à l'avance chaque étape des séquences pas à pas du site (SEQ dans index.html) et les place dans les
// fragments du parcours, car la plateforme n'accepte aucun script : elle n'affiche qu'une étape à la fois et
// ajoute elle-même « Précédent » / « Étape suivante » (bloc data-composant="sequence").
//   node outils/sequences.mjs              met à jour les fragments
//   node outils/sequences.mjs --verifier   échoue si un fragment n'est plus à jour
import fs from 'node:fs'
import path from 'node:path'
import vm from 'node:vm'

const racine = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..')
const site = fs.readFileSync(path.join(racine, 'index.html'), 'utf8')
const debut = site.indexOf('var SEQ = {')
const fin = site.indexOf("document.querySelectorAll('.seq')")
if (debut < 0 || fin < debut) throw new Error('code des séquences introuvable dans index.html')
const bac = {}
vm.runInNewContext(site.slice(debut, fin) + '\nthis.SEQ = SEQ;', bac)

function bloc(nom) {
  const spec = bac.SEQ[nom]
  const etapes = spec.steps.map((e, i) => {
    let svg = spec.draw(i)
    // Un identifiant par étape : les étapes cachées gardent leurs propres flèches.
    const ids = [...svg.matchAll(/\bid="([^"]+)"/g)].map((m) => m[1])
    for (const id of ids) {
      const neuf = `${id}-${nom}-${i + 1}`
      svg = svg.replaceAll(`id="${id}"`, `id="${neuf}"`).replaceAll(`url(#${id})`, `url(#${neuf})`)
    }
    return `<div class="seq-etape">\n<div class="seq-fig">${svg}</div>\n<p class="seq-cap"><b>${e.t}</b> — ${e.d}</p>\n</div>`
  })
  return `<div class="seq" data-seq="${nom}" data-composant="sequence">\n${etapes.join('\n')}\n</div><!-- /seq -->`
}

const dossier = path.join(racine, 'plateforme/reseaux-securite-s2/contenu/etapes')
const motif = /<div class="seq" data-seq="([a-z0-9]+)"[^>]*>(?:[\s\S]*?<\/div><!-- \/seq -->|<\/div>)/g
let aRefaire = []
for (const f of fs.readdirSync(dossier).filter((f) => f.endsWith('.html'))) {
  const chemin = path.join(dossier, f)
  const avant = fs.readFileSync(chemin, 'utf8')
  const apres = avant.replace(motif, (_, nom) => {
    if (!bac.SEQ[nom]) throw new Error(`${f} : séquence « ${nom} » inconnue`)
    return bloc(nom)
  })
  if (apres !== avant) {
    aRefaire.push(f)
    if (!process.argv.includes('--verifier')) fs.writeFileSync(chemin, apres)
  }
}
if (process.argv.includes('--verifier') && aRefaire.length) {
  console.error('Séquences à régénérer (node outils/sequences.mjs) : ' + aRefaire.join(', '))
  process.exit(1)
}
console.log(aRefaire.length ? 'Fragments mis à jour : ' + aRefaire.join(', ') : 'Séquences à jour')
