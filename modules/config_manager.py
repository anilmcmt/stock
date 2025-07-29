#!/usr/bin/env python3
"""
Configuration Manager
Handles persistent storage of auto-trading settings
"""

import json
import os
from typing import Dict, Any
from datetime import datetime

class ConfigManager:
    def __init__(self):
        """Initialize configuration manager"""
        self.config_file = "data/trading_config.json"
        self.default_config = {
            "auto_trading_enabled": False,
            "max_position_size": 50000,
            "risk_per_trade": 0.02,
            "max_daily_trades": 10,
            "broker": "groww",
            "last_updated": None
        }
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        
        # Load existing config or create default
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    merged_config = self.default_config.copy()
                    merged_config.update(config)
                    return merged_config
            else:
                return self.default_config.copy()
        except Exception as e:
            print(f"Error loading config: {e}")
            return self.default_config.copy()
    
    def save_config(self) -> bool:
        """Save configuration to file"""
        try:
            self.config["last_updated"] = datetime.now().isoformat()
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> bool:
        """Set configuration value and save"""
        self.config[key] = value
        return self.save_config()
    
    def update(self, updates: Dict[str, Any]) -> bool:
        """Update multiple configuration values"""
        self.config.update(updates)
        return self.save_config()
    
    def reset_to_defaults(self) -> bool:
        """Reset configuration to defaults"""
        self.config = self.default_config.copy()
        return self.save_config()
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration values"""
        return self.config.copy()
    
    def is_auto_trading_enabled(self) -> bool:
        """Check if auto-trading is enabled"""
        return self.config.get("auto_trading_enabled", False)
    
    def enable_auto_trading(self, enabled: bool = True) -> bool:
        """Enable or disable auto-trading"""
        return self.set("auto_trading_enabled", enabled)
    
    def get_trading_settings(self) -> Dict[str, Any]:
        """Get all trading-related settings"""
        return {
            "auto_trading_enabled": self.config.get("auto_trading_enabled", False),
            "max_position_size": self.config.get("max_position_size", 50000),
            "risk_per_trade": self.config.get("risk_per_trade", 0.02),
            "max_daily_trades": self.config.get("max_daily_trades", 10),
            "broker": self.config.get("broker", "groww")
        }
    
    def update_trading_settings(self, settings: Dict[str, Any]) -> bool:
        """Update trading settings"""
        valid_keys = ["max_position_size", "risk_per_trade", "max_daily_trades", "auto_trading_enabled"]
        updates = {k: v for k, v in settings.items() if k in valid_keys}
        return self.update(updates)