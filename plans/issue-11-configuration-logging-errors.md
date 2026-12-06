# Plan d’implémentation — Issue #11

## Titre

`[S1] Add configuration, structured logging and error conventions`

Issue : [#11](https://github.com/bidyhandrianarison/madata-platform/issues/11)

## Objectif

Introduire les conventions runtime communes du projet afin que les prochains
modules d’ingestion puissent lire leur configuration depuis l’environnement,
émettre des logs exploitables et remonter des erreurs métier homogènes.

## Contexte vérifié

- Le dépôt est un projet Python en `src/` avec le package
  `src/madata_platform/`.
- `pyproject.toml` utilise Python `>=3.14`, `uv`, `requests`, `pytest` et Ruff.
- Le package ne contient actuellement que `__init__.py` et aucun code de
  configuration, de logging ou d’exception partagé.
- `.env.example` existe mais est vide ; `.gitignore` ignore déjà `.env`, les
  caches, les logs et les environnements virtuels.
- `README.md` demande d’utiliser `.env` lorsque la configuration runtime sera
  introduite et annonce l’ingestion World Bank comme prochaine étape.
- Le dépôt contient un changement local non suivi dans `plans/`; ce plan est
  ajouté dans ce répertoire sans toucher aux autres fichiers existants.

## Décisions proposées

1. **Configuration** : créer `config.py` avec une dataclass immutable
   `Settings`, une fonction `load_settings()` et une erreur
   `ConfigurationError`. Les variables d’environnement sont la source de
   vérité ; des valeurs par défaut documentées restent possibles pour les
   paramètres locaux non sensibles.
2. **Noms de variables** : adopter un préfixe `MADATA_`, par exemple
   `MADATA_LOG_LEVEL`, `MADATA_LOG_FILE`, `MADATA_DATA_DIR`,
   `MADATA_HTTP_TIMEOUT` et `MADATA_WORLDBANK_BASE_URL`. Les conversions de
   types et les valeurs invalides doivent produire une `ConfigurationError`
   explicite.
3. **Chargement de `.env`** : utiliser `python-dotenv` uniquement pour le
   confort local, si nécessaire ; les variables déjà présentes dans
   l’environnement doivent rester prioritaires. Ne jamais journaliser les
   valeurs sensibles.
4. **Logs structurés** : créer `logging_config.py` à partir du module standard
   `logging`, avec un formatter JSON minimal contenant au moins `timestamp`,
   `level`, `logger`, `message` et les champs de contexte fournis par l’appelant.
   Prévoir une configuration idempotente pour éviter les handlers dupliqués
   lors des tests ou d’un rechargement.
5. **Exceptions** : créer `exceptions.py` avec une base `MadataError`, puis des
   catégories spécialisées : `ConfigurationError`, `HttpError`,
   `ResponseParsingError` et `FilesystemError`. Les exceptions doivent
   conserver la cause via `raise ... from exc` et exposer un message utile sans
   inclure de secrets.
6. **Périmètre** : ne pas implémenter l’appel World Bank, la persistance JSON
   ni une stratégie de retry dans cette issue. Les futurs adaptateurs utiliseront
   les exceptions et le logger communs.

## Modifications prévues

### 1. `src/madata_platform/exceptions.py`

- Définir la hiérarchie publique des erreurs.
- Ajouter aux erreurs HTTP les informations non sensibles utiles au diagnostic,
  notamment le statut et éventuellement l’URL nettoyée.
- Ajouter un champ ou une structure simple pour l’erreur de parsing afin de
  distinguer réponse invalide, champ absent et type inattendu.
- Encapsuler les erreurs `OSError`/`json.JSONDecodeError` dans
  `FilesystemError` ou `ResponseParsingError` dans les futurs appels, sans
  attraper indistinctement `Exception`.

### 2. `src/madata_platform/config.py`

- Définir `Settings` avec les paramètres nécessaires au sprint 1 : niveau de
  log, destination des logs, répertoire de données, timeout HTTP et URL de base
  World Bank.
- Implémenter la lecture des variables `MADATA_*`, les conversions
  `int`/`Path` et la validation des valeurs non valides ou vides.
- Garantir que deux appels à `load_settings()` ne partagent pas d’état mutable
  implicite et que les tests puissent injecter un environnement isolé.
- Garder les chemins locaux relatifs au répertoire du projet ou les rendre
  explicitement configurables ; ne pas dépendre du répertoire courant sans le
  documenter.

### 3. `src/madata_platform/logging_config.py`

- Ajouter `configure_logging(settings)` et un helper de récupération du logger.
- Produire une ligne JSON par événement, compatible avec la sortie console et
  un fichier si celui-ci est configuré.
- Permettre le contexte structuré via `extra` ou un adaptateur dédié, avec des
  événements de succès et d’échec clairement identifiables.
- Ne pas configurer automatiquement le logging à l’import du package.

### 4. Configuration et documentation

- Remplir `.env.example` avec les noms, exemples sûrs et commentaires, sans
  secrets ni valeurs propres à une machine.
- Mettre à jour `README.md` avec l’ordre recommandé : charger les settings,
  configurer les logs, puis utiliser les clients métier.
- Documenter la hiérarchie d’exceptions et les règles de non-divulgation des
  tokens, headers d’authentification et contenus sensibles.
- Ajouter uniquement la dépendance nécessaire au chargement `.env`; ne pas
  introduire de framework de logging ou de configuration plus lourd.

## Tests à ajouter

### Configuration

- Vérifier les valeurs par défaut documentées.
- Vérifier qu’une variable d’environnement surcharge le défaut.
- Vérifier les conversions de types et les valeurs invalides.
- Vérifier la priorité de l’environnement système sur `.env`.
- Vérifier qu’aucune valeur secrète n’est incluse dans le message d’erreur.

### Logging

- Vérifier qu’un événement produit un JSON parseable avec timestamp, niveau,
  logger et message.
- Vérifier que le contexte métier est présent dans les champs structurés.
- Vérifier que la configuration répétée ne duplique pas les lignes.
- Vérifier le comportement console et fichier sans écrire de log dans le dépôt.

### Exceptions

- Vérifier les relations d’héritage et les attributs utiles de chaque catégorie.
- Vérifier la conservation de la cause (`__cause__`) pour les erreurs
  d’adaptation.
- Vérifier que les messages sont stables, lisibles et non sensibles.

## Critères d’acceptation vérifiables

- Aucun paramètre runtime consommé par le code n’est codé en dur sans défaut
  explicitement documenté.
- Un appel de configuration valide fournit un objet typé et testable.
- Les logs de succès et d’échec sont structurés et exploitables par un humain
  ou un collecteur JSON.
- Les erreurs HTTP, parsing et filesystem sont distinguables sans dépendre d’un
  texte de message fragile.
- Les tests couvrent les défauts, les surcharges d’environnement et le logger.
- `uv run pytest` et `uv run ruff check .` passent.
- Le README et `.env.example` décrivent exactement les variables et commandes
  réellement supportées.
- Aucun secret, dataset, log ou fichier `.env` n’est ajouté au commit.

## Ordre d’implémentation

```text
exceptions.py
      ↓
config.py + tests de configuration
      ↓
logging_config.py + tests de logging
      ↓
.env.example + README
      ↓
tests complets + pytest + Ruff
```

## Dépendances et limites

- **Issue #12** fournit déjà la structure `src/`, `tests/`, `uv` et la politique
  `.env`; il ne faut pas déplacer ces conventions.
- **Issue #13** devra intégrer ces composants dans le client World Bank et
  traduire les erreurs `requests`, parsing JSON et écriture disque vers la
  hiérarchie commune.
- Les retries, métriques, rotation de fichiers et export vers un agrégateur
  distant sont hors périmètre.

## Vérification finale

1. Exécuter `uv run pytest`.
2. Exécuter `uv run ruff check .`.
3. Tester la configuration dans un environnement temporaire avec et sans
   `.env`.
4. Inspecter une sortie de log console et une sortie fichier ; parser chaque
   ligne avec le module JSON standard.
5. Vérifier `git diff --check`, l’absence de secrets et l’absence de fichiers
   générés.
6. Ouvrir une branche dédiée et une PR avec `Closes #11` conformément au
   workflow documenté.
