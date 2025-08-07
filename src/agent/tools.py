from typing import Optional

from langchain.tools import tool
import numexpr
import yfinance as yf


@tool(parse_docstring=True)
def get_stock_price(ticker: str) -> Optional[float]:
    """Retrieves the stock price for a specific ticker

    Args:
        ticker (str): The stock ticker symbol (e.g., 'AAPL' for Apple Inc.).

    Returns:
        float or None: The requested stock price value (currency: dollar) if available, None otherwise.
    """
    ticker = yf.Ticker(ticker) # type: ignore
    try:
        return ticker.fast_info["last_price"] # type: ignore
    except Exception:
        return None


@tool(parse_docstring=True)
def calculator(expression: str) -> str:
    """Calculate expression using Python's numexpr library.

    Args:
        expression (str): A single-line mathematical expression to evaluate. For example: "37593 * 67" or "37593**(1/5)".

    Returns:
        str: The result of the evaluated expression.
    """
    return str(numexpr.evaluate(expression))
