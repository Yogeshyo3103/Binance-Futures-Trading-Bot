import os
import argparse
from binance.client import Client
from binance.enums import SIDE_BUY, SIDE_SELL, ORDER_TYPE_MARKET, ORDER_TYPE_LIMIT

# ----------------------------
# Get Binance Futures Testnet client
# ----------------------------
def get_client():
    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        print("Error: API key or secret not set")
        exit(1)

    # testnet=True ensures it uses Futures Testnet
    client = Client(api_key, api_secret, testnet=True)
    return client

# ----------------------------
# Place Market Order
# ----------------------------
def place_market_order(client, symbol, side, quantity, dry_run):
    if dry_run:
        print(f"[Dry-run] MARKET order: {side} {quantity} {symbol}")
        return {"symbol": symbol, "side": side, "quantity": quantity, "status": "SIMULATED"}

    order = client.futures_create_order(
        symbol=symbol,
        side=SIDE_BUY if side == "BUY" else SIDE_SELL,
        type=ORDER_TYPE_MARKET,
        quantity=quantity
    )
    return order

# ----------------------------
# Place Limit Order
# ----------------------------
def place_limit_order(client, symbol, side, quantity, price, dry_run):
    if dry_run:
        print(f"[Dry-run] LIMIT order: {side} {quantity} {symbol} @ {price}")
        return {"symbol": symbol, "side": side, "quantity": quantity, "price": price, "status": "SIMULATED"}

    order = client.futures_create_order(
        symbol=symbol,
        side=SIDE_BUY if side == "BUY" else SIDE_SELL,
        type=ORDER_TYPE_LIMIT,
        timeInForce='GTC',
        quantity=quantity,
        price=str(price)
    )
    return order

# ----------------------------
# CLI Parser
# ----------------------------
def main():
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Bot")
    parser.add_argument("order_type", choices=["MARKET", "LIMIT"])
    parser.add_argument("symbol", help="Trading pair symbol, e.g., BTCUSDT")
    parser.add_argument("side", choices=["BUY", "SELL"])
    parser.add_argument("quantity", type=float)
    parser.add_argument("--price", type=float, help="Price for LIMIT orders")
    parser.add_argument("--dry-run", action="store_true", help="Simulate order without executing")

    args = parser.parse_args()
    client = get_client()

    if args.order_type == "MARKET":
        result = place_market_order(client, args.symbol, args.side, args.quantity, args.dry_run)
    elif args.order_type == "LIMIT":
        if args.price is None:
            print("Error: --price is required for LIMIT orders")
            exit(1)
        result = place_limit_order(client, args.symbol, args.side, args.quantity, args.price, args.dry_run)

    print("Order Result:", result)

if __name__ == "__main__":
    main()
