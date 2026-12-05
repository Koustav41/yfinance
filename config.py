"""Ticker universe and constants used by the dashboard."""

# Each entry: ticker -> (display name, market, sector)
UNIVERSE = {
    # US large caps
    "AAPL": ("Apple", "US Equities", "Technology"),
    "MSFT": ("Microsoft", "US Equities", "Technology"),
    "GOOGL": ("Alphabet", "US Equities", "Communication"),
    "AMZN": ("Amazon", "US Equities", "Consumer"),
    "META": ("Meta Platforms", "US Equities", "Communication"),
    "NVDA": ("NVIDIA", "US Equities", "Technology"),
    "TSLA": ("Tesla", "US Equities", "Consumer"),
    "JPM": ("JPMorgan Chase", "US Equities", "Financials"),
    "V": ("Visa", "US Equities", "Financials"),
    "JNJ": ("Johnson & Johnson", "US Equities", "Healthcare"),
    "XOM": ("Exxon Mobil", "US Equities", "Energy"),
    "WMT": ("Walmart", "US Equities", "Consumer"),
    # Indian large caps (NSE)
    "RELIANCE.NS": ("Reliance Industries", "India NSE", "Energy"),
    "TCS.NS": ("Tata Consultancy Services", "India NSE", "Technology"),
    "INFY.NS": ("Infosys", "India NSE", "Technology"),
    "HDFCBANK.NS": ("HDFC Bank", "India NSE", "Financials"),
    "ICICIBANK.NS": ("ICICI Bank", "India NSE", "Financials"),
    "ITC.NS": ("ITC", "India NSE", "Consumer"),
    "SUNPHARMA.NS": ("Sun Pharma", "India NSE", "Healthcare"),
    "TATAMOTORS.NS": ("Tata Motors", "India NSE", "Consumer"),
    # Indices
    "^GSPC": ("S&P 500", "Indices", "Index"),
    "^IXIC": ("Nasdaq Composite", "Indices", "Index"),
    "^DJI": ("Dow Jones", "Indices", "Index"),
    "^NSEI": ("Nifty 50", "Indices", "Index"),
    "^BSESN": ("Sensex", "Indices", "Index"),
    # ETFs
    "SPY": ("SPDR S&P 500 ETF", "ETFs", "ETF"),
    "QQQ": ("Invesco QQQ", "ETFs", "ETF"),
    "GLD": ("SPDR Gold Shares", "ETFs", "ETF"),
    # Crypto
    "BTC-USD": ("Bitcoin", "Crypto", "Crypto"),
    "ETH-USD": ("Ethereum", "Crypto", "Crypto"),
    "SOL-USD": ("Solana", "Crypto", "Crypto"),
    # Commodities / FX
    "GC=F": ("Gold Futures", "Commodities & FX", "Commodity"),
    "CL=F": ("Crude Oil Futures", "Commodities & FX", "Commodity"),
    "USDINR=X": ("USD / INR", "Commodities & FX", "Currency"),
}

MARKETS = sorted({v[1] for v in UNIVERSE.values()})
SECTORS = sorted({v[2] for v in UNIVERSE.values()})

PERIODS = {
    "1M": 30,
    "3M": 91,
    "6M": 182,
    "YTD": None,  # computed at runtime
    "1Y": 365,
    "3Y": 365 * 3,
    "5Y": 365 * 5,
    "10Y": 365 * 10,
}

INTERVALS = {"Daily": "1d", "Weekly": "1wk", "Monthly": "1mo"}

# Trading periods per year, used to annualise returns/volatility
PERIODS_PER_YEAR = {"1d": 252, "1wk": 52, "1mo": 12}

INDICATORS = [
    "SMA 20",
    "SMA 50",
    "SMA 200",
    "EMA 20",
    "Bollinger Bands",
    "Volume",
    "RSI (14)",
    "MACD",
]

FUNDAMENTAL_FIELDS = {
    "longName": "Name",
    "sector": "Sector",
    "industry": "Industry",
    "country": "Country",
    "currency": "Currency",
    "marketCap": "Market Cap",
    "trailingPE": "P/E (TTM)",
    "forwardPE": "Forward P/E",
    "priceToBook": "Price / Book",
    "dividendYield": "Dividend Yield",
    "beta": "Beta",
    "profitMargins": "Profit Margin",
    "returnOnEquity": "ROE",
    "fiftyTwoWeekHigh": "52W High",
    "fiftyTwoWeekLow": "52W Low",
}
