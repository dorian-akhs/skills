# Ingestion et orchestration

## Préparer une source durable

1. Recevoir le fichier joint accessible localement ou son chemin. Ne pas prétendre avoir ouvert une pièce jointe inaccessible. Vérifier qu'il s'agit d'un EPUB de non-fiction ; demander un EPUB lisible si le contenu est protégé, sans contourner de DRM. Ne pas installer de dépendance système pour ce workflow.
2. Identifier titre, auteur, édition, langue et destination. Inspecter les fiches existantes et comparer l'empreinte avant de créer un doublon. Dans le vault professionnel `/home/dodo/pro-vault`, utiliser les conventions Livres de `2 References/` et les instructions locales des sources. Un livre personnel ne reçoit pas automatiquement cette destination.
3. Créer le dossier du livre selon ces conventions, y copier l'EPUB à l'identique, par exemple sous `Sources/`, et vérifier son SHA-256. Ne pas déplacer ni supprimer le fichier fourni. Conserver le nom d'origine s'il est compatible avec la destination. Ne jamais copier le livre ou des extraits privés dans le dépôt du skill.
4. Préparer depuis cette copie durable :

   ```bash
   python3 /chemin/du/skill/scripts/epub.py prepare '/destination/livre/Sources/livre.epub'
   ```

   Le script imprime le chemin du cache privé local, par défaut `~/.cache/livre-epub/<sha256>/v1-16000/`. `--output /chemin/cache` choisit un autre emplacement ; `--chunk-chars 12000` ajuste la cible de caractères de texte, **pas** un budget de tokens. Le cache ne doit pas entrer dans Git ni dans une bibliothèque partagée par défaut.
5. Lire `manifest.json` et `coverage.json`, sans verser tous les extraits dans le contexte de l'orchestrateur. Le manifeste décrit métadonnées, sommaire EPUB 3 ou NCX EPUB 2, ordre du spine, ressources hors spine, blocs, fragments et éléments visuels à vérifier. Les fichiers `resources/*.json` conservent les blocs normalisés et les ancres ; `chunks/*.md` sont les unités de lecture. Les très longs blocs sont subdivisés en plages de caractères contiguës, sans troncature.

Le cache contient du texte normalisé (espaces, U+2014 remplacé), pas un fac-similé. Les citations se vérifient dans le XHTML original. Un cache compatible n'est jamais réécrit : son intégrité est vérifiée avant réutilisation. Si la source, la version ou les paramètres changent, préparer un nouveau cache, sans supprimer l'ancien.

## Définir les chapitres et le contexte commun

- L'ordre de lecture vient du spine ; un fichier XHTML, un fragment ou chaque titre ne correspond pas nécessairement à un chapitre. Vérifier le sommaire, ses ancres, la hiérarchie des titres et les ouvertures/fermetures de chapitre. Un chapitre peut couvrir plusieurs fichiers ; un fichier peut contenir plusieurs chapitres.
- Enregistrer `plan.json` dans le cache : titres éditoriaux dans l'ordre, identifiants de chapitres stables, IDs de fragments affectés, dépendances, décisions sur les annexes, notes et autres ressources. Les fragments sont regroupés sous leurs chapitres, pas renommés. Si un fragment recouvre deux chapitres, attribuer explicitement ses plages aux deux analyses, ou préparer des fragments plus fins ; ne pas inventer une structure éditoriale si elle reste incertaine.
- Recenser les textes hors spine, `linear=no`, annexes, bibliographie et notes de bas de page. La navigation seule est exclue avec un motif enregistré. Le reste reçoit une affectation ou une exclusion expliquée, jamais un oubli silencieux. Une note référencée depuis le corps doit être lue pour comprendre ce passage, même située hors spine.
- À partir du sommaire et de la lecture effective de l'introduction, de la conclusion et des passages de présentation utiles, créer `contexte.md` : ambition déclarée, thèse provisoire, progression, vocabulaire et repères sources. Signaler les éléments manquants et le caractère provisoire. Ne pas lire tout le livre dans un seul contexte pour fabriquer cette orientation. Si les passages de cadrage sont trop longs, les faire analyser en lots puis réunir leurs résultats.
- Tous les analystes reçoivent ce même contexte compact. Il les oriente sans remplacer leur lecture ni imposer ses conclusions : ils signalent toute divergence avec leur passage. Le contexte est enrichi seulement avec des résultats effectivement lus et sourcés ; il peut être corrigé lors de la synthèse finale.

## Déléguer la lecture

Transmettre la consigne de [agent.md](agent.md), le contexte commun, l'identité de l'édition, le chapitre cible et les chemins **des seuls fragments assignés**, avec les éventuels passages de dépendance. Préférer une tâche par chapitre ; subdiviser les gros chapitres en lots contigus puis réunir leur analyse avant de produire leur note.

Utiliser les outils de sous-agents réellement disponibles, en respectant les règles du harness. Le nombre d'agents simultanés suit les capacités et le budget de la session ; une vague de 2 ou 3 analystes convient souvent. Ne pas multiplier les modèles ou fournisseurs sans autorisation. Ne pas transmettre l'historique complet, le vault ou l'EPUB entier à chaque agent. Le découpage évite le débordement de contexte, il ne supprime pas le coût total de lecture.

Sans sous-agents disponibles, annoncer ce mode dégradé et conserver le même découpage avec sauvegarde des analyses. Ne pas prétendre avoir parallélisé. Si la lecture complète dépasse ce qui est faisable dans la session, conserver une reprise explicite au lieu d'improviser un résumé global.

Chaque analyste sauvegarde uniquement son résultat assigné dans `analyses/`. L'orchestrateur seul modifie les registres communs et les notes finales. Lire les fichiers par plages jusqu'à leur fin si un outil tronque son affichage. Un simple `head`, une recherche par mots-clés ou un échantillonnage ne prouve pas la lecture d'un fragment.

## Vérifier et reprendre

Après réception d'une analyse, vérifier ses IDs, repères, lacunes, notes référencées et contenu, puis enregistrer les fragments effectivement lus :

```bash
python3 /chemin/du/skill/scripts/coverage.py record '/chemin/cache' r0001-c001 r0001-c002 --state done --chapter ch01 --analysis analyses/ch01.md
python3 /chemin/du/skill/scripts/coverage.py record '/chemin/cache' r0002-c001 --state excluded --reason 'Index des noms, hors restitution ; aucune note explicative'
python3 /chemin/du/skill/scripts/coverage.py status '/chemin/cache'
```

Pour un élément visuel, exporter la ressource locale ciblée, l'examiner avec les capacités visuelles disponibles, puis conserver son interprétation factuelle et ses limites dans l'analyse :

```bash
python3 /chemin/du/skill/scripts/epub.py export '/chemin/cache' 'EPUB/Images/schema.png'
python3 /chemin/du/skill/scripts/coverage.py record '/chemin/cache' r0001-v001 --state done --analysis analyses/schema.md
```

Un tableau simple doit être vérifié contre ses cellules et en-têtes ; une légende seule ne suffit pas à analyser une figure. Un SVG ou une formule intégrés sont à examiner dans leur XHTML d'origine (exportable par la même commande). Les médias distants restent non récupérés et signalés. Si une figure est décorative, l'exclure en expliquant pourquoi. Si un élément est essentiel et inexploitable, utiliser `blocked` avec un motif et garder la restitution partielle. Ne pas lever un blocage en inventant le contenu.

`status` vérifie les empreintes des extractions, l'existence et l'empreinte des analyses déclarées, les décisions sur les éléments visuels et les erreurs d'extraction. Il ne prouve ni la compréhension, ni la qualité des synthèses : celles-ci demandent la relecture de l'orchestrateur. Relancer ce contrôle avant toute reprise. Ne pas faire confiance aux seuls statuts `done` ; revenir à `plan.json`, aux analyses et aux passages cités. Changer de découpage ou de source n'autorise pas à recycler aveuglément les anciens statuts.

## Réunir et livrer

Réunir fragments, sections, chapitres puis livre, par étapes si les analyses intermédiaires dépassent le contexte. Garder les références d'origine à chaque réduction. Contrôler les affirmations transversales contre les passages sources et préserver les distinctions entre chapitres. La synthèse générale vient **après** la couverture du livre, distincte du contexte provisoire initial.

Rédiger selon [notes.md](notes.md). Avant de déclarer le dossier terminé, vérifier le plan éditorial, toutes ses notes de chapitre, les liens, l'EPUB préservé et le rapport de couverture. Des exclusions explicites se rapportent comme telles ; une omission substantielle rend le résultat partiel même si les statuts techniques ont été remplis.

Appliquer la journalisation et Git seulement selon les instructions de la destination, avec des commits ciblés. Ne pas publier des caches ni installer de programmation. Rendre les chemins de la note principale et du cache, le périmètre traité et les lacunes restantes. Aucun nettoyage automatique des sources ou du cache.

## Référence de format

Les structures de conteneur, package, spine et navigation sont définies dans la [spécification EPUB 3.3 du W3C](https://www.w3.org/TR/epub-33/). L'extracteur reste un outil de préparation de lecture, pas un validateur de conformité EPUB ni un lecteur capable de rendre tous ses médias.
