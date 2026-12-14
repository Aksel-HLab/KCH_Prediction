# Prédire le Nasdaq Korea Technology Index : le marché coréen de la tech est-il efficient ?

---

# 1. Informations sur le projet

- **Titre du projet :** Prédiction du rendement quotidien du Nasdaq Korea Technology Index (NQKR10)
- **Nom du groupe :** Korean Chip Hedge (KCH)
- **Membres du groupe :**
  - Étudiant 1 – Kostovic Lazar
  - Étudiant 2 – Chammam Maher
  - Étudiant 3 – Hireche Aksel

- **Cours :** AI In Finance
- **Enseignants :** Nicolas De Roux & Mohamed EL FAKIR
- **Date de rendu :** 5/12/2026

---

# 2. Description du projet

Le Nasdaq Korea Technology Index (NQKR10) suit les grandes valeurs technologiques coréennes, dominées par les semi-conducteurs (Samsung Electronics, SK Hynix). L'hypothèse d'efficience des marchés dit que les prix intègrent déjà toute l'information disponible : le rendement du lendemain ne devrait donc pas être prévisible mieux que par une prévision nulle.

Le marché coréen offre un cas intéressant pour tester cette hypothèse : il ferme avant l'ouverture de Wall Street, il est très lié au cycle mondial des semi-conducteurs, et il a ses propres jours fériés, pendant lesquels les marchés américains continuent d'évoluer. Si une partie de l'information américaine n'est intégrée qu'avec retard dans les prix coréens, elle devrait laisser une trace prévisible.

Le projet intéresse les gérants et traders exposés à la tech asiatique, ainsi que la recherche sur l'efficience des marchés : un signal faible mais significatif montre où et quand l'information circule lentement, et il faut alors vérifier d'où il vient avant de le croire exploitable.

---

# 3. Objectif du projet

Obtenir la meilleure prévision possible du log-rendement du NQKR10 du lendemain, puis mesurer si elle bat significativement la prévision nulle (baseline naïve) sur une période jamais utilisée pour construire le modèle.

Une solution réussie :
- a un R² hors échantillon positif par rapport à la prévision zéro sur le test (2024 à octobre 2026) ;
- est significativement meilleure que la prévision zéro selon le test de Diebold-Mariano ;
- repose sur des choix (features, modèles, réglages, combinaison) tous arrêtés avant de regarder le test.

Les comparaisons entre modèles ne sont pas un but en soi : elles servent à justifier chaque décision.

---

# 4. Définition de la tâche

- **Type de tâche :** régression sur série temporelle (prévision à un jour). Une classification de la tendance (hausse/baisse à 1, 7 et 30 jours) a aussi été explorée, puis écartée.
- **Variables d'entrée :** rendements passés de l'indice, mesures de volatilité (glissantes, EWMA, ARCH, GARCH, GJR-GARCH), indicateurs techniques (RSI, MACD, écarts aux moyennes mobiles exponentielles, asymétrie), volume du KOSPI, indices de marché construits par l'équipe (MSI) à partir de séries Yahoo Finance (tech américaine, Asie, stress, matières premières, crypto, rattrapage des semi-conducteurs américains), et probabilités des états de marché d'un modèle de Markov caché (HMM). Toutes sont connues à la clôture de la veille.
- **Variable cible :** log-rendement quotidien du NQKR10, r(t) = ln(P(t) / P(t-1)).
- **Métriques d'évaluation :** R² hors échantillon par rapport à la prévision zéro, RMSE, MAE, taux de bonne direction, test de Diebold-Mariano (erreurs HAC), test de Pesaran-Timmermann.

---

# 5. Description des données

## Vue d'ensemble

- **Nombre d'observations :** 6 566 clôtures du 30 mars 2001 au 30 octobre 2026. Après construction des features : 4 988 jours de train (mai 2001 à décembre 2020), 773 de validation (2021 à 2023) et 734 de test (janvier 2024 à octobre 2026).
- **Nombre de features :** 32 construites dans la version finale, dont 24 utilisées par au moins un modèle retenu (et plus d'une quarantaine testées dans les explorations).
- **Variable cible :** log-rendement du NQKR10 du jour.
- **Sources :**
  - [FRED, série NASDAQNQKR10](https://fred.stlouisfed.org/series/NASDAQNQKR10) : clôture quotidienne de l'indice (FRED ne fournit ni ouverture, ni plus haut, ni plus bas, ni volume) ;
  - [Yahoo Finance](https://finance.yahoo.com) (bibliothèque `yfinance`) : indices et actions américains et asiatiques, VIX et VXN, matières premières, bitcoin, taux de change du won, volume du KOSPI.

## Description des features

| Feature | Description | Type |
|------|------|------|
| `lag_1` à `lag_5` | Rendements des 5 dernières séances (le « socle » commun à tous les modèles) | Numérique |
| `cumul_5`, `cumul_21` | Rendement cumulé sur 5 et 21 séances | Numérique |
| `abs_r`, `vol_5`, `vol_21`, `vol_60`, `ratio_vol` | Amplitude de la veille, volatilités glissantes et leur rapport | Numérique |
| `ewma_vol`, `arch_vol`, `garch_vol`, `gjr_vol` | Volatilité prévue par EWMA, ARCH(1), GARCH(1,1) et GJR-GARCH(1,1), estimés sur le train | Numérique |
| `rsi_14`, `macd`, `macd_histogramme`, `ecart_ema_12`, `ecart_ema_26`, `skew_21` | Indicateurs techniques et asymétrie sur 21 jours | Numérique |
| `volume_variation`, `volume_vs_moyenne_20` | Volume du KOSPI : variation et écart à sa moyenne sur 20 jours | Numérique |
| `MSI_TECH`, `MSI_ASIA`, `MSI_STRESS`, `MSI_STRESS_CHOC`, `MSI_COMMODITIES`, `MSI_CRYPTO_ret`, `MSI_CRYPTO_vol` | Indices de marché de l'équipe : première composante d'une ACP (estimée sur le train) par famille de séries | Numérique |
| `MSI_SEMI_RATTRAPAGE` | Rattrapage des semi-conducteurs américains : mouvement des semi-conducteurs américains pendant les jours fériés coréens, que le NQKR10 n'a pas encore intégré | Numérique |
| `etat_agite`, `etat_crise` | Probabilités des états de marché d'un HMM à 3 états (explorations uniquement) | Numérique (probabilité) |

## Variable cible

`cible` = log-rendement du NQKR10 du jour t. C'est une variable continue, de moyenne proche de zéro (0,045 % par jour sur le train et la validation) : une prévision nulle est donc une référence très difficile à battre.

## Types de données

Toutes les données sont des **séries temporelles quotidiennes** numériques. Le calendrier de référence est celui de la bourse coréenne. Les séries américaines clôturent après Séoul : une valeur américaine datée du jour d n'est utilisée qu'à partir du lendemain. Toutes les features sont décalées d'un jour (`.shift(1)`), si bien que la prévision du jour t n'utilise que l'information connue à la clôture de t-1.

## Distribution des données

Statistiques calculées sur le train seul (2001-2020) :

- Volatilité annualisée d'environ 34 %, nettement plus élevée en 2001, en 2008 et en 2020.
- Queues épaisses : kurtosis en excès de 9,4 (0 pour une loi normale), normalité rejetée (Jarque-Bera).
- Prix non stationnaire, rendements stationnaires (ADF et KPSS concordants).
- Volatilité en grappes : forte autocorrélation des rendements au carré (test ARCH-LM), alors que les rendements eux-mêmes sont presque sans autocorrélation.
- Effet de levier : une baisse augmente davantage la volatilité future qu'une hausse (corrélation entre r(t) et r²(t+k) jusqu'à −0,11), d'où le GJR-GARCH.
- Le HMM distingue trois états : calme (56 % des séances du train), agité (37 %) et crise (7 %).

## Qualité des données

- 110 valeurs manquantes dans la série FRED (jours fériés le plus souvent), aucune date dupliquée, aucun prix négatif.
- 300 jours où le prix FRED reste figé : ce sont des jours fériés coréens, le rendement y vaut 0. Ils sont gardés (la prévision doit être faite chaque jour) mais exclus du HMM et du calcul de la direction.
- Rendements extrêmes (au-delà de 5 écarts-types, par exemple en octobre 2008) : signalés et conservés, car ils font partie du risque réel.
- Les séries Yahoo commencent à des dates différentes (bitcoin en 2014) : chaque modèle ne garde que les lignes où ses propres features existent.

---

# 6. Prétraitement des données

1. **Rendements logarithmiques** : la cible est stationnaire et additive dans le temps, contrairement au prix.
2. **Découpage temporel** : train jusqu'à fin 2020, validation 2021-2023, test 2024 à octobre 2026, sans mélange. Un découpage aléatoire ferait entrer le futur dans l'entraînement.
3. **Décalage d'un jour de toutes les features** et décalage supplémentaire des séries américaines : aucune information postérieure à la clôture de la veille n'entre dans la prévision.
4. **Ajustements sur le train uniquement** : standardisations, ACP des indices MSI, modèles GARCH et HMM sont estimés sur le train, puis appliqués tels quels à la validation et au test.
5. **Valeurs manquantes** : les lignes sans historique suffisant (fenêtres glissantes, séries Yahoo plus courtes) sont retirées, modèle par modèle.
6. **Feature engineering** : volatilités et modèles GARCH (la variance est prévisible même si la moyenne l'est peu), indices MSI (résumer des familles de séries corrélées en une seule variable), MSI_SEMI (information américaine que le marché coréen n'a pas encore pu intégrer pendant ses jours fériés), états HMM (régimes de marché).
7. **Sélection des features par wrapper** : pour chaque modèle, sélection avant (*forward*) des groupes de features qui réduisent l'erreur en validation croisée temporelle sur le train. Sans sélection, le bruit l'emporte : sur le test, la Ridge passe de −0,37 % (rendements passés seuls) à −3,24 % avec toutes les features, puis à +0,46 % avec les features sélectionnées.

---

# 7. Approche de modélisation

## Modèles retenus

- **AR(1)** : le modèle linéaire de séries temporelles. SARIMA (pas de saisonnalité hebdomadaire significative) et AR-GJR-GARCH (même moyenne que l'AR(1)) ont été écartés.
- **Ridge** : régression linéaire pénalisée, sur 21 features.
- **Random Forest** : forêt d'arbres peu profonds, sur 13 features.
- **SVR** : régression à vecteurs de support à noyau gaussien, sur 11 features.
- **Macro Random Forest** (Goulet Coulombe, 2024) : une forêt dont chaque feuille contient une régression linéaire ; les coefficients des rendements passés et de MSI_SEMI varient selon l'état du marché.
- **Combinaisons** des cinq modèles : moyenne simple, pondération dynamique (inverse de l'erreur récente), et **combinaison par état HMM**.

**Modèle final : la combinaison par état HMM.** Le HMM distingue trois états de marché (calme, agité, crise). Pour chaque état, on retient le modèle de plus faible erreur sur les prévisions *out-of-fold* du train : Ridge pour l'état calme, Macro Random Forest pour l'état agité, SVR pour l'état de crise. Chaque jour, la prévision finale est la moyenne de ces trois modèles, pondérée par la probabilité filtrée de chaque état (connue à la clôture de la veille). Sur le test, les poids moyens sont de 56 % pour la Macro Random Forest, 28 % pour le SVR et 16 % pour la Ridge ; l'AR(1) et la Random Forest n'interviennent pas.

Écartés après les explorations : Lasso (aucune feature gardée), Gradient Boosting (réglage en butée, boosting neutralisé), réseau de neurones (surapprentissage), prévision directe par le HMM, classifieurs de tendance, deep learning (voir l'ouverture).

## Stratégie de modélisation

- **Référence** : la prévision nulle (baseline naïve), et la moyenne historique en complément.
- **Choix de chaque modèle d'après ses spécificités** : chaque modèle est gardé seulement si ce qui le distingue apporte quelque chose de mesurable (par exemple la saisonnalité du SARIMA, testée puis rejetée).
- **Réglage des hyperparamètres** sur le train par validation croisée temporelle (`TimeSeriesSplit`, 5 plis) : `RidgeCV`, `GridSearchCV` pour la Random Forest et le SVR, grille manuelle pour la Macro Random Forest. Un réglage au bord de sa grille est signalé.
- **Combinaisons apprises sans fuite** sur des prévisions *out-of-fold* du train.
- **Modèle final** : la méthode de combinaison qui a la plus faible erreur sur la validation. Toutes les configurations sont arrêtées avant le test, qui n'est utilisé qu'une fois.

## Métriques d'évaluation

- **R² hors échantillon vs zéro** = 1 − Σ(erreur²) / Σ(r²). Positif = meilleur que la prévision nulle. C'est la mesure standard en prévision de rendements, où les R² utiles sont de l'ordre de 1 %.
- **RMSE et MAE** : l'erreur en points de pourcentage, la MAE étant moins sensible aux jours extrêmes.
- **Direction** : part des jours où le signe est bien prévu, avec le test de Pesaran-Timmermann.
- **Diebold-Mariano** (erreurs standard HAC) : l'écart d'erreur avec la prévision zéro, ou avec un autre modèle, est-il significatif ?

## Résultats sur le test (2024 à octobre 2026)

| Modèle | R² vs zéro | p-valeur Diebold-Mariano vs zéro |
|------|------|------|
| **Combinaison par état HMM (modèle final)** | **1,00 %** | **0,025** |
| Macro Random Forest | 1,27 % | 0,047 |
| Moyenne simple | 0,54 % | 0,067 |
| Ridge (meilleur modèle seul sur la validation) | 0,50 % | 0,451 |
| Moyenne historique | 0,15 % | 0,151 |
| AR(1) | −0,16 % | 0,320 |

Le modèle final bat significativement la prévision nulle (Diebold-Mariano, p = 0,025), à la limite de la significativité contre la moyenne historique (p = 0,054). La Macro Random Forest seule fait mieux sur le test, mais le modèle final reste celui choisi sur la validation : changer après coup reviendrait à choisir sur le test. La direction n'est pas mieux prévue (49 % de bonnes directions, Pesaran-Timmermann non significatif).

Aucun modèle sans features n'a de R² positif sur le test (de −0,37 % à −0,01 %). Le pire d'entre eux, la Macro Random Forest sur les seuls rendements passés (−0,01 %), est battu de +1,01 point par le modèle final, mais cet écart n'est pas significatif (p-valeur Diebold-Mariano = 0,24).

**D'où vient le gain ?** Environ 83 % du R² du modèle final (et 91 % de l'écart avec le pire modèle sans features) vient des 36 lendemains de jours fériés coréens du test, soit 5 % des séances, grâce à MSI_SEMI. Pendant ces fériés, Wall Street continue de coter alors que FRED recopie le prix de la veille. Le modèle prévoit donc mieux le rattrapage de la série FRED, mais personne ne peut acheter l'indice à un prix figé : cet alpha potentiel n'est pas économiquement réalisable. Hors fériés, il ne reste que +0,17 % de R² : le NQKR10 se comporte presque comme un marché efficient. Avant de croire un R², il faut savoir d'où il vient.

---

# 8. Structure du dépôt

```
.
├── README.md
├── requirements.txt
├── selected_approach/
│   └── V4 Prédiction NQKR10.ipynb    # version finale : données, features, modèles retenus, combinaison, test
├── notebooks/
│   └── Explorations NQKR10.ipynb     # tout ce qui a été étudié et testé (sans le test)
├── src/
│   └── telecharger_donnees.py        # copie figée des données brutes dans data/
├── data/                             # données brutes (FRED et Yahoo Finance)
└── docs/
    └── Présentation NQKR10.pptx      # présentation finale
```

- **`selected_approach/`** : le notebook final, celui à lire en premier. Il ne garde que ce qui sert à la prédiction, et c'est le seul à utiliser le test.
- **`notebooks/`** : le notebook d'explorations. Partie A : exploration des données, validation des features et première version des modèles (dont le Random Forest Classifier de tendance et les variables d'état du HMM). Partie B : expériences qui ont justifié chaque choix (features, modèles linéaires et non linéaires, régimes, wrapper, analyse des erreurs). Partie C : ouverture sur le deep learning et l'apprentissage de features, qui montre la limite imposée par la quantité et la diversité des données.
- **`src/`** : script qui télécharge les séries brutes dans `data/`. Les notebooks téléchargent eux-mêmes leurs données ; ce script garde seulement une copie figée.
- **`docs/`** : la présentation.

---

# 9. Installation

Python 3.11 ou plus récent (testé avec Python 3.13).

```bash
git clone https://github.com/Aksel-HLab/KCH_Prediction.git
cd KCH_Prediction
pip install -r requirements.txt
jupyter notebook
```

Les notebooks téléchargent les données depuis FRED et Yahoo Finance : une connexion internet est nécessaire. Le notebook final tourne en quelques minutes ; le notebook d'explorations prend une à deux heures, surtout à cause des expériences et de la section deep learning. PyTorch ne sert qu'à cette dernière.

Pour enregistrer une copie des données brutes :

```bash
python src/telecharger_donnees.py
```
