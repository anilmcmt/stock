import json
import os
import pandas as pd
from datetime import datetime, timedelta
import yfinance as yf
from typing import Dict, List, Any, Tuple
import sqlite3

class RecommendationMemory:
    def __init__(self, db_path: str = "data/recommendations.db"):
        self.db_path = db_path
        self.ensure_data_folder()
        self.init_database()
    
    def ensure_data_folder(self):
        """Ensure data folder exists"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def init_database(self):
        """Initialize SQLite database for recommendations"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create recommendations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_symbol TEXT NOT NULL,
                company_name TEXT,
                recommendation_type TEXT NOT NULL, -- BUY, SELL, HOLD
                entry_price REAL NOT NULL,
                target_price REAL,
                stop_loss REAL,
                ai_score INTEGER,
                confidence_level TEXT,
                reasoning TEXT,
                time_horizon TEXT,
                recommendation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'ACTIVE', -- ACTIVE, CLOSED, EXPIRED
                actual_exit_price REAL,
                exit_date TIMESTAMP,
                profit_loss_percent REAL,
                is_successful INTEGER -- 1 for success, 0 for failure, NULL for pending
            )
        ''')
        
        # Create performance tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_recommendations INTEGER,
                successful_recommendations INTEGER,
                failed_recommendations INTEGER,
                pending_recommendations INTEGER,
                average_return REAL,
                success_rate REAL,
                best_return REAL,
                worst_return REAL,
                total_profit_loss REAL
            )
        ''')
        
        # Create daily price tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS price_tracking (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_symbol TEXT NOT NULL,
                price REAL NOT NULL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(stock_symbol, date)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_recommendation(self, recommendation: Dict[str, Any]) -> int:
        """Save a new recommendation to memory"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO recommendations (
                stock_symbol, company_name, recommendation_type, entry_price,
                target_price, stop_loss, ai_score, confidence_level,
                reasoning, time_horizon
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            recommendation['symbol'],
            recommendation.get('company_name', ''),
            recommendation['recommendation_type'],  # BUY/SELL/HOLD
            recommendation['entry_price'],
            recommendation.get('target_price'),
            recommendation.get('stop_loss'),
            recommendation.get('ai_score'),
            recommendation.get('confidence_level'),
            recommendation.get('reasoning', ''),
            recommendation.get('time_horizon', '1 Week')
        ))
        
        recommendation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return recommendation_id
    
    def get_active_recommendations(self) -> List[Dict[str, Any]]:
        """Get all active recommendations"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT * FROM recommendations 
            WHERE status = 'ACTIVE'
            ORDER BY recommendation_date DESC
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df.to_dict('records')
    
    def get_all_recommendations(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all recommendations with limit"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT * FROM recommendations 
            ORDER BY recommendation_date DESC
            LIMIT ?
        '''
        
        df = pd.read_sql_query(query, conn, params=[limit])
        conn.close()
        
        return df.to_dict('records')
    
    def update_recommendation_status(self, recommendation_id: int, 
                                   exit_price: float, status: str = 'CLOSED') -> bool:
        """Update recommendation when position is closed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get the recommendation details
        cursor.execute('SELECT * FROM recommendations WHERE id = ?', (recommendation_id,))
        rec = cursor.fetchone()
        
        if not rec:
            conn.close()
            return False
        
        entry_price = rec[4]  # entry_price is at index 4
        recommendation_type = rec[3]  # recommendation_type at index 3
        
        # Calculate profit/loss percentage
        if recommendation_type == 'BUY':
            profit_loss_percent = ((exit_price - entry_price) / entry_price) * 100
        else:  # SELL
            profit_loss_percent = ((entry_price - exit_price) / entry_price) * 100
        
        # Determine if successful (profit > 0)
        is_successful = 1 if profit_loss_percent > 0 else 0
        
        # Update the recommendation
        cursor.execute('''
            UPDATE recommendations 
            SET actual_exit_price = ?, exit_date = CURRENT_TIMESTAMP, 
                profit_loss_percent = ?, is_successful = ?, status = ?
            WHERE id = ?
        ''', (exit_price, profit_loss_percent, is_successful, status, recommendation_id))
        
        conn.commit()
        conn.close()
        
        # Update performance stats
        self.update_performance_stats()
        
        return True
    
    def check_and_update_active_recommendations(self):
        """Check active recommendations against current prices and auto-update"""
        active_recs = self.get_active_recommendations()
        
        for rec in active_recs:
            try:
                symbol = rec['stock_symbol']
                ticker_symbol = f"{symbol}.NS"  # Default to NSE
                
                # Get current price
                ticker = yf.Ticker(ticker_symbol)
                current_data = ticker.history(period="1d")
                
                if current_data.empty:
                    continue
                
                current_price = current_data['Close'].iloc[-1]
                entry_price = rec['entry_price']
                target_price = rec['target_price']
                stop_loss = rec['stop_loss']
                recommendation_type = rec['recommendation_type']
                
                # Check if target or stop-loss hit
                should_close = False
                
                if recommendation_type == 'BUY':
                    if target_price and current_price >= target_price:
                        should_close = True
                    elif stop_loss and current_price <= stop_loss:
                        should_close = True
                elif recommendation_type == 'SELL':
                    if target_price and current_price <= target_price:
                        should_close = True
                    elif stop_loss and current_price >= stop_loss:
                        should_close = True
                
                # Check if recommendation expired (older than time horizon)
                rec_date = datetime.strptime(rec['recommendation_date'], '%Y-%m-%d %H:%M:%S')
                days_old = (datetime.now() - rec_date).days
                
                if rec['time_horizon'] == '1 Week' and days_old >= 7:
                    should_close = True
                elif rec['time_horizon'] == '1 Month' and days_old >= 30:
                    should_close = True
                
                if should_close:
                    self.update_recommendation_status(rec['id'], current_price)
                    
            except Exception as e:
                print(f"Error updating recommendation for {rec['stock_symbol']}: {e}")
                continue
    
    def update_performance_stats(self):
        """Update overall performance statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get performance metrics
        cursor.execute('''
            SELECT 
                COUNT(*) as total_recommendations,
                COUNT(CASE WHEN is_successful = 1 THEN 1 END) as successful,
                COUNT(CASE WHEN is_successful = 0 THEN 1 END) as failed,
                COUNT(CASE WHEN is_successful IS NULL THEN 1 END) as pending,
                AVG(CASE WHEN profit_loss_percent IS NOT NULL THEN profit_loss_percent END) as avg_return,
                MAX(profit_loss_percent) as best_return,
                MIN(profit_loss_percent) as worst_return,
                SUM(CASE WHEN profit_loss_percent IS NOT NULL THEN profit_loss_percent ELSE 0 END) as total_pl
            FROM recommendations
        ''')
        
        stats = cursor.fetchone()
        
        total_recs = stats[0] or 0
        successful = stats[1] or 0
        failed = stats[2] or 0
        pending = stats[3] or 0
        avg_return = stats[4] or 0
        best_return = stats[5] or 0
        worst_return = stats[6] or 0
        total_pl = stats[7] or 0
        
        success_rate = (successful / (successful + failed)) * 100 if (successful + failed) > 0 else 0
        
        # Insert new performance record
        cursor.execute('''
            INSERT INTO performance_stats (
                total_recommendations, successful_recommendations, failed_recommendations,
                pending_recommendations, average_return, success_rate, best_return,
                worst_return, total_profit_loss
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (total_recs, successful, failed, pending, avg_return, success_rate, 
              best_return, worst_return, total_pl))
        
        conn.commit()
        conn.close()
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get latest performance statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM performance_stats 
            ORDER BY date_updated DESC 
            LIMIT 1
        ''')
        
        stats = cursor.fetchone()
        conn.close()
        
        if not stats:
            return {
                'total_recommendations': 0,
                'successful_recommendations': 0,
                'failed_recommendations': 0,
                'pending_recommendations': 0,
                'success_rate': 0,
                'average_return': 0,
                'best_return': 0,
                'worst_return': 0,
                'total_profit_loss': 0
            }
        
        return {
            'total_recommendations': stats[2],
            'successful_recommendations': stats[3],
            'failed_recommendations': stats[4],
            'pending_recommendations': stats[5],
            'success_rate': stats[7],
            'average_return': stats[6],
            'best_return': stats[8],
            'worst_return': stats[9],
            'total_profit_loss': stats[10]
        }
    
    def get_recommendation_history_df(self) -> pd.DataFrame:
        """Get recommendation history as DataFrame for analysis"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT 
                stock_symbol,
                company_name,
                recommendation_type,
                entry_price,
                target_price,
                actual_exit_price,
                profit_loss_percent,
                ai_score,
                confidence_level,
                recommendation_date,
                exit_date,
                status,
                is_successful,
                reasoning
            FROM recommendations 
            ORDER BY recommendation_date DESC
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    
    def generate_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        df = self.get_recommendation_history_df()
        stats = self.get_performance_stats()
        
        if df.empty:
            return {'error': 'No recommendations found'}
        
        # Additional analysis
        closed_recs = df[df['status'] == 'CLOSED']
        
        report = {
            'overview': stats,
            'by_stock': df.groupby('stock_symbol').agg({
                'profit_loss_percent': ['count', 'mean', 'sum'],
                'is_successful': 'mean'
            }).round(2).to_dict() if not df.empty else {},
            'by_recommendation_type': df.groupby('recommendation_type').agg({
                'profit_loss_percent': ['count', 'mean'],
                'is_successful': 'mean'
            }).round(2).to_dict() if not df.empty else {},
            'monthly_performance': closed_recs.groupby(
                pd.to_datetime(closed_recs['exit_date']).dt.to_period('M')
            )['profit_loss_percent'].sum().to_dict() if not closed_recs.empty else {},
            'recent_recommendations': df.head(10).to_dict('records')
        }
        
        return report

# Helper functions for integration
def convert_stock_recommendation_to_memory_format(stock_rec: Dict[str, Any]) -> Dict[str, Any]:
    """Convert stock analyzer recommendation to memory format"""
    
    # Determine recommendation type based on AI score and analysis
    ai_score = stock_rec.get('ai_score', 50)
    recommendation_text = stock_rec.get('recommendation', 'HOLD').upper()
    
    if 'STRONG BUY' in recommendation_text or 'BUY' in recommendation_text:
        rec_type = 'BUY'
    elif 'SELL' in recommendation_text:
        rec_type = 'SELL'
    else:
        rec_type = 'HOLD'
    
    current_price = stock_rec.get('current_price', 0)
    target_price = stock_rec.get('target_price', current_price)
    
    # Calculate stop loss (5% below entry for BUY, 5% above for SELL)
    if rec_type == 'BUY':
        stop_loss = current_price * 0.95
    elif rec_type == 'SELL':
        stop_loss = current_price * 1.05
    else:
        stop_loss = None
    
    # Determine confidence level
    if ai_score >= 80:
        confidence = 'High'
    elif ai_score >= 60:
        confidence = 'Medium'
    else:
        confidence = 'Low'
    
    return {
        'symbol': stock_rec.get('symbol', ''),
        'company_name': stock_rec.get('company_name', ''),
        'recommendation_type': rec_type,
        'entry_price': current_price,
        'target_price': target_price,
        'stop_loss': stop_loss,
        'ai_score': ai_score,
        'confidence_level': confidence,
        'reasoning': stock_rec.get('analysis', ''),
        'time_horizon': '1 Week'  # Default
    }