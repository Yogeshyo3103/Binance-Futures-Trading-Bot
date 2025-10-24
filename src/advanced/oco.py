"""
oco.py
Implements One-Cancels-the-Other (OCO) order simulation for Binance Futures.
"""

import logging
from dataclasses import dataclass
from typing import Literal, Dict, Any

logger = logging.getLogger("binance_bot")

@dataclass
class OCOOrder:
    symbol: str
    side: Literal["BUY", "SELL"]
    quantity: float
    take_profit: float
    stop_loss: float
