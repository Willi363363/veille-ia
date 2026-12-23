# veille-ia

**Une veille d'actualités automatique, résumée par un modèle de langage et envoyée sur Discord, sans serveur et sans coût d'hébergement.**

Le pipeline lit des flux RSS publics, garde les actualités qui comptent pour vous (mots-clés et watchlist), demande à un modèle de langage un digest structuré en français, puis l'envoie sur un salon Discord. GitHub Actions le lance plusieurs fois par jour, et chaque digest est gardé en JSON dans le dépôt.

```
Flux RSS ──► filtre et score ──► modèle de langage ──► digest Markdown ──► Discord
                (mots-clés,        (toute API             │
                 watchlist)         compatible OpenAI)    └──► historique JSON (data/history)
```

## Ce que ça montre

- **Un code découpé en couches** : clients (RSS, LLM, Discord), services (collecte, analyse, notification), pipeline, stockage. Chaque fichier a un seul rôle.
- **Un fournisseur d'IA interchangeable** : n'importe quelle API compatible OpenAI (Groq, OpenAI, Ollama, Open WebUI…) en changeant deux variables.
- **Un canal interchangeable** : Discord par défaut, et une interface `Notifier` pour brancher Slack, Teams ou un mail.
- **Zéro infrastructure** : tout tourne dans GitHub Actions, avec les clés dans les secrets du dépôt.
- **Robustesse** : délais d'attente réglables pour les modèles locaux lents, nouvelles tentatives de push, digest de repli quand aucun flux ne répond.

## Structure

```
.github/workflows/daily-digest.yml   # planification (cron) et exécution
src/main.py                          # point d'entrée
src/config.py                        # sources RSS, watchlist, variables d'environnement
src/pipeline/daily_digest.py         # enchaîne collecte → analyse → envoi → historique
src/services/fetch_news.py           # collecte, dédoublonnage, score de pertinence
src/services/analyze.py              # prompt structuré et appel au modèle
src/services/notify.py               # interface Notifier + implémentation Discord
src/clients/                         # clients RSS, LLM (compatible OpenAI), webhook Discord
src/storage/history_store.py         # historique des digests en JSON
```

## Démarrer

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export LLM_API_KEY="..."            # clé de votre fournisseur
export DISCORD_WEBHOOK_URL="..."    # webhook du salon Discord
python -m src.main
```

Pour l'exécution planifiée : ajoutez `LLM_API_KEY` et `DISCORD_WEBHOOK_URL` dans les secrets du dépôt, puis décommentez le bloc `schedule` du workflow.

### Variables

| Variable | Par défaut | Rôle |
|---|---|---|
| `LLM_BASE_URL` | `https://api.groq.com/openai/v1` | Adresse de l'API compatible OpenAI |
| `LLM_MODEL` | `openai/gpt-oss-120b` | Modèle utilisé |
| `MAX_NEWS_ITEMS` | `20` | Nombre d'actualités envoyées au modèle |
| `REQUEST_TIMEOUT_SECONDS` | `20` | Délai pour les flux RSS et Discord |
| `LLM_TIMEOUT_SECONDS` | `600` | Délai pour le modèle (utile en local) |
| `LLM_MAX_TOKENS` | `4096` | Longueur maximale de la réponse, réflexion du modèle comprise |

## Adapter à votre besoin

- **Vos sujets** : modifiez `WATCHLIST` et `DEFAULT_RSS_SOURCES` dans `src/config.py` (concurrents, secteur, clients, réglementation…).
- **Votre IA** : changez `LLM_BASE_URL` et `LLM_MODEL`, ou ajoutez un client dans `src/clients/`.
- **Votre canal** : ajoutez une classe qui implémente `Notifier` dans `src/services/notify.py`.

## Licence

MIT
