# Mejor IPTV — site Espagne (es-ES), mode big

Site statique généré en Python. Domaine : https://mejoriptv.live (apex). Skill : iptv-website-master.

## Règles
- Ne jamais modifier le HTML généré. Modifier `site-config.json`, `content/pages/*.html`, `assets/site.css`, `assets/site.js` ou `tools/build.py`, puis `python3 tools/build.py && python3 tools/check.py` (0 erreur obligatoire).
- Mapping fourni et validé par Walid le 23 déc. 2026 (« Plan SEO para Claude · España · es-ES · v2 ») : 16 pages. `keywords.csv` + `tools/mapping.json` (H1, H2, FAQ, CTA, liens internes). Ne pas changer URL, mot-clé principal ni liens sans son accord.
- Pas de blog dans ce mapping. Focus keyword : 1 à 5 fois dans le texte visible. 3 FAQ par page (la première vient du mapping).
- Service fixe : prix, chiffres, paiement, remboursement, WhatsApp et adresse dans `site-config.json`. Le numéro n'est jamais affiché comme texte de bouton.
- /iptv-futbol/ : aucune compétition n'est annoncée comme incluse tant que Walid n'a pas fourni la couverture et les droits. /listas-iptv-espana/ et /iptv-gratis/ : sources officielles seulement, dates de vérification visibles.
- Ne pas écrire que le service est autorisé ou sous licence sans preuve écrite du fournisseur.
- Autre site de Walid sur le même marché : iptv-es.store. Ne copier ni texte ni image d'un site à l'autre.
- Changement de contenu d'une page : mettre `"updated":"AAAA-MM-JJ"` dans son bloc meta (date visible, JSON-LD et sitemap).

## Identité
- Idée : l'azulejo espagnol comme mosaïque de chaînes. Quatre motifs originaux dans `TILES` (build.py).
- Logo : un M dont le centre est une coche (le bon choix). Cobalt #1D3FBB, soleil #FFC02E, encre #0F1B4C, fond #FBFCFF.
- Polices : Gabarito (titres), Instrument Sans (texte).

## Images
21 images originales Canva Pro, IPTV-MEJ-0001 à 0021 : `images-licencias/imagenes.csv`. Ne pas réutiliser sur un autre site.

## Domaine
Connecté à Vercel le 23 déc. 2026 (DNS chez Namecheap : A `@` 216.198.79.1, CNAME `www` propre au projet). Dans `vercel.json` : redirections 301 de `www` et de `mejoriptv-live.vercel.app` vers l'apex. Dans Vercel, ne jamais activer « Redirect apex to www » (boucle).
