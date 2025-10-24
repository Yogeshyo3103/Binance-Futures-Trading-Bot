import os
import sys
import argparse
import logging
from dataclasses import dataclass
from typing import Literal, Optional, Dict, Any

# Use the same logging setup as market_orders.py (keeps log format consistent)
LOGFILE = os.environ.get("BOT_LOG", "bot.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(LOGFILE),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("binance_bot")

# Data container for limit orders
@dataclass
class LimitOrder:
    symbol: str
    side: Literal["BUY", "SELL"]
    quantity: float
    price: float
    time_in_force: str = "GTC"  # Good-Til-Canceled by default
    reduce_only: bool = False

# Validation helpers
def validate_symbol(symbol: str) -> str:
    sym = symbol.strip().upper()
    if not (3 <= len(sym) <= 12 and sym.isalnum()):
        raise ValueError("Invalid symbol: must be 3-12 alphanumeric characters like BTCUSDT")
    return sym

def validate_quantity(q: str) -> float:
    try:
        val = float(q)
    except ValueError:
        raise ValueError("Quantity must be a number.")
    if val <= 0:
        raise ValueError("Quantity must be > 0.")
    return val

def validate_price(p: str) -> float:
    try:
        val = float(p)
    except ValueError:
        raise ValueError("Price must be a number.")
    if val <= 0:
        raise ValueError("Price must be > 0.")
    return val

# Order placement (dry-run safe)
def place_limit_order(order: LimitOrder, dry_run: bool = True, api_key: Optional[str]=None, api_secret: Optional[str]=None, base_url: Optional[str]=None) -> Dict[str, Any]:
    """
    Simulate or (optionally) place a limit order.
    - dry_run=True: simulate and return a fake response.
    - dry_run=False: placeholder for real API call (not implemented here).
    """
    logger.info("Request to place limit order: %s", order)
    if dry_run:
        # Simulate whether the order is immediately filled depending on a fake market price
        fake_market_price = float(os.environ.get("FAKE_MARKET_PRICE", "9999999"))
        status = "NEW"
        executed_qty = 0.0
        # If buying and limit price >= market price => assume immediate fill
        if order.side == "BUY" and order.price >= fake_market_price:
            status = "FILLED"
            executed_qty = order.quantity
        # If selling and limit price <= market price => assume immediate fill
        if order.side == "SELL" and order.price <= fake_market_price:
            status = "FILLED"
            executed_qty = order.quantity

        simulated_response = {
            "orderId": 200000 + int(order.quantity * 1000000) % 100000,
            "symbol": order.symbol,
            "status": status,
            "side": order.side,
            "price": order.price,
            "executedQty": executed_qty,
            "timeInForce": order.time_in_force
        }
        logger.info("Dry-run: simulated response: %s", simulated_response)
        return simulated_response

    # Live mode checks
    if api_key is None or api_secret is None or base_url is None:
        logger.error("Live mode requested but API credentials or base_url missing.")
        raise RuntimeError("API key, secret, and base_url required for live mode.")

    logger.info("Live mode requested - but live placement is not implemented in this demo.")
    raise NotImplementedError("Live limit order placement not implemented. Use --dry-run or implement API call.")

# CLI parsing and main flow
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="limit_orders.py", description="Place a limit order on Binance Futures (demo).")
    p.add_argument("symbol", help="Trading pair symbol, e.g., BTCUSDT")
    p.add_argument("side", choices=["BUY", "SELL"], help="Order side: BUY or SELL")
    p.add_argument("quantity", help="Order quantity, e.g., 0.001")
    p.add_argument("price", help="Limit price, e.g., 65000")
    p.add_argument("--time-in-force", choices=["GTC", "IOC", "FOK"], default="GTC", help="Time in force (GTC/IOC/FOK)")
    p.add_argument("--dry-run", action="store_true", help="Simulate order; do not call API")
    p.add_argument("--reduce-only", action="store_true", help="Mark the order as reduce-only (if supported)")
    return p

def main(argv: Optional[list] = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        symbol = validate_symbol(args.symbol)
        qty = validate_quantity(args.quantity)
        price = validate_price(args.price)
        side = args.side

        order = LimitOrder(symbol=symbol, side=side, quantity=qty, price=price, time_in_force=args.time_in_force, reduce_only=args.reduce_only)
        api_key = os.environ.get("BINANCE_API_KEY")
        api_secret = os.environ.get("BINANCE_API_SECRET")
        base_url = os.environ.get("BINANCE_BASE_URL")

        # Safety: require credentials for live mode
        if not args.dry_run and (api_key is None or api_secret is None or base_url is None):
            logger.error("Live mode requested but BINANCE_API_KEY, BINANCE_API_SECRET, or BINANCE_BASE_URL not set.")
            print("Set BINANCE_API_KEY, BINANCE_API_SECRET and BINANCE_BASE_URL environment variables, or use --dry-run.")
            return 2

        response = place_limit_order(order, dry_run=args.dry_run, api_key=api_key, api_secret=api_secret, base_url=base_url)
        print("Order response:", response)
        logger.info("Order flow complete: %s %s %s @ %s", symbol, side, qty, price)

    except Exception as exc:
        logger.exception("Error processing limit order: %s", exc)
        print("Error:", exc)
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
