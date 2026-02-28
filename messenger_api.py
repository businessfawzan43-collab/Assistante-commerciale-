"""
📡 Client API Facebook Messenger
Envoi de messages, boutons, menus rapides
"""

import requests
import json
from config import PAGE_ACCESS_TOKEN

GRAPH_API = "https://graph.facebook.com/v18.0/me/messages"
HEADERS   = {"Content-Type": "application/json"}
PARAMS    = {"access_token": PAGE_ACCESS_TOKEN}


def _post(payload: dict) -> bool:
    """Envoie un payload à l'API Messenger."""
    try:
        r = requests.post(GRAPH_API, headers=HEADERS, params=PARAMS, json=payload)
        if r.status_code != 200:
            print(f"❌ Erreur API Messenger [{r.status_code}]: {r.text}")
            return False
        return True
    except Exception as e:
        print(f"❌ Exception API: {e}")
        return False


# ─── MESSAGES SIMPLES ─────────────────────────────────────────────────────────

def envoyer_texte(recipient_id: str, texte: str) -> bool:
    """Envoie un message texte simple."""
    payload = {
        "recipient": {"id": recipient_id},
        "message":   {"text": texte}
    }
    return _post(payload)


def envoyer_action(recipient_id: str, action: str = "typing_on") -> bool:
    """Affiche 'en train d'écrire...'"""
    payload = {
        "recipient":     {"id": recipient_id},
        "sender_action": action
    }
    return _post(payload)


# ─── BOUTONS & MENUS ──────────────────────────────────────────────────────────

def envoyer_boutons(recipient_id: str, texte: str, boutons: list) -> bool:
    """
    Envoie un message avec boutons.
    boutons = [{"type":"postback","title":"Texte","payload":"PAYLOAD"}]
    """
    payload = {
        "recipient": {"id": recipient_id},
        "message": {
            "attachment": {
                "type": "template",
                "payload": {
                    "template_type": "button",
                    "text": texte,
                    "buttons": boutons[:3]  # max 3 boutons
                }
            }
        }
    }
    return _post(payload)


def envoyer_reponses_rapides(recipient_id: str, texte: str, options: list) -> bool:
    """
    Envoie un message avec réponses rapides.
    options = [{"title": "Oui", "payload": "OUI"}]
    """
    quick_replies = [
        {"content_type": "text", "title": opt["title"], "payload": opt["payload"]}
        for opt in options
    ]
    payload = {
        "recipient": {"id": recipient_id},
        "message": {
            "text": texte,
            "quick_replies": quick_replies
        }
    }
    return _post(payload)


def envoyer_carrousel(recipient_id: str, elements: list) -> bool:
    """
    Envoie un carrousel de cartes.
    elements = [{"title","subtitle","buttons":[...]}]
    """
    payload = {
        "recipient": {"id": recipient_id},
        "message": {
            "attachment": {
                "type": "template",
                "payload": {
                    "template_type": "generic",
                    "elements": elements
                }
            }
        }
    }
    return _post(payload)


# ─── MESSAGES PRÉFORMATÉS ─────────────────────────────────────────────────────

def envoyer_menu_principal(recipient_id: str, nom_client: str = ""):
    """Affiche le menu principal du bot."""
    prenom = f" {nom_client}" if nom_client else ""
    envoyer_boutons(
        recipient_id,
        f"👋 Bonjour{prenom} ! Je suis votre assistant de service client.\n\nQue puis-je faire pour vous ?",
        [
            {"type": "postback", "title": "📝 Nouvelle Réclamation", "payload": "NOUVELLE_RECLAMATION"},
            {"type": "postback", "title": "🔍 Suivre mon Ticket",    "payload": "SUIVRE_TICKET"},
            {"type": "postback", "title": "📊 Mes Réclamations",     "payload": "MES_RECLAMATIONS"},
        ]
    )


def envoyer_menu_categories(recipient_id: str):
    """Affiche les catégories de réclamations."""
    envoyer_reponses_rapides(
        recipient_id,
        "📋 Quel est le sujet de votre réclamation ?\n\nChoisissez une catégorie :",
        [
            {"title": "🚚 Livraison",        "payload": "CAT_1"},
            {"title": "💳 Paiement",         "payload": "CAT_2"},
            {"title": "📦 Produit/Qualité",  "payload": "CAT_3"},
            {"title": "🔧 SAV",              "payload": "CAT_4"},
            {"title": "📱 Application",      "payload": "CAT_5"},
            {"title": "❓ Autre",            "payload": "CAT_6"},
        ]
    )


def envoyer_confirmation_ticket(recipient_id: str, ticket_id: str, categorie: str, delai: str):
    """Confirme la création du ticket."""
    envoyer_boutons(
        recipient_id,
        f"✅ Réclamation enregistrée avec succès !\n\n"
        f"🎫 Ticket : *{ticket_id}*\n"
        f"📁 Catégorie : {categorie}\n"
        f"⏱️ Délai de traitement : {delai}\n\n"
        f"Vous recevrez une réponse de notre équipe dans les meilleurs délais.",
        [
            {"type": "postback", "title": "🏠 Menu Principal",     "payload": "MENU_PRINCIPAL"},
            {"type": "postback", "title": "📝 Autre Réclamation",  "payload": "NOUVELLE_RECLAMATION"},
        ]
    )


def envoyer_evaluation(recipient_id: str, ticket_id: str):
    """Demande une évaluation de satisfaction."""
    envoyer_reponses_rapides(
        recipient_id,
        "🌟 Comment évaluez-vous notre service ?\n\nVotre avis nous aide à nous améliorer !",
        [
            {"title": "⭐ 1 - Très mauvais", "payload": f"NOTE_1_{ticket_id}"},
            {"title": "⭐⭐ 2 - Mauvais",    "payload": f"NOTE_2_{ticket_id}"},
            {"title": "⭐⭐⭐ 3 - Moyen",    "payload": f"NOTE_3_{ticket_id}"},
            {"title": "⭐⭐⭐⭐ 4 - Bien",   "payload": f"NOTE_4_{ticket_id}"},
            {"title": "⭐⭐⭐⭐⭐ 5 - Excellent", "payload": f"NOTE_5_{ticket_id}"},
        ]
    )
