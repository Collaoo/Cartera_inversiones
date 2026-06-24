import logging
import yfinance as yf
import numpy as np
import pandas as pd
from scipy.optimize import minimize

logger = logging.getLogger(__name__)

RISK_FREE_RATE = 0.043


def fetch_prices(symbols, period='3y'):
    logger.info('Fetching %d symbols over %s...', len(symbols), period)
    data = yf.download(symbols, period=period, auto_adjust=True, progress=False)
    if data.empty:
        raise ValueError('No data returned from yfinance')
    close = data['Close'] if isinstance(data.columns, pd.MultiIndex) else data
    close = close.dropna(how='all', axis=1).ffill().dropna()
    logger.info('Got %d trading days, %d symbols', len(close), len(close.columns))
    return close


def annualized_returns_and_cov(prices):
    log_returns = np.log(prices / prices.shift(1)).dropna()
    mean_returns = log_returns.mean() * 252
    cov_matrix = log_returns.cov() * 252
    return mean_returns, cov_matrix


def _portfolio_stats(weights, mean_returns, cov_matrix):
    ret = np.dot(weights, mean_returns)
    vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
    return ret, vol


def _neg_sharpe(weights, mean_returns, cov_matrix, rf):
    ret, vol = _portfolio_stats(weights, mean_returns, cov_matrix)
    return -(ret - rf) / vol


def _portfolio_vol(weights, cov_matrix):
    return np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))


def min_variance_weights(cov_matrix, min_weight=0.0, max_weight=1.0):
    n = cov_matrix.shape[0]
    bounds = tuple((min_weight, min(max_weight, 1.0)) for _ in range(n))
    constraints = ({'type': 'eq', 'fun': lambda w: np.sum(w) - 1.0})
    x0 = np.array([1.0 / n] * n)
    x0 = np.clip(x0, min_weight, max_weight)
    x0 = x0 / x0.sum()
    result = minimize(_portfolio_vol, x0, args=(cov_matrix,),
                      method='SLSQP', bounds=bounds, constraints=constraints)
    if not result.success:
        raise ValueError(f'Min variance optimization failed: {result.message}')
    return result.x


def max_sharpe_weights(mean_returns, cov_matrix, rf=RISK_FREE_RATE, min_weight=0.0, max_weight=1.0):
    n = cov_matrix.shape[0]
    bounds = tuple((min_weight, min(max_weight, 1.0)) for _ in range(n))
    constraints = ({'type': 'eq', 'fun': lambda w: np.sum(w) - 1.0})
    x0 = np.array([1.0 / n] * n)
    x0 = np.clip(x0, min_weight, max_weight)
    x0 = x0 / x0.sum()
    result = minimize(_neg_sharpe, x0, args=(mean_returns, cov_matrix, rf),
                      method='SLSQP', bounds=bounds, constraints=constraints)
    if not result.success:
        raise ValueError(f'Max Sharpe optimization failed: {result.message}')
    return result.x


def optimize_category(name, symbols, period='3y', category_pct=1.0, min_weight=0.0, max_weight=1.0):
    logger.info('=' * 60)
    logger.info('Optimizing: %s', name)
    logger.info('Symbols: %s', symbols)

    prices = fetch_prices(symbols, period)
    mean_ret, cov = annualized_returns_and_cov(prices)
    avail = list(prices.columns)

    w_minvar = min_variance_weights(cov.values, min_weight=min_weight, max_weight=max_weight)
    w_sharpe = max_sharpe_weights(mean_ret.values, cov.values, min_weight=min_weight, max_weight=max_weight)

    ret_mv, vol_mv = _portfolio_stats(w_minvar, mean_ret.values, cov.values)
    ret_ms, vol_ms = _portfolio_stats(w_sharpe, mean_ret.values, cov.values)
    sharpe_mv = (ret_mv - RISK_FREE_RATE) / vol_mv
    sharpe_ms = (ret_ms - RISK_FREE_RATE) / vol_ms

    logger.info('')
    logger.info('--- Min Variance ---')
    logger.info('Exp Return: %.2f%% | Vol: %.2f%% | Sharpe: %.3f', ret_mv*100, vol_mv*100, sharpe_mv)
    for sym, w in sorted(zip(avail, w_minvar), key=lambda x: -x[1]):
        logger.info('  %-8s %6.2f%%  (%.2f%% del total)', sym, w*100, w*category_pct*100)

    logger.info('')
    logger.info('--- Max Sharpe (rf=%.1f%%) ---', RISK_FREE_RATE*100)
    logger.info('Exp Return: %.2f%% | Vol: %.2f%% | Sharpe: %.3f', ret_ms*100, vol_ms*100, sharpe_ms)
    for sym, w in sorted(zip(avail, w_sharpe), key=lambda x: -x[1]):
        logger.info('  %-8s %6.2f%%  (%.2f%% del total)', sym, w*100, w*category_pct*100)

    return {
        'category': name,
        'symbols': avail,
        'min_variance': dict(zip(avail, w_minvar)),
        'max_sharpe': dict(zip(avail, w_sharpe)),
        'min_variance_stats': {'ret': ret_mv, 'vol': vol_mv, 'sharpe': sharpe_mv},
        'max_sharpe_stats': {'ret': ret_ms, 'vol': vol_ms, 'sharpe': sharpe_ms},
    }


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s',
    )

    from config.settings import TECH_SYMBOLS, EMERGING_SYMBOLS

    tech_result = optimize_category(
        'Tech', TECH_SYMBOLS, period='3y',
        category_pct=0.36, min_weight=0.02, max_weight=0.30,
    )
    print()

    emerging_syms = ['BABA', 'TCEHY', 'BYDDY', 'SSNLF', '000660.KS', 'PBR', 'EMBJ']
    emerging_result = optimize_category(
        'Emergentes', emerging_syms, period='3y',
        category_pct=0.14, min_weight=0.02, max_weight=0.30,
    )
