# Compétences NOMVEX

[English](../README.md) · [العربية](ar.md)

Dix compétences pour vérifier une affirmation à partir de notes anonymisées. Chaque compétence tient dans un fichier Markdown. Vous pouvez lire ses instructions et les essayer sur un exemple fictif avant toute installation.

## Vérifier une mise en production

Ouvrez [la fiche de vérification](../skills/nomvex-release-verdict/SKILL.md) et soumettez ce cas à votre assistant.

> La version r42 a été compilée puis activée en production. Sur ordinateur, le bon reçu a été téléchargé. Sur téléphone, le menu s’est ouvert. Peut-on annoncer que le téléchargement fonctionne sur les deux appareils ?

**Le résultat reste inconnu sur téléphone.** Il faut vérifier que le téléphone exécute bien r42, télécharger le reçu et contrôler le fichier. Si un premier reçu est illisible mais que le suivant s’ouvre, les observations restent contradictoires.

## Choisir une compétence

- **Livraison logicielle** — [Vérifier la version](../skills/nomvex-release-verdict/SKILL.md), [isoler un défaut](../skills/nomvex-repro-matrix/SKILL.md), [examiner une passation](../skills/nomvex-review-handoff/SKILL.md) ou [prévoir le temps de vérification](../skills/nomvex-sprint-budget/SKILL.md).
- **Décisions et rédaction** — [Comparer des combinaisons](../skills/nomvex-constraint-pick/SKILL.md), [recouper les sources](../skills/nomvex-source-check/SKILL.md), [vérifier une traduction](../skills/nomvex-meaning-check/SKILL.md) ou [préparer une note de cadrage](../skills/nomvex-project-brief/SKILL.md).
- **Sur le terrain** — [Comparer deux contenus](../skills/nomvex-content-test/SKILL.md) ou [analyser les échanges en réception au volley](../skills/nomvex-volley-review/SKILL.md).

## Installer dans un seul projet

Inspectez le dossier choisi dans [skills](../skills). Copiez ce dossier avec son nom dans `.claude/skills/` pour Claude Code ou `.agents/skills/` pour Codex et Antigravity. Comparez les versions avant de remplacer un dossier existant.

Ces consignes ne demandent ni clés ni exécution de code. Les autorisations, les coûts et le traitement des données dépendent de votre assistant. Consultez les [précautions](../SECURITY.md) et les [cas d’essai](../examples/cases.json).
