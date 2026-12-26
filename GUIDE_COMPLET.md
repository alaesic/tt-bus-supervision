# Guide détaillé — Projet Tan-Tan (10 étapes)

Ce guide est le manuel de référence du dépôt. Il détaille chaque étape du projet avec les commandes et les résultats attendus.

## Étape 0 — Réseau Tailscale (à faire avant tout)

### 0.1 Installer Tailscale sur les 4 machines

**Xubuntu (master) :**
```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
tailscale ip -4
```

**Chaque machine Windows :**
```powershell
winget install tailscale.tailscale
```

### 0.2 Vérifier la connectivité

```bash
tailscale status
tailscale ping <IP-tailscale-d'une-autre-machine>
```

### 0.3 Écrire `/etc/hosts` (identique sur les 4 machines)

```bash
100.x.x.x   bd-master
100.x.x.x   bd-worker1
100.x.x.x   bd-worker2
100.x.x.x   bd-worker3
```

### 0.4 Test décisif : ping mutuel

```bash
ping -c 2 bd-worker1
ping -c 2 bd-worker2
ping -c 2 bd-worker3
```

**Attendu** : les 4 machines se répondent.

---

## Étape 1 — Compréhension et préparation (1 jour)

- Définir les 4 rôles (voir README)
- Créer le tableau Scrum (À faire / En cours / Fait)
- Générer les petites données de test
- Explorer les référentiels (`dim_arrets.csv` : 22 lignes pour 20 arrêts)

---

## Étape 2 — Dessiner l'architecture (1 jour, avant tout code)

- Page d'architecture datée, signée par les 4
- Schéma commun des colonnes (voir `src/common/schema.py`)

---

## Étape 3 — Monter le cluster (2-3 jours)

- Démarrer les 4 conteneurs Docker
- Configurer SSH sans mot de passe
- Configurer les 5 fichiers Hadoop (identiques sur les 4 machines)
- Formater le NameNode (UNE SEULE FOIS)
- Démarrer HDFS et YARN
- Vérifier : 3 DataNodes vivants, Spark sur YARN visible sur http://bd-master:8088

---

## Étape 4 — Ingestion des données (2 jours)

- Générer l'historique 12 mois (~4,85M lignes, ~294 Mo)
- Charger dans HDFS (script rejouable, preuve de non-perte)
- Démarrer Kafka, créer le topic `passages`
- Envoyer le flux via Kafka

---

## Étape 5 — Jointure et premier essai complet (2 jours)

- Jointure avec filtre de date (anti-duplication A11)
- Vérifier : compte A11 identique avant/après jointure

---

## Étape 6 — Répondre aux deux demandes (3 jours)

- Bilan mensuel batch (Spark) : passages, fréquentation, retard moyen, part à l'heure
- Écran 15 min streaming (Spark) : fenêtre sur `horodatage`

---

## Étape 7 — Casser exprès et comparer (1 jour)

- Provoquer la panne d'un worker
- Observer la réaction HDFS
- Redémarrer, mesurer l'écart direct vs batch

---

## Étape 8 — Tout recommencer de zéro (1 jour)

- Script de démarrage complet
- Script de rechargement des données
- Une personne autre que l'auteur doit obtenir les mêmes résultats

---

## Étape 9 — Rédiger le rapport (2 jours)

- 10 pages max, 4 noms + Scrum Master + tableau des 4 machines
- 5 questions du rapport avec chiffres
- Section « ce qui n'a pas marché »

---

## Étape 10 — Répéter et déposer (1 jour)

- Démo de 15 min avec panne worker provoquée
- Dépôt sur Google Classroom