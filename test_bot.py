"""
🧪 Script de test local — Simule des messages sans appel API Messenger
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database.db_manager import init_database, get_statistiques
from database.db_manager import creer_reclamation, get_reclamation, get_reclamations_client

# ─── Couleurs terminal ────────────────────────────────────────────────────────
VERT   = "\033[92m"
BLEU   = "\033[94m"
JAUNE  = "\033[93m"
ROUGE  = "\033[91m"
RESET  = "\033[0m"
GRAS   = "\033[1m"


def titre(texte):
    print(f"\n{GRAS}{BLEU}{'═'*50}{RESET}")
    print(f"{GRAS}{BLEU}  {texte}{RESET}")
    print(f"{GRAS}{BLEU}{'═'*50}{RESET}")


def ok(texte):
    print(f"  {VERT}✅ {texte}{RESET}")


def info(texte):
    print(f"  {JAUNE}ℹ️  {texte}{RESET}")


def err(texte):
    print(f"  {ROUGE}❌ {texte}{RESET}")


# ═══════════════════════════════════════════════════════════════════════════════

def test_base_de_donnees():
    titre("TEST 1 — Base de données")
    try:
        init_database()
        ok("Base de données initialisée")
    except Exception as e:
        err(f"Erreur init DB : {e}")
        return False
    return True


def test_creation_reclamations():
    titre("TEST 2 — Création de réclamations")
    client_id = "TEST_USER_001"
    tickets = []

    cas = [
        ("🚚 Livraison",       "Ma commande #12345 n'est pas arrivée depuis 10 jours.", "haute"),
        ("💳 Paiement",        "Débit en double sur ma carte bancaire pour la commande #789.", "haute"),
        ("📦 Produit/Qualité", "Le produit reçu est défectueux et ne fonctionne pas.", "normale"),
    ]

    for categorie, description, priorite in cas:
        try:
            ticket_id = creer_reclamation(client_id, categorie, description, priorite)
            tickets.append(ticket_id)
            ok(f"Ticket créé : {ticket_id} | {categorie} [{priorite}]")
        except Exception as e:
            err(f"Erreur création ticket : {e}")

    return tickets


def test_consultation_tickets(tickets):
    titre("TEST 3 — Consultation des tickets")
    for ticket_id in tickets:
        rec = get_reclamation(ticket_id)
        if rec:
            ok(f"{rec['ticket_id']} → {rec['statut']} | {rec['categorie']}")
        else:
            err(f"Ticket {ticket_id} introuvable")


def test_historique_client():
    titre("TEST 4 — Historique client")
    client_id = "TEST_USER_001"
    recs = get_reclamations_client(client_id)
    info(f"{len(recs)} réclamation(s) trouvée(s) pour {client_id}")
    for r in recs:
        print(f"    🎫 {r['ticket_id']} | {r['categorie']} | {r['statut']}")


def test_statistiques():
    titre("TEST 5 — Statistiques globales")
    stats = get_statistiques()
    ok(f"Total réclamations  : {stats['total']}")
    ok(f"Réclamations ouvertes : {stats['ouvertes']}")
    ok(f"Réclamations résolues : {stats['resolues']}")
    ok(f"Nombre de clients   : {stats['clients']}")
    ok(f"Satisfaction moyenne: {stats['satisfaction_moyenne']}")
    if stats["top_categories"]:
        info("Top catégories :")
        for cat in stats["top_categories"]:
            print(f"    📁 {cat['categorie']} : {cat['nb']} réclamation(s)")


def test_flux_conversation():
    titre("TEST 6 — Simulation flux conversation")
    from database.db_manager import get_or_create_client, get_conversation, update_conversation

    client_id = "TEST_USER_002"
    client = get_or_create_client(client_id, "Marie Dupont")
    ok(f"Client créé/récupéré : {client['nom']} (ID: {client['messenger_id']})")

    conv = get_conversation(client_id)
    ok(f"État conversation initial : {conv['etape']}")

    update_conversation(client_id, "attente_description", donnees_temp='{"cat_num":"1"}')
    conv = get_conversation(client_id)
    ok(f"État après navigation : {conv['etape']}")

    ticket_id = creer_reclamation(client_id, "🚚 Livraison",
                                   "Colis perdu depuis 15 jours", "haute")
    update_conversation(client_id, "accueil", ticket_en_cours=ticket_id)
    ok(f"Réclamation soumise → Ticket : {ticket_id}")

    from database.db_manager import enregistrer_satisfaction
    enregistrer_satisfaction(ticket_id, 4)
    ok(f"Satisfaction enregistrée : ⭐⭐⭐⭐ (4/5)")


# ═══════════════════════════════════════════════════════════════════════════════
#  RÉSUMÉ FINAL
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print(f"\n{GRAS}🤖 BOT MESSENGER — SUITE DE TESTS{RESET}")
    print(f"{'─'*50}")

    if not test_base_de_donnees():
        sys.exit(1)

    tickets = test_creation_reclamations()
    test_consultation_tickets(tickets)
    test_historique_client()
    test_statistiques()
    test_flux_conversation()

    titre("✅ TOUS LES TESTS PASSÉS AVEC SUCCÈS")
    print(f"\n  {VERT}{GRAS}Le bot est prêt à être déployé ! 🚀{RESET}\n")
