"""
🧠 Moteur de Conversation — Gestion des états & flux de réclamations
"""

import json
from config import CATEGORIES, DELAIS, NOM_ENTREPRISE, HORAIRES_SUPPORT, TELEPHONE_SUPPORT
from database.db_manager import (
    get_or_create_client, update_client,
    creer_reclamation, get_reclamation, get_reclamations_client,
    mettre_a_jour_statut, enregistrer_satisfaction,
    get_conversation, update_conversation, log_message, get_statistiques
)
import messenger_api as api


# ═══════════════════════════════════════════════════════════════════════════════
#  POINT D'ENTRÉE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

def traiter_message(sender_id: str, texte: str, nom_fb: str = ""):
    """Traite un message texte entrant."""
    log_message(sender_id, "entrant", texte)
    client  = get_or_create_client(sender_id, nom_fb)
    conv    = get_conversation(sender_id)
    etape   = conv["etape"]
    texte_n = texte.strip().lower()

    api.envoyer_action(sender_id, "typing_on")

    # Commandes globales (disponibles à tout moment)
    if texte_n in ["menu", "accueil", "aide", "help", "/start"]:
        return _aller_menu_principal(sender_id, client["nom"])

    if texte_n in ["annuler", "cancel", "stop"]:
        update_conversation(sender_id, "accueil")
        return api.envoyer_texte(sender_id,
            "❌ Action annulée. Tapez *menu* pour revenir à l'accueil.")

    # Routage selon l'étape courante
    routes = {
        "accueil":              _etape_accueil,
        "attente_description":  _etape_description,
        "attente_ticket_suivi": _etape_suivi_ticket,
        "attente_note":         _etape_note_satisfaction,
        "attente_email":        _etape_email,
        "attente_telephone":    _etape_telephone,
    }
    handler = routes.get(etape, _etape_accueil)
    handler(sender_id, texte, texte_n, conv, client)


def traiter_postback(sender_id: str, payload: str, nom_fb: str = ""):
    """Traite un clic sur un bouton (postback)."""
    log_message(sender_id, "postback", payload)
    client = get_or_create_client(sender_id, nom_fb)
    api.envoyer_action(sender_id, "typing_on")

    # ── Menu principal
    if payload == "MENU_PRINCIPAL":
        return _aller_menu_principal(sender_id, client["nom"])

    # ── Nouvelle réclamation
    if payload == "NOUVELLE_RECLAMATION":
        update_conversation(sender_id, "accueil")
        return api.envoyer_menu_categories(sender_id)

    # ── Catégories
    if payload.startswith("CAT_"):
        num = payload.split("_")[1]
        cat = CATEGORIES.get(num)
        if cat:
            update_conversation(sender_id, "attente_description",
                                donnees_temp=json.dumps({"cat_num": num, "cat_label": cat["label"]}))
            return api.envoyer_texte(sender_id,
                f"📝 Catégorie : *{cat['label']}*\n\n"
                f"Décrivez votre problème en détail.\n"
                f"Plus vous êtes précis, plus vite nous pourrons vous aider ! 👇")

    # ── Suivi ticket
    if payload == "SUIVRE_TICKET":
        update_conversation(sender_id, "attente_ticket_suivi")
        return api.envoyer_texte(sender_id,
            "🔍 Entrez votre numéro de ticket (ex: REC-20240315-0001) :")

    # ── Mes réclamations
    if payload == "MES_RECLAMATIONS":
        return _afficher_reclamations_client(sender_id, client)

    # ── Note de satisfaction
    if payload.startswith("NOTE_"):
        parts = payload.split("_")
        note  = int(parts[1])
        ticket_id = "_".join(parts[2:])
        enregistrer_satisfaction(ticket_id, note)
        etoiles = "⭐" * note
        return api.envoyer_boutons(sender_id,
            f"{etoiles} Merci pour votre évaluation ({note}/5) !\n\n"
            f"Votre retour nous aide à améliorer notre service. 💙",
            [{"type": "postback", "title": "🏠 Menu Principal", "payload": "MENU_PRINCIPAL"}])

    # ── Statut ticket (admin)
    if payload.startswith("RESOUDRE_"):
        ticket_id = payload.replace("RESOUDRE_", "")
        mettre_a_jour_statut(ticket_id, "résolu")
        api.envoyer_texte(sender_id, f"✅ Ticket {ticket_id} marqué comme résolu.")
        rec = get_reclamation(ticket_id)
        if rec:
            api.envoyer_evaluation(rec["messenger_id"], ticket_id)
        return

    # ── Contact humain
    if payload == "CONTACT_HUMAIN":
        return api.envoyer_texte(sender_id,
            f"📞 *Contacter notre équipe :*\n\n"
            f"📧 Email : {NOM_ENTREPRISE}\n"
            f"📱 Tél : {TELEPHONE_SUPPORT}\n"
            f"🕐 Horaires : {HORAIRES_SUPPORT}")


# ═══════════════════════════════════════════════════════════════════════════════
#  ÉTAPES DE CONVERSATION
# ═══════════════════════════════════════════════════════════════════════════════

def _aller_menu_principal(sender_id: str, nom: str):
    update_conversation(sender_id, "accueil")
    api.envoyer_menu_principal(sender_id, nom)


def _etape_accueil(sender_id, texte, texte_n, conv, client):
    """Étape d'accueil — propose le menu."""
    mots_cles = ["réclamation", "problème", "plainte", "commande",
                 "aide", "bonjour", "bonsoir", "salut", "hello"]
    if any(m in texte_n for m in mots_cles):
        api.envoyer_menu_principal(sender_id, client["nom"])
    else:
        api.envoyer_reponses_rapides(sender_id,
            f"👋 Bonjour *{client['nom']}* ! Comment puis-je vous aider ?",
            [
                {"title": "📝 Réclamation",    "payload": "NOUVELLE_RECLAMATION"},
                {"title": "🔍 Suivi Ticket",   "payload": "SUIVRE_TICKET"},
                {"title": "📋 Mes Tickets",    "payload": "MES_RECLAMATIONS"},
            ])


def _etape_description(sender_id, texte, texte_n, conv, client):
    """Étape de saisie de la description."""
    if len(texte.strip()) < 10:
        return api.envoyer_texte(sender_id,
            "✏️ Merci de décrire votre problème plus en détail (minimum 10 caractères).")

    donnees = json.loads(conv.get("donnees_temp") or "{}")
    cat_num = donnees.get("cat_num", "6")
    cat     = CATEGORIES.get(cat_num, CATEGORIES["6"])

    ticket_id = creer_reclamation(
        messenger_id=sender_id,
        categorie=cat["label"],
        description=texte,
        priorite=cat["priorite"]
    )
    delai = DELAIS[cat["priorite"]]
    update_conversation(sender_id, "accueil", ticket_en_cours=ticket_id)

    log_message(sender_id, "systeme", f"Ticket créé: {ticket_id}")
    api.envoyer_confirmation_ticket(sender_id, ticket_id, cat["label"], delai)


def _etape_suivi_ticket(sender_id, texte, texte_n, conv, client):
    """Étape de suivi d'un ticket par numéro."""
    ticket_id = texte.strip().upper()
    rec = get_reclamation(ticket_id)

    if not rec:
        return api.envoyer_reponses_rapides(sender_id,
            f"❌ Ticket *{ticket_id}* introuvable.\n\n"
            f"Vérifiez le numéro (ex: REC-20240315-0001) et réessayez.",
            [
                {"title": "🔄 Réessayer",       "payload": "SUIVRE_TICKET"},
                {"title": "📋 Mes Tickets",     "payload": "MES_RECLAMATIONS"},
                {"title": "🏠 Menu Principal",  "payload": "MENU_PRINCIPAL"},
            ])

    icone_statut = {"ouvert": "🔴", "en cours": "🟡", "résolu": "🟢"}.get(rec["statut"], "⚪")
    message = (
        f"🎫 *Ticket : {rec['ticket_id']}*\n"
        f"{'─' * 28}\n"
        f"📁 Catégorie : {rec['categorie']}\n"
        f"{icone_statut} Statut    : {rec['statut'].capitalize()}\n"
        f"⚡ Priorité  : {rec['priorite'].capitalize()}\n"
        f"📅 Créé le   : {rec['date_creation'][:10]}\n"
        f"🔄 Mis à jour: {rec['date_mise_a_jour'][:10]}\n"
    )
    if rec["date_resolution"]:
        message += f"✅ Résolu le : {rec['date_resolution'][:10]}\n"

    update_conversation(sender_id, "accueil")
    api.envoyer_boutons(sender_id, message,
        [
            {"type": "postback", "title": "🔍 Autre Ticket",   "payload": "SUIVRE_TICKET"},
            {"type": "postback", "title": "🏠 Menu Principal", "payload": "MENU_PRINCIPAL"},
        ])


def _etape_note_satisfaction(sender_id, texte, texte_n, conv, client):
    """Étape de notation via texte (1-5)."""
    try:
        note = int(texte.strip())
        if 1 <= note <= 5:
            ticket_id = conv.get("ticket_en_cours", "")
            if ticket_id:
                enregistrer_satisfaction(ticket_id, note)
            etoiles = "⭐" * note
            update_conversation(sender_id, "accueil")
            return api.envoyer_texte(sender_id,
                f"{etoiles} Merci pour votre note ({note}/5) ! 💙")
    except ValueError:
        pass
    api.envoyer_texte(sender_id, "⭐ Veuillez entrer une note entre 1 et 5.")


def _etape_email(sender_id, texte, texte_n, conv, client):
    """Collecte l'email du client."""
    if "@" in texte and "." in texte:
        update_client(sender_id, email=texte.strip())
        update_conversation(sender_id, "accueil")
        api.envoyer_texte(sender_id, f"✅ Email enregistré : {texte.strip()}")
        api.envoyer_menu_principal(sender_id, client["nom"])
    else:
        api.envoyer_texte(sender_id, "❌ Email invalide. Exemple : client@email.com")


def _etape_telephone(sender_id, texte, texte_n, conv, client):
    """Collecte le téléphone du client."""
    tel = texte.strip().replace(" ", "").replace("-", "")
    if len(tel) >= 8:
        update_client(sender_id, telephone=tel)
        update_conversation(sender_id, "accueil")
        api.envoyer_texte(sender_id, f"✅ Téléphone enregistré : {tel}")
        api.envoyer_menu_principal(sender_id, client["nom"])
    else:
        api.envoyer_texte(sender_id, "❌ Numéro invalide. Exemple : +33612345678")


# ═══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def _afficher_reclamations_client(sender_id: str, client: dict):
    recs = get_reclamations_client(sender_id)
    if not recs:
        return api.envoyer_boutons(sender_id,
            "📭 Vous n'avez aucune réclamation enregistrée.",
            [{"type": "postback", "title": "📝 Créer une Réclamation", "payload": "NOUVELLE_RECLAMATION"}])

    lignes = [f"📋 *Vos {len(recs)} dernière(s) réclamation(s) :*\n{'─'*28}"]
    icones = {"ouvert": "🔴", "en cours": "🟡", "résolu": "🟢"}
    for r in recs:
        ic = icones.get(r["statut"], "⚪")
        lignes.append(
            f"\n🎫 {r['ticket_id']}\n"
            f"   📁 {r['categorie']}\n"
            f"   {ic} {r['statut'].capitalize()} — {r['date_creation'][:10]}"
        )

    api.envoyer_boutons(sender_id, "\n".join(lignes),
        [
            {"type": "postback", "title": "🔍 Suivre un Ticket",    "payload": "SUIVRE_TICKET"},
            {"type": "postback", "title": "📝 Nouvelle Réclamation", "payload": "NOUVELLE_RECLAMATION"},
            {"type": "postback", "title": "🏠 Menu Principal",       "payload": "MENU_PRINCIPAL"},
        ])
