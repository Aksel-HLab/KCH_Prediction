"""Télécharge les données brutes du projet et les enregistre dans data/.

Les notebooks téléchargent eux-mêmes leurs données : ce script sert seulement à garder une copie
figée des séries (FRED et Yahoo Finance changent parfois leurs historiques).

Usage, depuis la racine du dépôt :
    python src/telecharger_donnees.py
"""
from pathlib import Path

import pandas as pd
import yfinance as yf

START, END = '2000-01-01', '2026-10-31'
DOSSIER = Path(__file__).resolve().parent.parent / 'data'

# Indice étudié : Nasdaq Korea Technology Index (clôture quotidienne seulement)
FRED = 'NASDAQNQKR10'

# Séries Yahoo Finance utilisées pour les features
YAHOO = {
    # Indices MSI
    'NASDAQ': '^NDX', 'SOX': '^SOX', 'NIKKEI': '^N225', 'TAIWAN': '^TWII', 'KOSPI': '^KS11',
    'VIX': '^VIX', 'VXN': '^VXN', 'CUIVRE': 'HG=F', 'ARGENT': 'SI=F', 'WTI': 'CL=F', 'BTC': 'BTC-USD',
    # MSI_SEMI : semi-conducteurs américains
    'MICRON': 'MU', 'APPLIED': 'AMAT', 'LAM': 'LRCX', 'KLA': 'KLAC', 'TSMC': 'TSM', 'NVIDIA': 'NVDA', 'TEXAS': 'TXN',
    # Macro coréenne (expériences) : taux de change du won
    'USDKRW': 'KRW=X', 'JPYKRW': 'JPYKRW=X',
    # Panel d'indices (ouverture deep learning)
    'HANG_SENG': '^HSI', 'SHANGHAI': '000001.SS', 'SP500': '^GSPC',
}


def main():
    DOSSIER.mkdir(exist_ok=True)

    url = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={FRED}&cosd={START}&coed={END}'
    nqkr10 = pd.read_csv(url, index_col=0, parse_dates=True, na_values='.')
    nqkr10.to_csv(DOSSIER / 'nqkr10_fred.csv')
    print(f'NQKR10 : {nqkr10.notna().sum().iloc[0]} clôtures')

    brut = yf.download(list(YAHOO.values()), start=START, end='2026-11-01', auto_adjust=False, progress=False)
    noms = {v: k for k, v in YAHOO.items()}
    clotures = brut['Close'].rename(columns=noms)
    clotures.to_csv(DOSSIER / 'yahoo_clotures.csv')
    brut['Volume'][['^KS11']].rename(columns={'^KS11': 'KOSPI'}).to_csv(DOSSIER / 'yahoo_volume_kospi.csv')
    print('Yahoo : première date par série')
    print(clotures.apply(lambda s: s.first_valid_index()).to_string())


if __name__ == '__main__':
    main()
