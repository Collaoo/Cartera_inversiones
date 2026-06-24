import logging

from ib_insync import IB

from config.settings import IB_HOST, IB_PORT, IB_CLIENT_ID, CATEGORY_MAP
from src.utils import retry

logger = logging.getLogger(__name__)


class BrokerClient:
    def __init__(self):
        self.ib = IB()
        self._connected = False

    @retry(exceptions=(ConnectionError, TimeoutError, OSError))
    def connect(self):
        self.ib.connect(IB_HOST, IB_PORT, clientId=IB_CLIENT_ID)
        self._connected = True
        logger.info('Connected to IB API at %s:%s', IB_HOST, IB_PORT)

    @retry(exceptions=(RuntimeError, OSError))
    def get_positions(self):
        if not self._connected:
            raise RuntimeError('Not connected to IB API')
        raw = self.ib.positions()
        positions = []
        for pos in raw:
            symbol = pos.contract.symbol
            category = CATEGORY_MAP.get(symbol, 'other')
            positions.append({
                'symbol': symbol,
                'shares': float(pos.position),
                'price': float(pos.marketPrice) if pos.marketPrice else 0.0,
                'value': float(pos.marketValue) if pos.marketValue else 0.0,
                'category': category,
            })
        logger.info('Fetched %d positions', len(positions))
        return positions

    @retry(exceptions=(RuntimeError, OSError))
    def get_cash(self):
        if not self._connected:
            raise RuntimeError('Not connected to IB API')
        summary = self.ib.accountSummary()
        for item in summary:
            if item.tag == 'TotalCashValue':
                cash = float(item.value)
                logger.info('Cash balance: %.2f', cash)
                return cash
        return 0.0

    def disconnect(self):
        if self._connected:
            self.ib.disconnect()
            self._connected = False
            logger.info('Disconnected from IB API')
