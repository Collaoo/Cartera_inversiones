import logging
from datetime import date

import gspread
from google.oauth2.service_account import Credentials

from config.settings import GSHEET_NAME, GSHEET_CREDENTIALS
from src.utils import retry

logger = logging.getLogger(__name__)

SCOPE = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive',
]


class SheetsClient:
    def __init__(self):
        self.client = None
        self.spreadsheet = None

    @retry(exceptions=(OSError, RuntimeError))
    def connect(self):
        creds = Credentials.from_service_account_file(
            GSHEET_CREDENTIALS, scopes=SCOPE
        )
        self.client = gspread.authorize(creds)
        self.spreadsheet = self.client.open(GSHEET_NAME)
        logger.info('Connected to Google Sheets: %s', GSHEET_NAME)

    def _worksheet(self, name):
        if self.spreadsheet is None:
            raise RuntimeError('Not connected to Google Sheets')
        try:
            return self.spreadsheet.worksheet(name)
        except gspread.WorksheetNotFound:
            logger.info('Creating worksheet: %s', name)
            return self.spreadsheet.add_worksheet(name, 100, 20)

    @retry(exceptions=(OSError, RuntimeError))
    def update_summary(self, total_value, cash, allocation, orders):
        ws = self._worksheet('Resumen')
        today = date.today().isoformat()

        ws.update('A1', [['Mi Cartera IB - Resumen']])
        ws.update('A3', [['Fecha', today]])
        ws.update('A4', [['Valor Total', total_value]])
        ws.update('A5', [['Efectivo', cash]])

        headers = ['Categoría', '% Target', '% Actual', 'Desviación']
        rows = [headers]
        for cat in ['tech', 'china', 'etf', 'fixed']:
            alloc = allocation.get(cat, {'pct': 0})
            target_pct = {'tech': 0.36, 'china': 0.14, 'etf': 0.30, 'fixed': 0.10}
            target = target_pct[cat]
            actual = alloc['pct']
            rows.append([
                cat.title(),
                target,
                round(actual, 4),
                round(actual - target, 4),
            ])
        rows.append(['Efectivo', '', round(allocation.get('cash', {}).get('pct', 0), 4), ''])

        ws.update('A7', rows)

        if orders:
            order_text = '; '.join(
                f"{o['action']} {o['shares']} {o['symbol']}" for o in orders
            )
            ws.update(f'A{7 + len(rows) + 1}', [['Órdenes pendientes', order_text]])

        logger.info('Resumen sheet updated')

    @retry(exceptions=(OSError, RuntimeError))
    def update_positions(self, positions):
        ws = self._worksheet('Posiciones')
        headers = ['Símbolo', 'Acciones', 'Precio', 'Valor', '% Cartera', 'Categoría']
        total = sum(p['value'] for p in positions)
        rows = [headers]
        for p in positions:
            pct = round(p['value'] / total, 4) if total > 0 else 0
            rows.append([
                p['symbol'],
                p['shares'],
                round(p['price'], 2),
                round(p['value'], 2),
                pct,
                p['category'].title(),
            ])
        ws.update('A1', rows)
        logger.info('Posiciones sheet updated with %d rows', len(positions))

    @retry(exceptions=(OSError, RuntimeError))
    def add_historical_entry(self, total_value, allocation, gain):
        ws = self._worksheet('Histórico Mensual')
        today = date.today().isoformat()
        row = [
            today,
            round(total_value, 2),
            round(allocation.get('tech', {}).get('pct', 0), 4),
            round(allocation.get('china', {}).get('pct', 0), 4),
            round(allocation.get('etf', {}).get('pct', 0), 4),
            round(allocation.get('fixed', {}).get('pct', 0), 4),
            round(gain, 2),
        ]
        ws.append_row(row)
        logger.info('Historical entry added for %s', today)

    @retry(exceptions=(OSError, RuntimeError))
    def add_orders(self, orders):
        ws = self._worksheet('Órdenes Ejecutadas')
        today = date.today().isoformat()
        for order in orders:
            ws.append_row([
                today,
                order['action'],
                order['symbol'],
                order['shares'],
                '',
                '',
                order['reason'],
            ])
        logger.info('Added %d order(s) to Órdenes sheet', len(orders))
