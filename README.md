# YouTube Interest Dashboard

Analyse l'évolution de tes centres d'intérêt YouTube à travers les années. Upload ton historique Google Takeout, obtiens un dashboard complet en 5 secondes.

![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Flask](https://img.shields.io/badge/Flask-3.x-green) ![License](https://img.shields.io/badge/License-MIT-yellow)

## Features

- **Zero API, zero compte** — tout reste 100% local
- **Instantané** — parsing de 50K vidéos en ~5 secondes (pas de yt-dlp)
- **11 catégories** — classification automatique des chaînes par keywords
- **Dashboard interactif** — évolution temporelle, heatmap, top chaînes, comparaisons
- **Reclassification live** — corrige une catégorie en un clic, elle est sauvegardée
- **Multi-langue** — supporte les exports Google Takeout en français et anglais

## Quick Start

```bash
git clone https://github.com/ton-user/yt-dashboard.git
cd yt-dashboard
pip install -r requirements.txt
python3 app.py
```

Ouvre http://localhost:5000 et suis le guide.

## Comment récupérer tes données

1. Va sur [takeout.google.com](https://takeout.google.com/)
2. Désactive tout, coche uniquement **YouTube et YouTube Music**
3. Dans les options, ne coche que **Historique** (format **HTML**)
4. Exporte et télécharge l'archive
5. Trouve `Takeout/YouTube et YouTube Music/historique/watch-history.html`
6. Upload-le dans l'app

## Comment ça marche

```
watch-history.html → Parser (BeautifulSoup) → Classifier (keywords + overrides)
                                                      ↓
                                              Dashboard (Chart.js)
```

- Le HTML Google Takeout contient : titre, chaîne, date, URL
- Pas besoin de durée ni d'API — la classification se fait par nom de chaîne
- Les corrections manuelles sont sauvegardées dans `channel_overrides.json`

## Personnaliser les catégories

Édite `channel_overrides.json` pour corriger ou ajouter des classifications :

```json
{
  "Nom De La Chaîne": "Tech",
  "Autre Chaîne": "Science"
}
```

Catégories disponibles : `Divertissement`, `Science`, `Tech`, `Gaming`, `Éducation`, `Musique`, `Actualités`, `Finance`, `Culture & Société`, `Sport`, `Lifestyle`

## Stack

- **Backend** : Flask (Python)
- **Frontend** : HTML/CSS/JS vanilla + Chart.js 4.4.7
- **Parser** : BeautifulSoup + lxml
- **Stockage** : Tout en mémoire (aucune base de données)

## License

MIT
