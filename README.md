# Pol-eat-heck — API backend

Backend du TP 5 d'ISI. Cette API FastAPI permet de gérer les utilisateurs, les produits et les menus d'une application de restauration. Les données sont stockées dans une base SQLite par défaut.

## Prérequis

- Python 3.10 ou plus récent
- Le dépôt de base de données `4a-isi-projet-db`, placé à côté de ce dépôt et contenant le script `tp5.sql`


## Installation et lancement

Depuis le dossier `4a-isi-projet-back`, dans PowerShell :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Les dépendances à installées sont :

- `fastapi[standard]` : framework de l'API.
- `sqlmodel` : modèles et accès à la base de données.
- `pyjwt` : création et vérification des jetons JWT.
- `pwdlib` : hachage sécurisé des mots de passe.

fastapi dev 

L'API est accessible à l'adresse <http://127.0.0.1:8000>. La documentation générée par FastAPI est disponible sur <http://127.0.0.1:8000/docs>.

## Créer un compte administrateur

Pour créer un compte administrateur, lancez la commande suivante depuis le dossier du projet. Elle demande un identifiant et un mot de passe sans afficher ce dernier :

```powershell
python create_admin.py
```

## Routes disponibles

Les corps de requête sont au format JSON sauf indication contraire. Les champs obligatoires et leurs contraintes sont également précisés dans `/docs`.

### Authentification — préfixe `/auth`

| Méthode | Route | Description | Accès |
|---|---|---|---|
| `POST` | `/auth/login` | Connecte un utilisateur.| Public |
| `GET` | `/auth/current` | Renvoie les informations du compte connecté. | admin |
| `PUT` | `/auth/password` | Change le mot de passe.| public |
| `POST` | `/auth/logout` | Déconnecte un utilisateur. | Public |

### Utilisateurs

| Méthode | Route | Description | Accès |
|---|---|---|---|
| `POST` | `/user` | Crée un compte standard. | Public |
| `GET` | `/user/{user_id}` | Renvoie les informations d'un utilisateur. | Administrateur |
| `PATCH` | `/user/{user_id}/block` | Inverse l'état bloqué du compte.| Administrateur |

### Produits — préfixe `/product`

| Méthode | Route | Description | Accès |
|---|---|---|---|
| `GET` | `/product` | Liste les produits disponibles.| Public |
| `GET` | `/product/{product_id}` | Renvoie un produit. | Public |
| `POST` | `/product` | Crée un produit. | Administrateur |
| `PUT` | `/product/{product_id}` | Remplace les informations du produit.  | Administrateur |
| `DELETE` | `/product/{product_id}` | Supprime un produit s'il n'est associé ni à un menu ni à une commande. | Administrateur |
| `PATCH` | `/product/{product_id}/stock` | Met à jour le stock. | Administrateur |

### Menus — préfixe `/menu`

| Méthode | Route | Description | Accès |
|---|---|---|---|
| `GET` | `/menu` | Liste les menus. | Public |
| `GET` | `/menu/{menu_id}` | Renvoie un menu avec ses produits. | Public |
| `POST` | `/menu` | Crée un menu. | Administrateur |
| `PUT` | `/menu/{menu_id}` | Remplace les informations du menu et la liste de ses produits. | Administrateur |
| `DELETE` | `/menu/{menu_id}` | Supprime un menu s'il n'est pas associé à une commande. | Administrateur |
| `PATCH` | `/menu/{menu_id}/availability` | Change la période de disponibilité.| Administrateur |

## Fichiers du projet

| Fichier | Rôle |
|---|---|
| `main.py` | Crée l'application FastAPI, initialise la base au démarrage, configure le CORS et enregistre les routeurs. |
| `database.py` | Configure la connexion à la base de données, active les clés étrangères SQLite, initialise la base avec `tp5.sql`. |
| `models.py` | Définit les modèles SQLModel : utilisateurs, produits, menus, commandes, lignes de commande, jours de fermeture et association entre menus et produits. |
| `schemas.py` | Définit les formats de requête et de réponse ainsi que la validation des données de l'API. |
| `authentification.py` | Implémente les routes de connexion, consultation du compte courant, changement de mot de passe et déconnexion. |
| `user.py` | Implémente l'inscription, la consultation administrative d'un utilisateur et le blocage/déblocage. |
| `product.py` | Implémente la consultation et la gestion des produits et de leur stock. |
| `menu.py` | Implémente la consultation et la gestion des menus, de leurs produits et de leur disponibilité. |
| `security.py` | Gère le hachage et la vérification des mots de passe, les jetons JWT et les contrôles d'accès. |
| `create_admin.py` | Fournit une commande interactive pour créer un administrateur. |
| `requirements.txt` | Liste les dépendances Python nécessaires à l'application. |
| `README.md` | Présente l'installation, le lancement, les routes et l'organisation du projet. |

<img width="2362" height="957" alt="image" src="https://github.com/user-attachments/assets/aa862835-d537-4b70-a883-ef3c2eadbe4b" />
