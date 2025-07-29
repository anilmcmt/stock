"""
Portfolio Tracker Module
Comprehensive portfolio management and tracking system
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yfinance as yf
from typing import Dict, List, Optional, Tuple
import json
import os
from .multi_data_source import MultiDataSource

class PortfolioTracker:
    def __init__(self):
        """Initialize Portfolio Tracker"""
        self.db_path = "data/portfolio.db"
        self.data_source = MultiDataSource()
        self._init_database()
    
    def _init_database(self):
        """Initialize portfolio database"""
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Portfolio holdings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_symbol TEXT NOT NULL,
                quantity REAL NOT NULL,
                avg_buy_price REAL NOT NULL,
                current_price REAL DEFAULT 0,
                purchase_date TEXT NOT NULL,
                sector TEXT DEFAULT 'Unknown',
                exchange TEXT DEFAULT 'NSE',
                notes TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Transaction history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_symbol TEXT NOT NULL,
                transaction_type TEXT NOT NULL, -- BUY, SELL, DIVIDEND
                quantity REAL NOT NULL,
                price REAL NOT NULL,
                transaction_date TEXT NOT NULL,
                fees REAL DEFAULT 0,
                notes TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Portfolio snapshots for historical tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS portfolio_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                snapshot_date TEXT NOT NULL,
                total_value REAL NOT NULL,
                total_invested REAL NOT NULL,
                total_pnl REAL NOT NULL,
                total_pnl_percent REAL NOT NULL,
                holdings_count INTEGER NOT NULL,
                snapshot_data TEXT, -- JSON of detailed holdings
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Watchlist table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS watchlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_symbol TEXT NOT NULL UNIQUE,
                target_price REAL DEFAULT 0,
                notes TEXT DEFAULT '',
                added_date TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_transaction(self, symbol: str, transaction_type: str, quantity: float, 
                       price: float, date: str = None, fees: float = 0, notes: str = ""):
        """Add a new transaction and update holdings"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Add transaction record
        cursor.execute('''
            INSERT INTO transactions (stock_symbol, transaction_type, quantity, price, 
                                    transaction_date, fees, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (symbol, transaction_type, quantity, price, date, fees, notes))
        
        # Update holdings
        if transaction_type == 'BUY':
            self._update_holdings_buy(cursor, symbol, quantity, price, date)
        elif transaction_type == 'SELL':
            self._update_holdings_sell(cursor, symbol, quantity, price)
        
        conn.commit()
        conn.close()
    
    def _update_holdings_buy(self, cursor, symbol: str, quantity: float, price: float, date: str):
        """Update holdings for buy transaction"""
        # Check if holding exists
        cursor.execute('SELECT * FROM holdings WHERE stock_symbol = ?', (symbol,))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing holding - calculate new average price
            old_qty = existing[2]
            old_avg_price = existing[3]
            
            new_qty = old_qty + quantity
            new_avg_price = ((old_qty * old_avg_price) + (quantity * price)) / new_qty
            
            cursor.execute('''
                UPDATE holdings 
                SET quantity = ?, avg_buy_price = ?, updated_at = CURRENT_TIMESTAMP
                WHERE stock_symbol = ?
            ''', (new_qty, new_avg_price, symbol))
        else:
            # Create new holding
            sector = self._get_stock_sector(symbol)
            cursor.execute('''
                INSERT INTO holdings (stock_symbol, quantity, avg_buy_price, purchase_date, sector)
                VALUES (?, ?, ?, ?, ?)
            ''', (symbol, quantity, price, date, sector))
    
    def _update_holdings_sell(self, cursor, symbol: str, quantity: float, price: float):
        """Update holdings for sell transaction"""
        cursor.execute('SELECT * FROM holdings WHERE stock_symbol = ?', (symbol,))
        existing = cursor.fetchone()
        
        if existing:
            old_qty = existing[2]
            new_qty = old_qty - quantity
            
            if new_qty <= 0:
                # Remove holding completely
                cursor.execute('DELETE FROM holdings WHERE stock_symbol = ?', (symbol,))
            else:
                # Update quantity
                cursor.execute('''
                    UPDATE holdings 
                    SET quantity = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE stock_symbol = ?
                ''', (new_qty, symbol))
    
    def _get_stock_sector(self, symbol: str) -> str:
        """Get stock sector information"""
        try:
            # Try to get sector from yfinance
            ticker = yf.Ticker(f"{symbol}.NS")
            info = ticker.info
            return info.get('sector', 'Unknown')
        except:
            return 'Unknown'
    
    def get_current_holdings(self) -> List[Dict]:
        """Get current portfolio holdings with live prices"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('SELECT * FROM holdings', conn)
        conn.close()
        
        if df.empty:
            return []
        
        holdings = []
        for _, row in df.iterrows():
            # Get current price
            current_data = self.data_source.get_robust_stock_data(row['stock_symbol'])
            current_price = current_data.get('current_price', 0) if 'error' not in current_data else 0
            
            # Calculate metrics
            total_invested = row['quantity'] * row['avg_buy_price']
            current_value = row['quantity'] * current_price
            pnl = current_value - total_invested
            pnl_percent = (pnl / total_invested * 100) if total_invested > 0 else 0
            
            holdings.append({
                'symbol': row['stock_symbol'],
                'quantity': row['quantity'],
                'avg_buy_price': row['avg_buy_price'],
                'current_price': current_price,
                'total_invested': total_invested,
                'current_value': current_value,
                'pnl': pnl,
                'pnl_percent': pnl_percent,
                'sector': row['sector'],
                'purchase_date': row['purchase_date'],
                'notes': row['notes']
            })
        
        return holdings
    
    def get_portfolio_summary(self) -> Dict:
        """Get overall portfolio summary"""
        holdings = self.get_current_holdings()
        
        if not holdings:
            return {
                'total_invested': 0,
                'current_value': 0,
                'total_pnl': 0,
                'total_pnl_percent': 0,
                'holdings_count': 0,
                'best_performer': None,
                'worst_performer': None,
                'sector_allocation': {}
            }
        
        total_invested = sum(h['total_invested'] for h in holdings)
        current_value = sum(h['current_value'] for h in holdings)
        total_pnl = current_value - total_invested
        total_pnl_percent = (total_pnl / total_invested * 100) if total_invested > 0 else 0
        
        # Find best and worst performers
        best_performer = max(holdings, key=lambda x: x['pnl_percent'])
        worst_performer = min(holdings, key=lambda x: x['pnl_percent'])
        
        # Sector allocation
        sector_allocation = {}
        for holding in holdings:
            sector = holding['sector']
            if sector not in sector_allocation:
                sector_allocation[sector] = 0
            sector_allocation[sector] += holding['current_value']
        
        return {
            'total_invested': total_invested,
            'current_value': current_value,
            'total_pnl': total_pnl,
            'total_pnl_percent': total_pnl_percent,
            'holdings_count': len(holdings),
            'best_performer': best_performer,
            'worst_performer': worst_performer,
            'sector_allocation': sector_allocation
        }
    
    def get_transaction_history(self, limit: int = 50) -> List[Dict]:
        """Get transaction history"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('''
            SELECT * FROM transactions 
            ORDER BY transaction_date DESC, created_at DESC 
            LIMIT ?
        ''', conn, params=(limit,))
        conn.close()
        
        return df.to_dict('records')
    
    def save_portfolio_snapshot(self):
        """Save current portfolio snapshot for historical tracking"""
        summary = self.get_portfolio_summary()
        holdings = self.get_current_holdings()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO portfolio_snapshots 
            (snapshot_date, total_value, total_invested, total_pnl, total_pnl_percent, 
             holdings_count, snapshot_data)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().strftime('%Y-%m-%d'),
            summary['current_value'],
            summary['total_invested'],
            summary['total_pnl'],
            summary['total_pnl_percent'],
            summary['holdings_count'],
            json.dumps(holdings)
        ))
        
        conn.commit()
        conn.close()
    
    def get_portfolio_history(self, days: int = 30) -> List[Dict]:
        """Get portfolio performance history"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('''
            SELECT * FROM portfolio_snapshots 
            WHERE snapshot_date >= date('now', '-{} days')
            ORDER BY snapshot_date ASC
        '''.format(days), conn)
        conn.close()
        
        return df.to_dict('records')
    
    def add_to_watchlist(self, symbol: str, target_price: float = 0, notes: str = ""):
        """Add stock to watchlist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO watchlist (stock_symbol, target_price, notes, added_date)
                VALUES (?, ?, ?, ?)
            ''', (symbol, target_price, notes, datetime.now().strftime('%Y-%m-%d')))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # Already exists
        finally:
            conn.close()
    
    def get_watchlist(self) -> List[Dict]:
        """Get watchlist with current prices"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('SELECT * FROM watchlist ORDER BY added_date DESC', conn)
        conn.close()
        
        watchlist = []
        for _, row in df.iterrows():
            # Get current price
            current_data = self.data_source.get_robust_stock_data(row['stock_symbol'])
            current_price = current_data.get('current_price', 0) if 'error' not in current_data else 0
            change_percent = current_data.get('change_percent', 0) if 'error' not in current_data else 0
            
            # Calculate target difference
            target_diff = 0
            if row['target_price'] > 0:
                target_diff = ((row['target_price'] - current_price) / current_price * 100)
            
            watchlist.append({
                'symbol': row['stock_symbol'],
                'current_price': current_price,
                'target_price': row['target_price'],
                'target_diff_percent': target_diff,
                'change_percent': change_percent,
                'notes': row['notes'],
                'added_date': row['added_date']
            })
        
        return watchlist
    
    def remove_from_watchlist(self, symbol: str):
        """Remove stock from watchlist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM watchlist WHERE stock_symbol = ?', (symbol,))
        conn.commit()
        conn.close()
    
    def get_portfolio_analytics(self) -> Dict:
        """Get advanced portfolio analytics"""
        holdings = self.get_current_holdings()
        
        if not holdings:
            return {}
        
        # Calculate portfolio beta (simplified)
        portfolio_beta = np.mean([self._get_stock_beta(h['symbol']) for h in holdings])
        
        # Calculate concentration risk
        values = [h['current_value'] for h in holdings]
        total_value = sum(values)
        max_position = max(values) / total_value if total_value > 0 else 0
        
        # Calculate sector diversification
        sectors = {}
        for holding in holdings:
            sector = holding['sector']
            if sector not in sectors:
                sectors[sector] = 0
            sectors[sector] += holding['current_value']
        
        sector_concentration = max(sectors.values()) / total_value if total_value > 0 else 0
        
        # Calculate volatility (simplified)
        volatilities = [self._get_stock_volatility(h['symbol']) for h in holdings]
        portfolio_volatility = np.mean(volatilities)
        
        # Risk metrics
        return {
            'portfolio_beta': portfolio_beta,
            'max_position_percent': max_position * 100,
            'sector_concentration_percent': sector_concentration * 100,
            'portfolio_volatility': portfolio_volatility,
            'diversification_score': self._calculate_diversification_score(holdings),
            'risk_score': self._calculate_risk_score(holdings)
        }
    
    def _get_stock_beta(self, symbol: str) -> float:
        """Get stock beta (simplified calculation)"""
        try:
            # Simplified beta calculation - in reality would compare to market index
            return np.random.uniform(0.5, 2.0)  # Placeholder
        except:
            return 1.0
    
    def _get_stock_volatility(self, symbol: str) -> float:
        """Get stock volatility"""
        try:
            # Simplified volatility calculation
            return np.random.uniform(15, 45)  # Placeholder
        except:
            return 25.0
    
    def _calculate_diversification_score(self, holdings: List[Dict]) -> float:
        """Calculate portfolio diversification score (0-100)"""
        if len(holdings) <= 1:
            return 0
        
        # Simple diversification score based on number of holdings and sector spread
        num_holdings = len(holdings)
        sectors = set(h['sector'] for h in holdings)
        num_sectors = len(sectors)
        
        # Base score from number of holdings
        holdings_score = min(num_holdings * 10, 60)
        
        # Sector diversification bonus
        sector_score = min(num_sectors * 8, 40)
        
        return min(holdings_score + sector_score, 100)
    
    def _calculate_risk_score(self, holdings: List[Dict]) -> str:
        """Calculate overall portfolio risk level"""
        analytics = self.get_portfolio_analytics()
        
        risk_factors = 0
        
        # High concentration risk
        if analytics.get('max_position_percent', 0) > 30:
            risk_factors += 1
        
        # High sector concentration
        if analytics.get('sector_concentration_percent', 0) > 40:
            risk_factors += 1
        
        # High volatility
        if analytics.get('portfolio_volatility', 0) > 35:
            risk_factors += 1
        
        # Low diversification
        if analytics.get('diversification_score', 0) < 40:
            risk_factors += 1
        
        if risk_factors >= 3:
            return "HIGH"
        elif risk_factors == 2:
            return "MODERATE"
        else:
            return "LOW"
    
    def export_portfolio_data(self) -> Dict:
        """Export complete portfolio data for backup/analysis"""
        return {
            'holdings': self.get_current_holdings(),
            'summary': self.get_portfolio_summary(),
            'transactions': self.get_transaction_history(limit=1000),
            'watchlist': self.get_watchlist(),
            'analytics': self.get_portfolio_analytics(),
            'export_date': datetime.now().isoformat()
        }
    
    def import_portfolio_data(self, data: Dict):
        """Import portfolio data from backup"""
        # This would implement data import functionality
        # For now, just a placeholder
        pass
    
    def get_stock_allocation_suggestions(self) -> List[Dict]:
        """Get AI suggestions for portfolio rebalancing"""
        holdings = self.get_current_holdings()
        summary = self.get_portfolio_summary()
        
        suggestions = []
        
        if not holdings:
            return [{"type": "info", "message": "Start building your portfolio by adding your first stock!"}]
        
        # Check for over-concentration
        for holding in holdings:
            allocation_percent = (holding['current_value'] / summary['current_value']) * 100
            if allocation_percent > 25:
                suggestions.append({
                    "type": "warning",
                    "stock": holding['symbol'],
                    "message": f"{holding['symbol']} makes up {allocation_percent:.1f}% of your portfolio. Consider reducing for better diversification.",
                    "action": "reduce"
                })
        
        # Check for sector concentration
        sector_allocation = summary['sector_allocation']
        total_value = summary['current_value']
        
        for sector, value in sector_allocation.items():
            sector_percent = (value / total_value) * 100
            if sector_percent > 40:
                suggestions.append({
                    "type": "warning",
                    "sector": sector,
                    "message": f"{sector} sector makes up {sector_percent:.1f}% of your portfolio. Consider diversifying across sectors.",
                    "action": "diversify"
                })
        
        # Add positive suggestions
        if len(holdings) < 5:
            suggestions.append({
                "type": "info",
                "message": "Consider adding more stocks to improve diversification. Aim for 8-12 stocks across different sectors.",
                "action": "add_stocks"
            })
        
        return suggestions