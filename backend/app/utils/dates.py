from datetime import date, datetime
from zoneinfo import ZoneInfo

from dateutil.relativedelta import relativedelta

from app.models.enums import BillingCycle
from app.utils.finance import BILLING_MONTHS

IST = ZoneInfo("Asia/Kolkata")


def today_ist() -> date:
    return datetime.now(IST).date()


def calculate_next_renewal(
    current_renewal_date: date,
    billing_cycle: BillingCycle,
) -> date:
    return current_renewal_date + relativedelta(months=BILLING_MONTHS[billing_cycle])
