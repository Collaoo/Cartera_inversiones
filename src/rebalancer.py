import logging

from config.settings import PORTFOLIO_TARGET, REBALANCE_THRESHOLD

logger = logging.getLogger(__name__)


class Rebalancer:
    def __init__(self, positions, cash):
        self.positions = positions
        self.cash = cash
        self.allocation = {}
        self.orders = []

    def calculate(self):
        self._compute_allocation()
        self._generate_orders()
        return self.orders

    def _compute_allocation(self):
        category_values = {cat: 0.0 for cat in PORTFOLIO_TARGET}
        category_values['other'] = 0.0

        for pos in self.positions:
            cat = pos['category']
            category_values[cat] = category_values.get(cat, 0.0) + pos['value']

        total = sum(category_values.values()) + self.cash
        if total == 0:
            logger.warning('Total portfolio value is zero')
            return

        self.allocation = {
            cat: {
                'value': category_values.get(cat, 0.0),
                'pct': category_values.get(cat, 0.0) / total,
            }
            for cat in PORTFOLIO_TARGET
        }
        self.allocation['cash'] = {
            'value': self.cash,
            'pct': self.cash / total,
        }
        self.allocation['total'] = total

        logger.info(
            'Portfolio total: %.2f | Tech: %.1f%% | Emerging: %.1f%% | '
            'ETF: %.1f%% | Fixed: %.1f%% | Cash: %.1f%%',
            total,
            self.allocation['tech']['pct'] * 100,
            self.allocation['emerging']['pct'] * 100,
            self.allocation['etf']['pct'] * 100,
            self.allocation['fixed']['pct'] * 100,
            self.allocation['cash']['pct'] * 100,
        )

    def _generate_orders(self):
        self.orders = []
        total = self.allocation.get('total', 0)
        if total == 0:
            return

        deviations = {}
        for cat, target_pct in PORTFOLIO_TARGET.items():
            current_pct = self.allocation[cat]['pct']
            deviation = current_pct - target_pct
            deviations[cat] = deviation

            logger.debug(
                '%s: target=%.1f%% actual=%.1f%% deviation=%.1f%%',
                cat, target_pct * 100, current_pct * 100, deviation * 100,
            )

        max_deviation = max(abs(d) for d in deviations.values()) if deviations else 0
        if max_deviation <= REBALANCE_THRESHOLD:
            logger.info(
                'Max deviation %.1f%% within threshold %.1f%%. No orders needed.',
                max_deviation * 100, REBALANCE_THRESHOLD * 100,
            )
            return

        for cat, deviation in deviations.items():
            if abs(deviation) <= REBALANCE_THRESHOLD:
                continue

            direction = 'SELL' if deviation > 0 else 'BUY'
            target_value = total * PORTFOLIO_TARGET[cat]
            current_value = self.allocation[cat]['value']
            delta = abs(current_value - target_value)

            cat_positions = [p for p in self.positions if p['category'] == cat]

            if direction == 'BUY':
                symbol = self._pick_buy_symbol(cat)
                if symbol is None:
                    logger.warning('No symbol found for category %s', cat)
                    continue
                price = self._estimate_price(cat_positions, symbol)
                shares = int(delta / price) if price > 0 else 0
                if shares == 0:
                    continue
                self.orders.append({
                    'symbol': symbol,
                    'action': 'BUY',
                    'shares': shares,
                    'category': cat,
                    'reason': (
                        f'{cat.title()} {deviation*100:+.1f}% vs target '
                        f'{PORTFOLIO_TARGET[cat]*100:.0f}%'
                    ),
                })
            else:
                if not cat_positions:
                    continue
                shares_to_sell = 0
                for p in cat_positions:
                    sell_shares = int(p['value'] / total * delta / p['price'])
                    if sell_shares > 0:
                        self.orders.append({
                            'symbol': p['symbol'],
                            'action': 'SELL',
                            'shares': min(sell_shares, int(p['shares'])),
                            'category': cat,
                            'reason': (
                                f'{cat.title()} {deviation*100:+.1f}% vs target '
                                f'{PORTFOLIO_TARGET[cat]*100:.0f}%'
                            ),
                        })

        if self.orders:
            logger.info(
                'Generated %d order(s): %s',
                len(self.orders),
                ', '.join(
                    f"{o['action']} {o['shares']} {o['symbol']}"
                    for o in self.orders
                ),
            )
        else:
            logger.info('No orders generated after analysis')

    def _pick_buy_symbol(self, category):
        from config.settings import TECH_WEIGHTS, EMERGING_WEIGHTS, ETF_SYMBOLS, FIXED_SYMBOLS
        weight_map = {
            'tech': TECH_WEIGHTS,
            'emerging': EMERGING_WEIGHTS,
        }
        weights = weight_map.get(category)
        if weights:
            existing = {p['symbol'] for p in self.positions}
            for sym, _ in sorted(weights.items(), key=lambda x: -x[1]):
                if sym not in existing:
                    return sym
            return max(weights, key=weights.get)
        sym_map = {
            'etf': ETF_SYMBOLS,
            'fixed': FIXED_SYMBOLS,
        }
        candidates = sym_map.get(category, [])
        existing = {p['symbol'] for p in self.positions}
        for sym in candidates:
            if sym not in existing:
                return sym
        return candidates[0] if candidates else None

    def _estimate_price(self, cat_positions, symbol):
        for p in cat_positions:
            if p['symbol'] == symbol:
                return p['price']
        return 100.0
