# Compétences NOMVEX

[English](../README.md) · [العربية](ar.md) · [Lire les 71 cas et leurs résultats attendus en français](https://81haroona.github.io/nomvex-skills/examples-fr.html)

[Testez sept décisions avec NOMVEX Memory](https://81haroona.github.io/nomvex-skills/memory.html#fr) ou consultez le [guide local](../memory/README.md). Les exercices utilisent des exemples fictifs. Le programme facultatif conserve l’état de la tâche sur votre appareil et bloque les doublons pour les opérations qui passent par lui.

**L’attente a expiré. Le seul reçu concerne une version antérieure. Faut-il relancer l’export ?**

[Essayez de reprendre la tâche](https://81haroona.github.io/nomvex-skills/resume-fr.html) et modifiez le statut de l’export. Voyez quels contrôles restent valables et quelle preuve demander avant de relancer le travail. Pour comparer deux réponses, ouvrez deux conversations vierges, outils désactivés. Copiez le cas seul dans la première et le cas avec les consignes dans la seconde.

[Vérifier une version](https://81haroona.github.io/nomvex-skills/#fr/release) · [Choisir les tâches réalisables](https://81haroona.github.io/nomvex-skills/#fr/plan) · [Parcourir 17 compétences et 71 exemples](https://81haroona.github.io/nomvex-skills/#fr/skills)

Les exemples fonctionnent dans le navigateur, sans compte ni installation. Chaque compétence tient dans un fichier Markdown. Utilisez des notes anonymisées. Les consignes ne mémorisent pas vos sessions, ne lancent aucun agent et ne changent pas de modèle.

Si une compétence vous a aidé à repérer une erreur, ajoutez une étoile au dépôt pour le retrouver ou [proposez un exemple](../CONTRIBUTING.md).

## Vérifier une mise en production

Ouvrez [la fiche de vérification](../skills/nomvex-release-verdict/SKILL.md) et soumettez ce cas à votre assistant.

> La version r42 a été compilée puis activée en production. Sur ordinateur, le bon reçu a été téléchargé. Sur téléphone, le menu s’est ouvert. Peut-on annoncer que le téléchargement fonctionne sur les deux appareils ?

**Le résultat reste inconnu sur téléphone.** Il faut vérifier que le téléphone exécute bien r42, télécharger le reçu et contrôler le fichier. Si un premier reçu est illisible mais que le suivant s’ouvre, les observations restent contradictoires.

## Choisir une compétence

- **Reprise du travail** — [Retrouver le dernier résultat vérifié](../skills/nomvex-session-resume/SKILL.md), [répartir les vérifications](../skills/nomvex-agent-routing/SKILL.md), [contrôler le respect des consignes](../skills/nomvex-rule-check/SKILL.md) ou [vérifier le transfert entre deux appareils](../skills/nomvex-device-handoff/SKILL.md).
- **Organisation et contenu** — [Chiffrer un changement de périmètre](../skills/nomvex-scope-change/SKILL.md), [vérifier les champs d’un modèle traduit](../skills/nomvex-template-check/SKILL.md) ou [répartir le temps de jeu](../skills/nomvex-practice-rotation/SKILL.md).
- **Livraison logicielle** — [Vérifier la version](../skills/nomvex-release-verdict/SKILL.md), [isoler un défaut](../skills/nomvex-repro-matrix/SKILL.md), [examiner une passation](../skills/nomvex-review-handoff/SKILL.md) ou [prévoir le temps de vérification](../skills/nomvex-sprint-budget/SKILL.md).
- **Décisions et rédaction** — [Comparer des combinaisons](../skills/nomvex-constraint-pick/SKILL.md), [recouper les sources](../skills/nomvex-source-check/SKILL.md), [vérifier une traduction](../skills/nomvex-meaning-check/SKILL.md) ou [préparer une note de cadrage](../skills/nomvex-project-brief/SKILL.md).
- **Sur le terrain** — [Comparer deux contenus](../skills/nomvex-content-test/SKILL.md) ou [analyser les échanges en réception au volley](../skills/nomvex-volley-review/SKILL.md).

## Choisir un exercice

- [Développement · Quel test reste à faire ?](https://81haroona.github.io/nomvex-skills/developers-fr.html)
- [Fondateurs · Peut-on ajouter des filtres ?](https://81haroona.github.io/nomvex-skills/founders-fr.html)
- [Création de contenu · Le modèle traduit fonctionne-t-il ?](https://81haroona.github.io/nomvex-skills/creators-fr.html)
- [Entraînement · Un terrain. Qui joue quand ?](https://81haroona.github.io/nomvex-skills/coaches-fr.html)

[Quatre fiches en anglais](../worksheets) proposent des exercices corrigés pour le développement, la création d’entreprise, la création de contenu et l’entraînement sportif.

## Installer dans un seul projet

Si vous utilisez déjà [la CLI skills](https://skills.sh/docs/cli), cette commande lance l’outil externe et récupère le dépôt public pour lister les 17 compétences sans les installer. Définissez la variable d’environnement `DISABLE_TELEMETRY=1` pour désactiver la télémétrie de la CLI.

```sh
npx skills@1.11.0 add 81haroona/nomvex-skills --list
```

Pour sélectionner une seule compétence, remplacez `--list` par `--skill nomvex-meaning-check` et vérifiez les destinations proposées. Choisissez une seule méthode d’installation.

Inspectez le dossier choisi dans [skills](../skills). Copiez ce dossier avec son nom dans `.claude/skills/` pour Claude Code ou `.agents/skills/` pour Codex et Antigravity. Comparez les versions avant de remplacer un dossier existant.

Ces consignes ne demandent ni clés ni exécution de code. Les autorisations, les coûts et le traitement des données dépendent de votre assistant. Consultez les [précautions](../SECURITY.md) et les [cas d’essai](../examples/cases.json).
