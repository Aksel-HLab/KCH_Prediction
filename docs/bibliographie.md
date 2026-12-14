# Bibliographie

## Feature engineering et modélisation

- Goulet Coulombe, P. (2024). The macroeconomy as a random forest. *Journal of Applied Econometrics*, 39(3), 401–421. https://doi.org/10.1002/jae.3030

- Elliott, G. et Timmermann, A. (2005). Optimal forecast combination under regime switching. *International Economic Review*, 46(4), 1081–1102. https://doi.org/10.1111/j.1468-2354.2005.00361.x
  Fonde notre combinaison par état de marché : les poids de combinaison des prévisions y dépendent de la probabilité d'un régime latent, ce que nous faisons avec les états estimés par le HMM.

- Park, E. W. (2023). Principal component analysis and hidden Markov model for forecasting stock returns. Prépublication *arXiv*:2307.00459. https://arxiv.org/abs/2307.00459
  Combine une ACP sur des variables de marché et un HMM, puis pondère les prévisions par les probabilités d'appartenance à chaque état, ce qui inspire notre utilisation des probabilités filtrées du HMM pour combiner les modèles selon l'état du marché.

## Évaluation

- Diebold, F. X. et Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics*, 13(3), 253–263. https://doi.org/10.1080/07350015.1995.10524599
  Propose un test de l'hypothèse nulle d'égale précision prédictive de deux prévisions concurrentes, fondé sur la différence de leurs pertes, qui permet d'établir si les écarts de R², de RMSE ou de MAE observés entre deux modèles sont statistiquement significatifs.

- Campbell, J. Y. et Thompson, S. B. (2008). Predicting excess stock returns out of sample: can anything beat the historical average? *Review of Financial Studies*, 21(4), 1509–1531. https://doi.org/10.1093/rfs/hhm055
  Distingue la significativité statistique de la significativité économique de la prévisibilité des rendements, et montre qu'un R² hors échantillon faible peut correspondre à un gain économique notable pour un investisseur moyenne-variance.
