import logging

from src.logger import setup_logging
from src.broker import BrokerClient
from src.rebalancer import Rebalancer
from src.sheets import SheetsClient
from src.notifier import Notifier

logger = logging.getLogger(__name__)


def main():
    setup_logging()
    logger.info('=' * 50)
    logger.info('Portfolio Sync - Starting monthly run')

    broker = BrokerClient()
    sheets = SheetsClient()
    notifier = Notifier()

    # Step 1: Connect to IB
    try:
        broker.connect()
    except Exception as e:
        logger.error('Failed to connect to IB: %s', e)
        notifier.send_alert(f'IB connection failed: {e}')
        return

    # Step 2: Fetch data
    try:
        positions = broker.get_positions()
        cash = broker.get_cash()
    except Exception as e:
        logger.error('Failed to fetch portfolio data: %s', e)
        notifier.send_alert(f'Data fetch failed: {e}')
        broker.disconnect()
        return

    # Step 3: Calculate rebalance
    rebalancer = Rebalancer(positions, cash)
    orders = rebalancer.calculate()
    allocation = rebalancer.allocation
    total_value = allocation.get('total', 0)

    # Step 4: Connect to Google Sheets
    try:
        sheets.connect()
    except Exception as e:
        logger.error('Failed to connect to Google Sheets: %s', e)
        logger.warning('Continuing without Sheets update')

    # Step 5: Update Sheets
    try:
        sheets.update_summary(total_value, cash, allocation, orders)
        sheets.update_positions(positions)
        sheets.add_historical_entry(total_value, allocation, 0.0)
        if orders:
            sheets.add_orders(orders)
    except Exception as e:
        logger.error('Failed to update Sheets: %s', e)

    # Step 6: Send notification
    notifier.send_summary(orders, allocation)

    # Step 7: Cleanup
    broker.disconnect()
    logger.info('Portfolio Sync - Finished successfully')


if __name__ == '__main__':
    main()
