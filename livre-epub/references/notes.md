# Dossier de lecture

Appliquer d'abord le modèle et les métadonnées de la destination. Les structures suivantes indiquent le contenu utile, pas des rubriques à remplir artificiellement. Les fichiers techniques d'analyse et les extraits intégraux restent dans le cache privé.

## Rangement

Un dossier par livre avec une note principale, `Chapitres/` et l'EPUB dans `Sources/` est un point de départ. Conserver les titres réels des chapitres, préfixés par leur numéro si cela aide l'ordre. Utiliser des wikilinks qualifiés par leur dossier pour éviter les collisions entre livres. Une section technique n'est pas automatiquement un chapitre : se référer au plan vérifié.

Dans `/home/dodo/pro-vault`, le point de départ est `2 References/<Titre du livre>/`. Lire le modèle Livres et les instructions actuelles avant d'écrire ; réutiliser notamment `Date`, `Catégorie`, `Related Day`, `Auteur`, `URL` et `tags: [books]` sur la note principale. La propriété `Source` peut porter le lien local vers l'EPUB, sans fabriquer d'URL commerciale. Lier chaque note de chapitre à la note principale et au livre source ; ne pas présenter tous les chapitres comme autant de livres dans la catégorie Livres.

Les usages hors de ce vault suivent leur propre destination, sans imposer ces chemins ou métadonnées. L'autorisation de créer une nouvelle analyse n'autorise pas l'accès au vault personnel ni la réécriture d'une fiche existante.

## Ancrage dans le vault

1. Avant de rédiger, lire les documents d’agent applicables à la destination (par exemple les `AGENTS.md` du vault et du dossier) et les modèles ou conventions auxquels ils renvoient. Rechercher la fiche du livre par titre, auteur et alias, puis les fiches pertinentes pour ses sujets. Réutiliser leurs noms, alias et emplacements réels.
2. Si une fiche du livre existe, utiliser cette fiche comme point d’entrée. Ajouter un lien explicite vers la synthèse ou le dossier dans la fiche et un lien de retour depuis la synthèse, conformément aux règles locales. Préserver le contenu et les métadonnées existants. Si un accord est requis pour modifier la fiche, proposer le lien exact et indiquer que cet accès reste à ajouter. Relier les chapitres aux fiches de concepts ou de projets quand le contenu le justifie et que le périmètre l’autorise.
3. Avant de livrer, vérifier que les liens vers les notes existantes résolvent vers les bonnes fiches, que les liens entre synthèse et chapitres fonctionnent dans les deux sens et que le dossier se retrouve en partant de la fiche du livre. Contrôler aussi les liens vers les pièces jointes conservées. Distinguer les liens vers des concepts futurs autorisés par les conventions locales des liens qui devraient déjà fonctionner.

## Note principale

- Identité du livre : titre, auteur, édition, langue, source locale et empreinte de l'EPUB. Les champs inconnus restent signalés comme inconnus.
- Synthèse générale : thèse et ambition de l'auteur, déroulement du raisonnement et conclusions, rédigés après la lecture des chapitres.
- Points essentiels à retenir : sélection transversale sourcée, pas répétition mécanique des introductions de chapitre.
- Parcours des chapitres : liens vers chaque note dans l'ordre et explication brève de leur rôle dans le livre.
- Concepts et liens : wikilinks significatifs, avec titres et alias existants lorsque disponibles. Les liens vers de futurs concepts sont permis. Proposer les notes autonomes utiles sans les créer automatiquement et sans transformer les propositions en checklist active concurrente de `todo.txt`.
- Sources et couverture : EPUB, édition et SHA-256, repères, version d'extraction, chapitres traités, exclusions motivées, lacunes textuelles ou visuelles. Le chemin du cache est indiqué comme local, pas comme une source portable.
- Section personnelle, seulement après usage : souvenirs et reformulations de l'utilisateur, difficultés repérées et applications choisies, clairement séparés de la pensée de l'auteur.

La note principale donne une lecture autonome du livre. La restitution détaillée se trouve dans les chapitres ; ne pas la recopier intégralement au centre. Ne pas ajouter de section critique.

## Note de chapitre

Commencer par le lien vers le livre et le chapitre réel, puis présenter les idées, arguments, concepts, exemples, méthodes et nuances utiles. Expliquer le raisonnement en prose lorsque cela est plus fidèle qu'une liste. Laisser les méthodes séquentielles sous forme d'étapes. Les rubriques absentes du chapitre sont omises.

Relier les idées aux notes pertinentes du vault au premier endroit utile de chaque section substantielle. Une analogie proposée par l'agent ne doit pas être présentée comme une idée de l'auteur ; une mise en relation dans le vault n'autorise pas l'ajout d'une critique ou d'une théorie externe à la restitution.

Près de chaque idée importante, inclure un repère lisible, par exemple : « Chapitre 4, Sommeil, `EPUB/Text/ch04.xhtml#sommeil`, bloc `r0005-b00012` ». Lier aussi l'EPUB durable. Les repères de blocs dépendent du SHA-256 et de la version de l'extraction ; les conserver avec cette provenance. Un lien `fichier.epub#ancre` n'est pas universellement pris en charge par les lecteurs : ne pas promettre un clic direct vers la page.

Une figure importante peut être copiée depuis le livre dans `Sources/` puis liée ou intégrée si les règles de la destination le permettent et si elle a été effectivement examinée. Ne pas reproduire de longs passages pour remplacer le résumé. Les citations restent courtes, exactes et attribuées.

## Préservation

Avant toute écriture, inspecter les fichiers existants. Une nouvelle édition, une analyse partielle et une fiche de lecture humaine ne doivent pas être fusionnées silencieusement. Proposer l'enrichissement d'une note existante puis attendre l'accord demandé par le contexte. Ne pas supprimer ni renommer les écrits humains ou leurs métadonnées. La mise à jour personnelle en fin de rappel demande aussi l'accord de l'utilisateur.
