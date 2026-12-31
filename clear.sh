#!/usr/bin/env sh

# Efface tous les fichiers et dossiers du systeme de fichiers ESP32.
set -eu

PORT="${1:-/dev/ttyUSB0}"

if ! command -v mpremote >/dev/null 2>&1; then
    echo "Erreur: mpremote est introuvable. Installer avec: python -m pip install mpremote" >&2
    exit 1
fi

printf "ATTENTION: tous les fichiers de l'ESP32 sur %s seront effaces.\n" "$PORT"
printf "Tapez EFFACER pour confirmer: "
IFS= read -r CONFIRMATION
if [ "$CONFIRMATION" != "EFFACER" ]; then
    echo "Annule. Aucun fichier n'a ete efface."
    exit 1
fi

echo "Suppression du contenu du systeme de fichiers..."
mpremote connect "$PORT" fs rm -r :
echo "Redemarrage de l'ESP32..."
mpremote connect "$PORT" reset
echo "Systeme de fichiers vide."
