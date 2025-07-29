import yfinance as yf
import pandas as pd
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any
import requests

class StockDataDownloader:
    def __init__(self):
        # Top BSE and NSE stocks
        self.bse_stocks = {
            'RELIANCE': '500325.BO',   # Reliance Industries
            'TCS': '532540.BO',        # Tata Consultancy Services
            'INFY': '500209.BO',       # Infosys
            'HDFCBANK': '500180.BO',   # HDFC Bank
            'ICICIBANK': '532174.BO',  # ICICI Bank
            'HINDUNILVR': '500696.BO', # Hindustan Unilever
            'ITC': '500875.BO',        # ITC
            'SBIN': '500112.BO',       # State Bank of India
            'BHARTIARTL': '532454.BO', # Bharti Airtel
            'KOTAKBANK': '500247.BO',  # Kotak Mahindra Bank
            'LT': '500510.BO',         # Larsen & Toubro
            'ASIANPAINT': '500820.BO', # Asian Paints
            'AXISBANK': '532215.BO',   # Axis Bank
            'MARUTI': '532500.BO',     # Maruti Suzuki
            'SUNPHARMA': '524715.BO',  # Sun Pharmaceutical
            'ULTRACEMCO': '532538.BO', # UltraTech Cement
            'TITAN': '500114.BO',      # Titan Company
            'NESTLEIND': '500790.BO',  # Nestle India
            'WIPRO': '507685.BO',      # Wipro
            'TECHM': '532755.BO'       # Tech Mahindra
        }
        
        self.nse_stocks = {
            'RELIANCE': 'RELIANCE.NS',
            'TCS': 'TCS.NS',
            'INFY': 'INFY.NS',
            'HDFCBANK': 'HDFCBANK.NS',
            'ICICIBANK': 'ICICIBANK.NS',
            'HINDUNILVR': 'HINDUNILVR.NS',
            'ITC': 'ITC.NS',
            'SBIN': 'SBIN.NS',
            'BHARTIARTL': 'BHARTIARTL.NS',
            'KOTAKBANK': 'KOTAKBANK.NS',
            'LT': 'LT.NS',
            'ASIANPAINT': 'ASIANPAINT.NS',
            'AXISBANK': 'AXISBANK.NS',
            'MARUTI': 'MARUTI.NS',
            'SUNPHARMA': 'SUNPHARMA.NS',
            'ULTRACEMCO': 'ULTRACEMCO.NS',
            'TITAN': 'TITAN.NS',
            'NESTLEIND': 'NESTLEIND.NS',
            'WIPRO': 'WIPRO.NS',
            'TECHM': 'TECHM.NS'
        }
    
    def download_stock_data(self, symbol: str, period: str = "5y", exchange: str = "NSE") -> pd.DataFrame:
        """Download historical stock data for given period"""
        try:
            if exchange.upper() == "BSE":
                ticker_symbol = self.bse_stocks.get(symbol.upper(), f"{symbol}.BO")
            else:  # NSE
                ticker_symbol = self.nse_stocks.get(symbol.upper(), f"{symbol}.NS")
            
            ticker = yf.Ticker(ticker_symbol)
            data = ticker.history(period=period)
            
            if not data.empty:
                # Add additional columns
                data['Symbol'] = symbol.upper()
                data['Exchange'] = exchange.upper()
                data['Ticker'] = ticker_symbol
                
                # Calculate additional metrics
                data['Daily_Return'] = data['Close'].pct_change()
                data['Volatility'] = data['Daily_Return'].rolling(window=30).std() * (252**0.5)  # Annualized volatility
                data['MA_20'] = data['Close'].rolling(window=20).mean()
                data['MA_50'] = data['Close'].rolling(window=50).mean()
                data['MA_200'] = data['Close'].rolling(window=200).mean()
                
                return data
            else:
                print(f"No data found for {symbol} on {exchange}")
                return pd.DataFrame()
        
        except Exception as e:
            print(f"Error downloading data for {symbol}: {e}")
            return pd.DataFrame()
    
    def download_multiple_stocks(self, stock_list: List[str], period: str = "5y", exchange: str = "NSE") -> Dict[str, pd.DataFrame]:
        """Download data for multiple stocks"""
        all_data = {}
        
        for stock in stock_list:
            print(f"Downloading {stock} from {exchange}...")
            data = self.download_stock_data(stock, period, exchange)
            if not data.empty:
                all_data[stock] = data
        
        return all_data
    
    def download_all_major_stocks(self, period: str = "5y") -> Dict[str, Dict[str, pd.DataFrame]]:
        """Download all major stocks from both NSE and BSE"""
        all_stocks_data = {
            'NSE': {},
            'BSE': {}
        }
        
        # Download from NSE
        print("Downloading NSE stocks...")
        nse_data = self.download_multiple_stocks(
            list(self.nse_stocks.keys()), 
            period, 
            "NSE"
        )
        all_stocks_data['NSE'] = nse_data
        
        # Download from BSE
        print("Downloading BSE stocks...")
        bse_data = self.download_multiple_stocks(
            list(self.bse_stocks.keys()), 
            period, 
            "BSE"
        )
        all_stocks_data['BSE'] = bse_data
        
        return all_stocks_data
    
    def save_to_csv(self, data: pd.DataFrame, filename: str, folder: str = "data"):
        """Save data to CSV file"""
        try:
            if not os.path.exists(folder):
                os.makedirs(folder)
            
            filepath = os.path.join(folder, filename)
            data.to_csv(filepath)
            print(f"Data saved to {filepath}")
            return filepath
        except Exception as e:
            print(f"Error saving data: {e}")
            return None
    
    def save_all_data_to_csv(self, all_data: Dict[str, Dict[str, pd.DataFrame]]):
        """Save all downloaded data to CSV files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for exchange, stocks_data in all_data.items():
            for stock, data in stocks_data.items():
                filename = f"{stock}_{exchange}_{timestamp}.csv"
                self.save_to_csv(data, filename)
    
    def get_stock_info(self, symbol: str, exchange: str = "NSE") -> Dict[str, Any]:
        """Get detailed stock information"""
        try:
            if exchange.upper() == "BSE":
                ticker_symbol = self.bse_stocks.get(symbol.upper(), f"{symbol}.BO")
            else:  # NSE
                ticker_symbol = self.nse_stocks.get(symbol.upper(), f"{symbol}.NS")
            
            ticker = yf.Ticker(ticker_symbol)
            info = ticker.info
            
            return {
                'company_name': info.get('longName', 'N/A'),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 'N/A'),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'dividend_yield': info.get('dividendYield', 'N/A'),
                '52_week_high': info.get('fiftyTwoWeekHigh', 'N/A'),
                '52_week_low': info.get('fiftyTwoWeekLow', 'N/A'),
                'current_price': info.get('currentPrice', 'N/A'),
                'currency': info.get('currency', 'INR')
            }
        except Exception as e:
            print(f"Error getting info for {symbol}: {e}")
            return {}
    
    def create_summary_report(self, all_data: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
        """Create a summary report of all stocks"""
        summary_data = []
        
        for exchange, stocks_data in all_data.items():
            for stock, data in stocks_data.items():
                if not data.empty:
                    latest_data = data.iloc[-1]
                    first_data = data.iloc[0]
                    
                    # Calculate 5-year return
                    total_return = ((latest_data['Close'] - first_data['Close']) / first_data['Close']) * 100
                    
                    # Calculate average annual return
                    years = len(data) / 252  # Approximate trading days per year
                    annual_return = ((latest_data['Close'] / first_data['Close']) ** (1/years) - 1) * 100
                    
                    # Get additional info
                    stock_info = self.get_stock_info(stock, exchange)
                    
                    summary_data.append({
                        'Stock': stock,
                        'Exchange': exchange,
                        'Company_Name': stock_info.get('company_name', 'N/A'),
                        'Sector': stock_info.get('sector', 'N/A'),
                        'Current_Price': latest_data['Close'],
                        '5Y_Total_Return_%': round(total_return, 2),
                        'Annual_Return_%': round(annual_return, 2),
                        'Volatility_%': round(data['Volatility'].iloc[-1] * 100, 2) if 'Volatility' in data.columns else 'N/A',
                        'Market_Cap': stock_info.get('market_cap', 'N/A'),
                        'PE_Ratio': stock_info.get('pe_ratio', 'N/A'),
                        '52W_High': stock_info.get('52_week_high', 'N/A'),
                        '52W_Low': stock_info.get('52_week_low', 'N/A'),
                        'Data_Points': len(data)
                    })
        
        return pd.DataFrame(summary_data)

# Example usage function
def download_and_save_all_data():
    """Download and save all major Indian stocks data"""
    downloader = StockDataDownloader()
    
    print("Starting download of 5-year historical data for major Indian stocks...")
    print("This may take several minutes...")
    
    # Download all data
    all_data = downloader.download_all_major_stocks(period="5y")
    
    # Save to CSV files
    downloader.save_all_data_to_csv(all_data)
    
    # Create and save summary report
    summary = downloader.create_summary_report(all_data)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    downloader.save_to_csv(summary, f"stocks_summary_{timestamp}.csv")
    
    print("\nDownload completed!")
    print(f"Total NSE stocks: {len(all_data['NSE'])}")
    print(f"Total BSE stocks: {len(all_data['BSE'])}")
    print("All data saved to 'data' folder")
    
    return all_data, summary

if __name__ == "__main__":
    download_and_save_all_data()