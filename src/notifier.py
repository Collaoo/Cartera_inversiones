import logging
import smtplib
from email.message import EmailMessage
from datetime import date

from config.settings import GMAIL_SENDER, GMAIL_PASSWORD, GMAIL_RECIPIENT

logger = logging.getLogger(__name__)


class Notifier:
    def __init__(self):
        self._enabled = all([GMAIL_SENDER, GMAIL_PASSWORD, GMAIL_RECIPIENT])

    def send_summary(self, orders, allocation):
        if not self._enabled:
            logger.warning('Gmail not configured. Skipping notification.')
            return

        subject = f'Portfolio Sync - {date.today().isoformat()}'
        body = self._build_body(orders, allocation)

        self._send(subject, body)

    def send_alert(self, message):
        if not self._enabled:
            return
        subject = f'[ALERT] Portfolio Sync - {date.today().isoformat()}'
        self._send(subject, message)

    def _build_body(self, orders, allocation):
        lines = [
            '=== Portfolio Sync Report ===',
            f'Date: {date.today().isoformat()}',
            '',
            '--- Current Allocation ---',
        ]
        for cat in ['tech', 'china', 'etf', 'fixed', 'cash']:
            if cat in allocation:
                lines.append(
                    f'  {cat.title()}: {allocation[cat]["pct"]*100:.1f}%'
                    f' (${allocation[cat]["value"]:.2f})'
                )
        lines.append(f'  Total: ${allocation.get("total", 0):.2f}')
        lines.append('')

        if orders:
            lines.append('--- Orders Generated ---')
            for o in orders:
                lines.append(
                    f'  {o["action"]} {o["shares"]} x {o["symbol"]} '
                    f'- {o["reason"]}'
                )
        else:
            lines.append('No rebalance needed.')

        return '\n'.join(lines)

    def _send(self, subject, body):
        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = subject
        msg['From'] = GMAIL_SENDER
        msg['To'] = GMAIL_RECIPIENT

        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login(GMAIL_SENDER, GMAIL_PASSWORD)
                smtp.send_message(msg)
            logger.info('Email sent to %s', GMAIL_RECIPIENT)
        except Exception as e:
            logger.error('Failed to send email: %s', e)
