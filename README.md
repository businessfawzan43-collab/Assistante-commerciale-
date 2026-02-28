# 🤖 Bot Messenger — Assistant Service Client

Bot Python complet pour gérer les **réclamations clients** via Facebook Messenger.

---

## 📁 Structure du projet

```
messenger_bot/
├── app.py              # 🚀 Application Flask + Webhook
├── conversation.py     # 🧠 Moteur de conversation (états)
├── messenger_api.py    # 📡 Client API Messenger
├── config.py           # ⚙️  Configuration & tokens
├── test_bot.py         # 🧪 Tests locaux
├── start.sh            # ▶️  Script de démarrage
├── requirements.txt    # 📦 Dépendances
├── database/
│   └── db_manager.py   # 🗄️  Gestion SQLite
└── logs/
    └── bot.log         # 📋 Journal des événements
```

---

## ⚙️ Configuration

Tokens configurés dans `config.py` :

| Token | Valeur |
|-------|--------|
| `VERIFY_TOKEN` | `cf6Nzpxtft1T2vSuMKYJXB` |
| `PAGE_ACCESS_TOKEN` | `iymhdzBubDqF3PQD5RxPyv` |
| `APP_SECRET` | `2vgBSfDtnpzx9rUShaCfj5` |

---

## 🚀 Démarrage rapide

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer les tests
python3 test_bot.py

# 3. Démarrer le bot (dev)
bash start.sh

# 4. Démarrer en production
bash start.sh prod
```

---

## 📡 Configurer le Webhook Facebook

1. Aller sur [Meta for Developers](https://developers.facebook.com)
2. Votre App → **Messenger → Paramètres**
3. **Webhook** → Ajouter l'URL : `https://votre-domaine.com/webhook`
4. **Verify Token** : `cf6Nzpxtft1T2vSuMKYJXB`
5. Cocher : `messages`, `messaging_postbacks`

---

## 💬 Fonctionnalités du Bot

| Fonctionnalité | Description |
|----------------|-------------|
| 📝 Nouvelle réclamation | 6 catégories, génération ticket automatique |
| 🔍 Suivi de ticket | Recherche par numéro (REC-YYYYMMDD-XXXX) |
| 📋 Historique | 5 dernières réclamations du client |
| ⭐ Satisfaction | Évaluation 1-5 étoiles après résolution |
| 📊 Statistiques | Dashboard via `/stats` |

---

## 🔗 Endpoints API

| Route | Méthode | Description |
|-------|---------|-------------|
| `/webhook` | GET | Vérification Facebook |
| `/webhook` | POST | Réception des messages |
| `/health` | GET | État du serveur |
| `/stats` | GET | Statistiques globales |

---

## 🛡️ Sécurité (Production)

> ⚠️ **Avant la mise en production :**
> - Stocker les tokens dans des **variables d'environnement** (`.env`)
> - Ne jamais les committer dans Git
> - Activer la vérification de signature HMAC (`APP_SECRET`)
> - Utiliser HTTPS obligatoirement

```bash
# Fichier .env (ne pas committer !)
VERIFY_TOKEN=cf6Nzpxtft1T2vSuMKYJXB
PAGE_ACCESS_TOKEN=iymhdzBubDqF3PQD5RxPyv
APP_SECRET=2vgBSfDtnpzx9rUShaCfj5
```
