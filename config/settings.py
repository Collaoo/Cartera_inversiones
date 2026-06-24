import os
from dotenv import load_dotenv

load_dotenv()

PORTFOLIO_TARGET = {
    'tech': 0.36,
    'emerging': 0.14,
    'etf': 0.30,
    'fixed': 0.10,
}

REBALANCE_THRESHOLD = 0.05

TECH_SYMBOLS = ['NVDA', 'GOOGL', 'PLTR', 'AMD', 'TSM', 'ORCL', 'AVGO']
EMERGING_SYMBOLS = ['BABA', 'TCEHY', 'BYDDY', 'SSNLF', '000660.KS', 'PBR', 'EMBJ']
ETF_SYMBOLS = ['VOO', 'VXUS']
FIXED_SYMBOLS = ['BND', 'SHY']

TECH_WEIGHTS = {
    'GOOGL': 0.3000,
    'TSM':   0.3000,
    'PLTR':  0.2181,
    'NVDA':  0.0864,
    'AVGO':  0.0555,
    'ORCL':  0.0200,
    'AMD':   0.0200,
}

EMERGING_WEIGHTS = {
    '000660.KS': 0.3000,
    'EMBJ':      0.2800,
    'SSNLF':     0.2368,
    'PBR':       0.1232,
    'BYDDY':     0.0200,
    'BABA':      0.0200,
    'TCEHY':     0.0200,
}

CATEGORY_MAP = {}
for symbol in TECH_SYMBOLS:
    CATEGORY_MAP[symbol] = 'tech'
for symbol in EMERGING_SYMBOLS:
    CATEGORY_MAP[symbol] = 'emerging'
for symbol in ETF_SYMBOLS:
    CATEGORY_MAP[symbol] = 'etf'
for symbol in FIXED_SYMBOLS:
    CATEGORY_MAP[symbol] = 'fixed'

IB_ACCOUNT_ID = os.getenv('IB_ACCOUNT_ID')
IB_CLIENT_ID = int(os.getenv('IB_CLIENT_ID', '1'))
IB_HOST = os.getenv('IB_HOST', '127.0.0.1')
IB_PORT = int(os.getenv('IB_PORT', '7497'))

GSHEET_NAME = os.getenv('GSHEET_NAME', 'Mi Cartera IB')
GSHEET_CREDENTIALS = os.getenv('GSHEET_CREDENTIALS', 'credentials.json')

GMAIL_SENDER = os.getenv('GMAIL_SENDER')
GMAIL_PASSWORD = os.getenv('GMAIL_PASSWORD')
GMAIL_RECIPIENT = os.getenv('GMAIL_RECIPIENT')

MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))
RETRY_BACKOFF = float(os.getenv('RETRY_BACKOFF', '2.0'))

LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'portfolio.log')
