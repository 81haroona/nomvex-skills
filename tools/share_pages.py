"""Accessible public entry points for the live interactive exercises."""
from html import escape
import re

# The three observations below also appear in the static browser preview.
ENTRIES = {
    "resume": ("", {
        "en": ("AI handoff", "Should you run the export again?",
               "The wait expired. The only receipt belongs to an older revision. What should the next assistant check?",
               ("Export requested", "r8"), ("Receipt found", "r7"), ("Job status", "?")),
        "fr": ("Reprise avec l’IA", "Faut-il relancer l’export ?",
               "Le délai a expiré. Le seul reçu concerne la version précédente. Que doit vérifier votre assistant ?",
               ("Export demandé", "r8"), ("Reçu retrouvé", "r7"), ("État de la tâche", "?")),
    }),
    "developers": ("session-resume", {
        "en": ("Developers", "Which test still needs to run?",
               "An old checklist says to test everything. A newer report confirms one result on the same revision.",
               ("Tests on the list", "2"), ("Export", "Passed"), ("Printing", "Untested")),
        "fr": ("Développement", "Quel test reste à faire ?",
               "La liste initiale prévoit deux tests. Un compte rendu plus récent en confirme un sur la même version.",
               ("Tests prévus", "2"), ("Export", "Validé"), ("Impression", "À tester")),
    }),
    "founders": ("scope-change", {
        "en": ("Founders", "Can one more feature fit?",
               "Search and export are planned. A request for filters just arrived. Keep the tests in your estimate.",
               ("Available", "90 min"), ("Current plan", "75 min"), ("Filters", "+30 min")),
        "fr": ("Fondateurs", "Peut-on ajouter des filtres ?",
               "La recherche et l’export sont prévus. Que faut-il reporter pour ajouter les filtres en gardant les tests ?",
               ("Temps disponible", "90 min"), ("Travail prévu", "75 min"), ("Filtres", "+30 min")),
    }),
    "creators": ("template-check", {
        "en": ("Creators", "Did the translation break the template?",
               "Two fields changed places in a translated email. Check the braces and the wording separately.",
               ("Recipient", "{user}"), ("Destination", "{{link}}"), ("Field order", "Reversed")),
        "fr": ("Création de contenu", "Le modèle traduit fonctionne-t-il ?",
               "Deux champs ont changé de place dans un e-mail. Vérifiez les accolades puis le sens du texte.",
               ("Destinataire", "{user}"), ("Destination", "{{link}}"), ("Ordre", "Inversé")),
    }),
    "coaches": ("practice-rotation", {
        "en": ("Coaches", "One court. Can everyone play equally?",
               "Three squads share a court. Two play at a time. Plan three equal rounds and check who rests.",
               ("Courts", "1"), ("Squads", "3"), ("Rounds", "3")),
        "fr": ("Entraînement", "Un terrain. Qui joue quand ?",
               "Trois groupes partagent un terrain. Deux jouent à la fois. Prévoyez trois tours de même durée.",
               ("Terrain", "1"), ("Groupes", "3"), ("Tours", "3")),
    }),
}


def entry_pages(template, catalog, base, repo):
    for key, (skill, translations) in ENTRIES.items():
        for lang, (audience, title, intro, *facts) in translations.items():
            slug = skill or "session-resume"
            route = f"{lang}/skills/{slug}/0" if skill else f"{lang}/resume"
            prompt = catalog[slug]["cases"][lang][0][0] if skill else intro
            stem = f"{key}-{lang}"
            page = f"{stem}.html"
            locale = "fr_FR" if lang == "fr" else "en_US"
            star = "Étoile GitHub" if lang == "fr" else "Star on GitHub"
            action = "Lire la compétence sur GitHub" if lang == "fr" else "Read the skill on GitHub"
            label = "Cas pratique" if lang == "fr" else "Practice case"
            name = escape(title) + " · NOMVEX Skills"
            alt = escape(" · ".join([title] + [a + " " + b for a, b in facts]))
            alternates = "\n".join(
                f'  <link rel="alternate" hreflang="{lc}" href="{base}{key}-{lc}.html">'
                for lc in translations)
            tags = f"""  <meta name="description" content="{escape(intro)}">
  <meta property="og:site_name" content="NOMVEX Skills">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="{locale}">
  <meta property="og:url" content="{base}{page}">
  <meta property="og:title" content="{name}">
  <meta property="og:description" content="{escape(intro)}">
  <meta property="og:image" content="{base}cards/{stem}.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{alt}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="canonical" href="{base}{page}">
{alternates}
  <title>{name}</title>"""
            rows = "".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in facts)
            content = f"""<section class="challenge">
        <div class="challenge-brand"><img src="nomvex.svg" alt="">NOMVEX Skills</div>
        <p class="audience">{escape(audience)}</p>
        <h1>{escape(title)}</h1>
        <dl>{rows}</dl>
      </section>
      <article class="challenge-case">
        <h2>{label}</h2>
        <p>{escape(prompt)}</p>
        <a href="{repo}/blob/main/skills/nomvex-{slug}/SKILL.md">{action}</a>
        <a href="examples-{lang}.html#{slug}">{escape(catalog[slug]["names"][lang])}</a>
      </article>"""
            html = template.replace('<html lang="en"', f'<html lang="{lang}" data-entry="{route}"')
            html = re.sub(r'^  <(?:meta (?:name="description"|property="og:[^"]+")|link rel="canonical").*?\n',
                          "", html, flags=re.M)
            html = re.sub(r"  <title>.*?</title>", lambda _: tags, html)
            html = html.replace('id="star">Star on GitHub', f'id="star">{star}')
            html = html.replace(f'<option value="{lang}">', f'<option value="{lang}" selected>')
            html = re.sub(r'(<div id="view">).*?(\n    </div>\n    <footer)',
                          lambda m: m[1] + "\n      " + content + m[2], html, flags=re.S)
            yield page, html.encode()
