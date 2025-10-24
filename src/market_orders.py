import os
import time
import hmac
import hashlib
import requests
import argparse

# -----------------------------
# Get Binance Testnet API credentials from environment
# -----------------------------
api_key = os.environ.get("BINANCE_API_KEY")
api_secret = os.environ.get("BINANCE_API_SECRET")
base_url = os.environ.get("BINANCE_BASE_URL")  # e.g., "https://testnet.binancefuture.com"

if not all([api_key, api_secret, base_url]):
    print("Error: BINANCE_API_KEY, BINANCE_API_SECRET, or BINANCE_BASE_URL not set.")
    exit()

# -----------------------------
# Helper function to send signed request
# -----------------------------
def send_signed_request(http_method, endpoint, params):
    query_string = '&'.join([f"{key}={value}" for key, value in params.items()])
    timestamp = int(time.time() * 1000)
    query_string += f"&timestamp={timestamp}"
    
    signature = hmac.new(api_secret.encode(), query_string.encode(), hashlib.sha256).hexdigest()
    query_string += f"&signature={signature}"
    
    url = f"{base_url}{endpoint}?{query_string}"
    headers = {"X-MBX-APIKEY": api_key}
    
    if http_method == "POST":
        response = requests.post(url, headers=headers)
    else:
        response = requests.get(url, headers=headers)
    
    return response.json()

# -----------------------------
# Market order function
# -----------------------------
def market_order(symbol, side, quantity, dry_run=False):
    if dry_run:
        print(f"[Dry-run] Market order: {symbol} {side} {quantity}")
        return {"status": "SIMULATED"}
    
    params = {"symbol": symbol, "side": side, "type": "MARKET", "quantity": quantity}
    return send_signed_request("POST", "/fapi/v1/order", params)

# -----------------------------
# Limit order function
# -----------------------------
def limit_order(symbol, side, quantity, price, dry_run=False):
    if dry_run:
        print(f"[Dry-run] Limit order: {symbol} {side} {quantity} @ {price}")
        return {"status": "SIMULATED"}
    
    params = {"symbol": symbol, "side": side, "type": "LIMIT", "quantity": quantity, "price": price, "timeInForce": "GTC"}
    return send_signed_request("POST", "/fapi/v1/order", params)

# -----------------------------
# CLI argument parsing
# -----------------------------
parser = argparse.ArgumentParser(description="Binance Futures Testnet Bot")
parser.add_argument("order_type", choices=["MARKET", "LIMIT"], help="Order type")
parser.add_argument("symbol", type=str, help="Trading symbol, e.g., BTCUSDT")
parser.add_argument("side", choices=["BUY", "SELL"], help="BUY or SELL")
parser.add_argument("quantity", type=float, help="Quantity")
parser.add_argument("--price", type=float, help="Price (for LIMIT orders)")
parser.add_argument("--dry-run", action="store_true", help="Simulate order without sending to API")
args = parser.parse_args()

# -----------------------------
# Main execution
# -----------------------------
if args.order_type == "MARKET":
    response = market_order(args.symbol, args.side, args.quantity, dry_run=args.dry_run)
elif args.order_type == "LIMIT":
    if not args.price:
        print("Error: --price required for LIMIT orders")
        exit()
    response = limit_order(args.symbol, args.side, args.quantity, args.price, dry_run=args.dry_run)

print("Order Response:", response)
