# Flotmax V2 — Cahier de conception technique

**Version :** 1.0  
**Statut :** Référence de conception — spécification fonctionnelle validée  
**Dépôt :** `Wostilas/Flotmax`  
**Branche de référence :** `main`

## 1. Objet et principes

Flotmax V2 est un moteur générique d'optimisation. Il reçoit des problèmes formalisés, sélectionne un solveur compatible, calcule une solution, la vérifie indépendamment et retourne un résultat normalisé.

Principes structurants :

- Indépendance des applications clientes et de leurs règles métier.
- Séparation entre données, contraintes, objectifs et algorithmes de résolution.
- Les contraintes strictes déterminent les solutions autorisées ; les objectifs classent les solutions autorisées.
- Chaque solveur est isolé derrière un contrat commun.
- Toute solution retournée est soumise à une validation indépendante.
- Compatibilité ascendante de l'API historique.
- Évolution incrémentale, sans réécriture prématurée des algorithmes existants.

Les applications clientes traduisent leurs données métier en modèles génériques. Flotmax ne se connecte pas directement à leurs bases de données et ne prend aucune décision métier à leur place.

## 2. Périmètre et familles de problèmes

Familles envisagées :

| Famille | Exemples | Technologie envisagée |
|---|---|---|
| Flot dans un réseau | Transport de flux sous capacités | Edmonds-Karp existant |
| Affectation | Éléments vers ressources compatibles | OR-Tools CP-SAT |
| Allocation | Distribution de ressources limitées | Programmation linéaire/entière |
| Planification | Tâches, horaires, équipes | CP-SAT |
| Routage | Tournées et itinéraires | OR-Tools Routing |
| Ordonnancement | Opérations sur machines | CP-SAT |

La V2 initiale ne doit pas implémenter toutes ces familles. Le socle générique et un premier solveur Assignment constituent la première cible. L'API historique Max Flow reste disponible.

Hors périmètre du cœur : gestion des utilisateurs métier, commandes, stocks, paiements, persistance métier cliente et application automatique des résultats dans les systèmes clients.

## 3. Architecture logique

Architecture modulaire en couches :

1. **API Gateway** : endpoints, authentification, autorisation et sérialisation.
2. **Request Validation** : validation structurelle et typée.
3. **Optimization Core** : orchestration du traitement.
4. **Problem Registry** : résolution du type de problème vers un solveur compatible.
5. **Solver Interface** : contrat commun.
6. **Solvers** : modules spécialisés et isolés.
7. **Solution Validator** : vérification indépendante des contraintes.
8. **Result Engine** : normalisation, métriques et diagnostics.
9. **Infrastructure** : configuration, journalisation, limites et adaptateurs de bibliothèques.

Flux nominal :

`HTTP → validation → identification → sélection → modélisation → résolution → validation indépendante → métriques → réponse`

Les routes HTTP ne contiennent pas d'algorithmes. Le cœur ne dépend pas de FastAPI, Pydantic ni d'une bibliothèque de solveur.

## 4. Organisation cible des modules

Structure indicative à adapter après audit, et non arborescence à créer aveuglément :

```text
Flotmax/
├── app/
│   ├── api/
│   │   ├── routes/ (legacy.py, optimization.py, health.py)
│   │   ├── schemas/ (common.py, requests.py, responses.py)
│   │   └── dependencies.py
│   ├── core/
│   │   ├── optimization_engine.py
│   │   ├── problem_registry.py
│   │   ├── solver_interface.py
│   │   ├── problem.py
│   │   ├── solution.py
│   │   ├── objectives.py
│   │   ├── constraints.py
│   │   └── exceptions.py
│   ├── solvers/
│   │   ├── max_flow/
│   │   ├── assignment/
│   │   ├── allocation/
│   │   ├── scheduling/
│   │   └── routing/
│   ├── validation/
│   ├── services/
│   └── config/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── regression/
│   ├── scenarios/
│   └── security/
├── main_fastapi.py
├── main.py
├── requirements.txt
├── render.yaml
└── spec.md
```

Règles : un dossier par solveur ; aucun import direct des modèles internes d'un autre solveur ; les dépendances spécialisées restent dans les adaptateurs ; la structure réelle ne sera modifiée qu'après l'audit.

## 5. Modèle de domaine

Objets conceptuels :

- **Problem** : `problem_type`, `problem_version`, `data`, `constraints`, `objectives`, `options`.
- **SolverDescriptor** : nom, version, familles prises en charge, capacités et options.
- **Solution** : valeurs calculées, affectations, éléments non traités et statut.
- **OptimizationResult** : identifiant de demande, type/version du problème, solveur/version, statut, solution, objectifs, métriques, diagnostics et durée.
- **Constraint** : type, catégorie stricte/souple, paramètres.
- **Objective** : type, sens (maximiser/minimiser), poids ou priorité, paramètres.

Les schémas communs restent génériques ; chaque famille possède un schéma de données spécialisé et versionné.

## 6. Contrat commun des solveurs

Chaque solveur doit déclarer ses capacités, vérifier la compatibilité, valider le problème, exécuter la résolution et retourner un résultat structuré.

Interface Python indicative :

```python
from abc import ABC, abstractmethod

class SolverInterface(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @abstractmethod
    def supports(self, problem_type: str, problem_version: str) -> bool:
        ...

    @abstractmethod
    def validate(self, problem) -> None:
        ...

    @abstractmethod
    def solve(self, problem, options):
        ...
```

Le contrat définitif devra aussi normaliser les statuts, les diagnostics, les limites d'exécution et les erreurs. Un solveur ne modifie pas la demande originale, ne lit pas une base cliente, ne gère pas HTTP et ne prétend pas à l'optimalité sans preuve.

## 7. Registre et orchestration

Le registre associe explicitement un type/version de problème à un ou plusieurs solveurs compatibles. Il rejette les types inconnus, les versions non prises en charge et les choix explicites de solveur incompatibles. Il ne doit pas devenir un ensemble de conditions métier.

Séquence de l'Optimization Core :

1. Créer un identifiant de demande.
2. Valider le schéma générique.
3. Identifier type et version.
4. Résoudre le solveur dans le registre.
5. Exécuter la validation spécialisée.
6. Construire le contexte de résolution et appliquer les limites.
7. Exécuter le solveur.
8. Valider indépendamment toute solution candidate.
9. Recalculer les métriques et objectifs depuis la solution validée.
10. Construire la réponse normalisée.

Les erreurs de validation, d'incompatibilité, de timeout et d'exécution restent distinctes des statuts mathématiques.

## 8. Contraintes et objectifs

### 8.1 Contraintes strictes et souples

Les contraintes strictes (hard constraints) définissent l'ensemble des solutions autorisées : capacité, disponibilité, unicité, compatibilité, limites temporelles. Elles ne peuvent jamais être relâchées pour améliorer un score.

Les contraintes souples (soft constraints) expriment des préférences : équilibre, préférence de ressource, réduction de déplacement. Elles sont représentées par des pénalités ou des objectifs secondaires.

Une contrainte inconnue ou non prise en charge doit être rejetée explicitement, jamais ignorée silencieusement.

### 8.2 Objectifs multicritères

Deux stratégies :

- **Somme pondérée** : combinaison de fonctions d'objectif normalisées.
- **Lexicographique** : optimisation successive selon un ordre de priorité.

Pour une somme pondérée :

`F(x) = Σ w_k f_k(x)`

Le sens de chaque objectif (maximisation/minimisation), sa normalisation et ses bornes doivent être documentés. Pour CP-SAT, les coefficients doivent être entiers : une mise à l'échelle contrôlée est nécessaire pour les poids décimaux.

Une solution `FEASIBLE` n'est pas une preuve d'optimalité. Si l'optimisation secondaire est appliquée à une solution réalisable mais non optimale, le résultat doit conserver cette qualification.

## 9. Solveur Assignment — première extension

### 9.1 Technologie

Google OR-Tools CP-SAT est la technologie proposée pour l'affectation combinatoire discrète. Sa version devra être fixée et testée dans l'environnement de déploiement avant adoption.

### 9.2 Modèle générique

Soient (I) les éléments à affecter et (J) les ressources. La variable binaire (x_{ij}) vaut 1 si l'élément (i) est affecté à la ressource (j).

`x_ij ∈ {0,1}`

Affectation au plus une fois :

`Σ(j∈J) x_ij ≤ 1`

Capacité :

`Σ(i∈I) q_i x_ij ≤ C_j`

Éligibilité : si le couple (i,j) est interdit, imposer `x_ij = 0`.

Les données `item`, `resource`, `capacity_required` sont des concepts génériques, sans sémantique Mietsena dans le moteur.

### 9.3 Indivisibilité

Dans le profil de problème retenu pour Mietsena, chaque commande est indivisible : elle est attribuée intégralement à une seule ressource ou reste non affectée. La contrainte d'unicité et les variables binaires doivent garantir cette propriété.

## 10. Objectif de référence commandes/volume

Pour le cas d'affectation de référence :

- (N) : nombre total d'éléments ;
- (P) : volume total ;
- (A) : nombre d'éléments affectés ;
- (Q) : volume affecté.

`Score = α(A/N) + β(Q/P)`, avec `α + β = 1`.

Valeurs par défaut proposées : `α = 0,5`, `β = 0,5`. Les poids sont configurables.

Cas limites : si N ou P est nul, la composante correspondante est définie explicitement comme non applicable ou traitée par une règle versionnée ; aucune division par zéro. Si les deux sont nuls, retourner un résultat sans score numérique trompeur. Les poids sont validés. Le score est recalculé par le Result Engine depuis les métriques vérifiées.

## 11. Préservation de Max Flow

Le solveur historique Max Flow est maintenu séparément de CP-SAT. Les fonctions `bfs()` et `ford_fulkerson()` et l'endpoint `POST /process_data/` ne doivent pas être supprimés ni voir leur contrat modifié sans décision explicite et tests de non-régression.

Contrat historique connu à confirmer pendant l'audit :

- entrée : `graph`, `nodes`, `source`, `sink` ;
- sortie : `max_flow`, `steps`, `residual`, `flows`.

Stratégie privilégiée : créer un adaptateur qui appelle l'implémentation historique, sans déplacer ni réécrire l'algorithme lors de la première étape. Toute extraction ultérieure doit être justifiée par les dépendances observées et validée séparément.

## 12. API et versionnement

Routes historiques à préserver : `GET /`, `GET /health`, `POST /process_data/` (inventaire à confirmer par audit).

Nouvel endpoint cible :

`POST /api/v1/optimization/solve`

Demande conceptuelle :

```json
{
  "problem_type": "assignment",
  "problem_version": "1.0",
  "solver": {"name": "cp_sat", "time_limit_seconds": 30},
  "data": {},
  "constraints": {},
  "objectives": {
    "primary": {"type": "weighted_sum", "weights": {}},
    "secondary": {"strategy": "configurable", "criteria": []}
  },
  "options": {}
}
```

Réponse conceptuelle :

```json
{
  "request_id": "example-001",
  "status": "OPTIMAL",
  "problem_type": "assignment",
  "problem_version": "1.0",
  "solver": {"name": "cp_sat", "version": "configured-version"},
  "objective_score": 0.75,
  "metrics": {},
  "solution": {},
  "diagnostics": {"execution_time_ms": 120}
}
```

Ces exemples ne sont pas encore des contrats Pydantic définitifs. Les schémas exacts seront définis par famille de problème. Distinguer version API, version du modèle de problème, version Flotmax et version du solveur.

Codes HTTP indicatifs : 200 résultat de résolution (y compris INFEASIBLE), 400 requête mal formée, 401 non authentifié, 403 interdit, 404 ressource/type inexistant, 422 données/modèle invalides, 429 limite de débit, 500 erreur interne, 503 service/solveur indisponible.

## 13. Statuts et erreurs

Statuts de résolution :

- `OPTIMAL` : optimalité démontrée.
- `FEASIBLE` : solution valide trouvée, optimalité non démontrée.
- `INFEASIBLE` : aucune solution ne respecte les contraintes.
- `UNKNOWN` : résultat non déterminé dans le temps disponible.

Erreurs techniques distinctes : `INVALID_REQUEST`, `INVALID_DATA`, `UNSUPPORTED_PROBLEM`, `UNSUPPORTED_SOLVER`, `SOLVER_UNAVAILABLE`, `SOLVER_TIMEOUT`, `SOLVER_FAILURE`, `VALIDATION_FAILURE`, `RESOURCE_LIMIT`.

Ne jamais convertir une erreur technique en solution, ni présenter une solution rejetée par le validateur.

## 14. Validation indépendante

Le validateur vérifie la structure de la solution, les identifiants, les contraintes strictes, les métriques et la cohérence des objectifs. Il ne doit pas se limiter à faire confiance au statut du solveur.

Pour Assignment : unicité d'affectation, capacités, éligibilité, liste des non-affectés et indivisibilité.

Pour Max Flow : conservation du flux, limites de capacité, cohérence des flots et du réseau résiduel.

Toute solution invalide est rejetée, journalisée et ne doit pas être renvoyée comme résultat valide.

## 15. Sécurité et maîtrise des ressources

Exigences :

- authentification des applications clientes (clé API ou jeton interservices à choisir après analyse du déploiement) ;
- autorisation et isolation des clients ;
- TLS en production ;
- validation stricte des entrées ;
- limites de taille, variables, contraintes, temps et mémoire ;
- limitation du débit et des calculs simultanés ;
- secrets uniquement dans la configuration sécurisée ;
- journaux sans données métier sensibles ;
- aucune persistance métier par défaut.

L'exécution initiale peut être synchrone pour les problèmes de taille maîtrisée, avec timeout. Une file de tâches et des workers pourront être étudiés ultérieurement pour les calculs longs ; ce n'est pas un prérequis de V2.0.

## 16. Observabilité et diagnostics

Chaque demande doit fournir un identifiant de corrélation et enregistrer au minimum : type/version du problème, solveur/version, statut, durée, compteurs disponibles (variables/contraintes), erreurs et avertissements.

Les journaux doivent permettre le diagnostic sans exposer les données sensibles. Les métriques spécifiques aux solveurs sont ajoutées sans casser le schéma commun.

## 17. Tests et assurance qualité

### Tests unitaires
Registre, interface, orchestration, validateurs, calcul des objectifs, normalisation des résultats.

### Tests Max Flow
Graphe simple, absence de chemin, chemins multiples, arcs opposés, arcs résiduels, capacités nulles/élevées, données invalides et non-régression de l'API.

### Tests Assignment
Affectation normale, capacité insuffisante, élément trop volumineux, indisponibilité, incompatibilité, aucun candidat, aucun élément affectable, objectifs conflictuels, timeout et statut FEASIBLE.

### Tests du validateur
Injecter des solutions incorrectes pour confirmer leur rejet.

### Tests d'intégration et sécurité
Parcours HTTP complet, authentification, autorisation, taille excessive, paramètres inconnus, timeout et concurrence.

La réussite des tests Assignment ne suffit pas : toute version doit réussir les tests de non-régression Max Flow. Les tests devront être exécutés et leurs résultats documentés ; aucun résultat de test n'est présumé dans ce document.

## 18. Déploiement et configuration

Conserver la compatibilité avec le déploiement conteneurisé Render existant, sous réserve de vérification lors de l'audit. Déclarer et verrouiller les dépendances. Ajouter OR-Tools uniquement avec le solveur Assignment, après vérification de la compatibilité Python, du système et du build Render.

Externaliser : environnement, port, CORS si nécessaire, authentification, limites de calcul, timeout, journalisation et paramètres des solveurs. Les endpoints de santé doivent distinguer disponibilité API et disponibilité des solveurs.

## 19. Intégration de référence Mietsena

Mietsena prépare les données métier et les transforme en éléments, ressources, capacités et compatibilités génériques. Flotmax calcule l'affectation et retourne une simulation.

Mietsena reste responsable de :
- sélectionner les commandes éligibles ;
- déterminer le nombre réel de colis par commande ;
- connaître les livreurs, capacités et zones ;
- présenter la simulation ;
- faire confirmer l'affectation ;
- enregistrer les changements dans sa propre base.

Flotmax reste responsable de :
- valider le modèle transmis ;
- appliquer les contraintes fournies ;
- optimiser les affectations ;
- garantir l'indivisibilité exprimée dans le problème ;
- vérifier et retourner la solution.

Une simulation ne modifie aucune commande. La confirmation est faite côté Mietsena dans une transaction qui revérifie éligibilité, capacité disponible, absence de double affectation et droits de l'utilisateur.

## 20. Stratégie de migration

1. Auditer le dépôt et documenter l'état de référence.
2. Établir les tests de non-régression Max Flow.
3. Introduire les abstractions sans modifier le comportement historique.
4. Ajouter un adaptateur Max Flow.
5. Ajouter l'API versionnée.
6. Ajouter Assignment/CP-SAT comme module distinct.
7. Exécuter tests unitaires, intégration, sécurité et non-régression.
8. Déployer progressivement et surveiller.

Aucune suppression, réécriture de `bfs()` / `ford_fulkerson()` ou modification du contrat historique sans validation explicite.

## 21. Découpage des versions

### V2.0 — Socle générique
Contrat des solveurs, registre, moteur central, modèles communs, validateur, Result Engine, adaptateur Max Flow et API versionnée. Critère central : l'API historique continue de fonctionner.

### V2.1 — Assignment
CP-SAT, contraintes d'affectation et de capacité, indivisibilité, objectifs multicritères, validation et scénarios de test.

### V2.x — Extensions
Allocation, planification, routage et ordonnancement, chaque famille avec ses modèles, contraintes, objectifs et tests.

## 22. Décisions à confirmer par l'audit

| Sujet | Orientation proposée |
|---|---|
| API | FastAPI conservé |
| Validation | Pydantic |
| Max Flow | Edmonds-Karp historique conservé |
| Assignment | OR-Tools CP-SAT |
| Routing | OR-Tools Routing |
| Échange | REST/JSON |
| Déploiement | Docker/Render |
| Exécution initiale | Synchrone avec limites |
| Asynchrone | Évolution ultérieure |
| Persistance | Non requise pour le cœur initial |
| Authentification | Interservices sécurisée |

Ces orientations ne sont pas des changements déjà réalisés. Elles doivent être confrontées au code, aux dépendances et aux contraintes réelles du dépôt.

## 23. Critères de validation technique

La réalisation est acceptable lorsque :
1. l'API historique reste opérationnelle ;
2. les fonctions historiques sont préservées ;
3. le cœur ne contient aucune règle métier cliente ;
4. le registre sélectionne les solveurs compatibles ;
5. les demandes invalides sont rejetées ;
6. les contraintes strictes sont respectées ;
7. les objectifs sont correctement évalués ;
8. chaque solution est validée indépendamment ;
9. les statuts d'optimalité sont exacts ;
10. les limites et timeouts sont contrôlés ;
11. les communications sont sécurisées ;
12. les tests de non-régression réussissent ;
13. le déploiement est vérifié.

## 24. Prochaine étape

Réaliser l'audit technique de `Wostilas/Flotmax`, branche `main`, sans modifier le code. Livrables attendus :

- inventaire des fichiers et responsabilités ;
- analyse des dépendances et environnements ;
- analyse des tests et couverture des comportements critiques ;
- état de l'API et de la compatibilité ;
- écarts entre l'existant et la cible ;
- risques et plan de migration ordonné.

**Aucune modification du code applicatif n'est autorisée pendant l'audit.**
