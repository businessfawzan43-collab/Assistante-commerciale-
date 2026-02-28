#!/bin/bash
# 🚀 Script de démarrage du Bot Messenger

echo "================================================"
echo "   🤖 Bot Messenger — Service Client"
echo "================================================"

cd "$(dirname "$0")"

# Vérification Python
if ! command -v python3 &>/dev/null; then
    echo "❌ Python3 non trouvé. Installez Python 3.8+"
    exit 1
fi

# Installation des dépendances
echo "📦 Installation des dépendances..."
pip install -r requirements.txt -q

# Création dossiers nécessaires
mkdir -p logs database

# Initialisation de la base de données
echo "🗄️  Initialisation de la base de données..."
python3 -c "
import sys; sys.path.insert(0, '.')
from database.db_manager import init_database
init_database()
"

echo ""
echo "✅ Configuration chargée :"
echo "   VERIFY_TOKEN      : cf6Nzpxtft1T2vSuMKYJXB"
echo "   PAGE_ACCESS_TOKEN : iymhdzBub**************"
echo "   APP_SECRET        : 2vgBSfDt***************"
echo ""

# Démarrage
MODE=${1:-dev}
if [ "$MODE" = "prod" ]; then
    echo "🌐 Démarrage en mode PRODUCTION (gunicorn)..."
    gunicorn -w 4 -b 0.0.0.0:5000 app:app --access-logfile logs/access.log
else
    echo "🔧 Démarrage en mode DÉVELOPPEMENT..."
    echo "📡 Webhook disponible sur : http://localhost:5000/webhook"
    echo ""
    python3 app.py
fi
