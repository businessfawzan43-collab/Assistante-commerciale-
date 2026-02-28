"""
⚙️ Configuration du Bot Messenger — TOUS LES TOKENS CONFIGURÉS
"""

import os

# ─── TOKENS MESSENGER ─────────────────────────────────────────────────────────
VERIFY_TOKEN      = os.getenv("VERIFY_TOKEN",      "cf6Nzpxtft1T2vSuMKYJXB")
PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN", "iymhdzBubDqF3PQD5RxPyv")
APP_SECRET        = os.getenv("APP_SECRET",        "2vgBSfDtnpzx9rUShaCfj5")

# ─── SERVEUR ──────────────────────────────────────────────────────────────────
HOST  = "0.0.0.0"
PORT  = int(os.getenv("PORT", 5000))
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

# ─── ENTREPRISE ───────────────────────────────────────────────────────────────
NOM_ENTREPRISE    = "MonEntreprise"
LOGO_ENTREPRISE   = "🏢"
EMAIL_SUPPORT     = "support@monentreprise.com"
TELEPHONE_SUPPORT = "+33 1 23 45 67 89"
HORAIRES_SUPPORT  = "Lun-Ven 8h-18h"

# ─── CATÉGORIES DE RÉCLAMATIONS ───────────────────────────────────────────────
CATEGORIES = {
    "1": {"label": "🚚 Livraison",           "priorite": "haute"},
    "2": {"label": "💳 Paiement",            "priorite": "haute"},
    "3": {"label": "📦 Produit/Qualité",     "priorite": "normale"},
    "4": {"label": "🔧 Service Après-Vente", "priorite": "normale"},
    "5": {"label": "📱 Application",         "priorite": "basse"},
    "6": {"label": "❓ Autre",               "priorite": "basse"},
}

# ─── DÉLAIS DE RÉPONSE PAR PRIORITÉ ──────────────────────────────────────────
DELAIS = {
    "haute":   "24 heures",
    "normale": "48 heures",
    "basse":   "72 heures",
}
