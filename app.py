"""
🚀 Application principale — Webhook Flask pour Facebook Messenger
"""

import hashlib
import hmac
import json
import logging
from flask import Flask, request, jsonify, abort

from config import VERIFY_TOKEN, APP_SECRET, HOST, PORT, DEBUG
from database.db_manager import init_database
from conversation import traiter_message, traiter_postback

# ─── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/bot.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ─── Flask App ────────────────────────────────────────────────────────────────
app = Flask(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
#  VÉRIFICATION WEBHOOK
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/webhook", methods=["GET"])
def verify_webhook():
    """Vérification initiale du webhook par Facebook."""
    mode      = request.args.get("hub.mode")
    token     = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        logger.info("✅ Webhook vérifié avec succès.")
        return challenge, 200

    logger.warning("❌ Échec de vérification du webhook.")
    return "Verification Failed", 403


# ═══════════════════════════════════════════════════════════════════════════════
#  RÉCEPTION DES MESSAGES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/webhook", methods=["POST"])
def receive_message():
    """Reçoit et traite les événements Messenger."""

    # Vérification de la signature (sécurité)
    if APP_SECRET and APP_SECRET != "VOTRE_APP_SECRET":
        _verifier_signature(request)

    data = request.get_json(silent=True)
    if not data or data.get("object") != "page":
        return jsonify({"status": "ignored"}), 200

    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            sender_id = event.get("sender", {}).get("id")
            if not sender_id:
                continue

            # Récupérer le prénom Facebook (optionnel)
            nom_fb = _get_nom_facebook(event)

            try:
                # ── Message texte
                if "message" in event:
                    msg = event["message"]
                    if msg.get("is_echo"):
                        continue  # Ignorer les messages envoyés par le bot lui-même
                    texte = msg.get("text", "")
                    if texte:
                        logger.info(f"📨 Message de {sender_id}: {texte[:60]}")
                        traiter_message(sender_id, texte, nom_fb)

                # ── Postback (bouton cliqué)
                elif "postback" in event:
                    payload = event["postback"].get("payload", "")
                    logger.info(f"🔘 Postback de {sender_id}: {payload}")
                    traiter_postback(sender_id, payload, nom_fb)

                # ── Référence (lien m.me)
                elif "referral" in event:
                    traiter_postback(sender_id, "MENU_PRINCIPAL", nom_fb)

            except Exception as e:
                logger.error(f"❌ Erreur traitement {sender_id}: {e}", exc_info=True)

    return jsonify({"status": "ok"}), 200


# ═══════════════════════════════════════════════════════════════════════════════
#  ROUTES UTILITAIRES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "status": "running",
        "bot": "Assistant Service Client Messenger",
        "version": "2.0",
        "endpoints": {
            "webhook_GET":  "/webhook  (vérification Facebook)",
            "webhook_POST": "/webhook  (réception messages)",
            "health":       "/health",
            "stats":        "/stats",
        }
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "database": "ok"}), 200


@app.route("/stats", methods=["GET"])
def stats():
    """Tableau de bord des statistiques (protéger en production !)."""
    from database.db_manager import get_statistiques
    return jsonify(get_statistiques()), 200


# ═══════════════════════════════════════════════════════════════════════════════
#  HELPERS PRIVÉS
# ═══════════════════════════════════════════════════════════════════════════════

def _verifier_signature(req):
    """Vérifie la signature HMAC-SHA256 de Facebook."""
    signature = req.headers.get("X-Hub-Signature-256", "")
    if not signature.startswith("sha256="):
        abort(400, "Signature manquante")
    expected = "sha256=" + hmac.new(
        APP_SECRET.encode("utf-8"),
        req.data,
        hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(signature, expected):
        abort(403, "Signature invalide")


def _get_nom_facebook(event: dict) -> str:
    """Extrait le prénom si disponible dans l'événement."""
    return event.get("sender", {}).get("profile", {}).get("name", "")


# ═══════════════════════════════════════════════════════════════════════════════
#  DÉMARRAGE
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    init_database()
    logger.info("🚀 Bot Messenger Service Client démarré !")
    logger.info(f"🌐 Serveur : http://{HOST}:{PORT}")
    app.run(host=HOST, port=PORT, debug=DEBUG)
