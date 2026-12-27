#!/bin/bash
# Étape 0 — Réseau privé Tailscale (J+0, matin)
# Rôle 1 — Infrastructure + Scrum Master
# Connecte les 4 machines au même réseau privé Tailscale et vérifie qu'elles se voient mutuellement.

set -e

echo "=== Étape 0 : Réseau privé Tailscale ==="

# 1. Lancer le conteneur Tailscale sur chaque machine
docker rm -f ts 2>/dev/null || true

docker run -d --name ts --restart unless-stopped --hostname "$(hostname)" \
  --cap-add NET_ADMIN --cap-add NET_RAW --device /dev/net/tun \
  -v ts-state:/var/lib/tailscale -e TS_STATE_DIR=/var/lib/tailscale \
  -e TS_USERSPACE=false -e TS_AUTHKEY="${TS_AUTHKEY:-PASTE_KEY}" \
  tailscale/tailscale

sleep 10

# 2. Récupérer l'adresse IPv4 Tailscale
TS_IP=$(docker exec ts tailscale ip -4)
echo "Adresse Tailscale de $(hostname) : $TS_IP"

# 3. Écrire /etc/hosts (identique sur les 4 machines)
cat <<EOF | sudo tee /etc/hosts
127.0.0.1   localhost
100.x.x.x   bd-master
100.x.x.x   bd-worker1
100.x.x.x   bd-worker2
100.x.x.x   bd-worker3
EOF

echo "=== Test décisif : ping mutuel ==="
ping -c 2 bd-worker1
ping -c 2 bd-worker2
ping -c 2 bd-worker3

echo "=== Étape 0 terminée : les 4 machines doivent se répondre au ping (0% packet loss) ==="
