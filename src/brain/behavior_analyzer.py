import re
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from datetime import datetime

@dataclass
class CleanedTransaction:
    raw_string: str
    merchant: str
    category: str
    sub_category: str
    amount: float
    date: datetime
    is_recurring: bool

class FinancialBehaviorAnalyzer:
    """
    Financial Behavior Analysis Module
    Implements the pipeline: Parsing -> NLP Cleaning -> Categorization -> Behavioral Analysis.
    """
    
    # Hierarchical Category Mapping
    CATEGORY_MAP = {
        "Food & Drink": {
            "Groceries": ["shoprite", "pick n pay", "checkers", "usave", "spar", "woolworths food"],
            "Restaurants": ["mcdonalds", "kfc", "steers", "burger king", "coffee shop", "starbucks", "restaurant"],
        },
        "Transport": {
            "Fuel": ["shell", "bp", "engen", "total", "sasol", "fuel", "petrol"],
            "Transit": ["gautrain", "uber", "bolt", "taxi", "bus"],
        },
        "Housing & Bills": {
            "Rent": ["rent", "lease", "landlord"],
            "Utilities": ["electricity", "water", "municipality", "eskom"],
            "Insurance": ["discovery", "old mutual", "sanlam", "insurance"],
        },
        "Lifestyle": {
            "Subscriptions": ["netflix", "spotify", "disney+", "icloud", "amazon prime"],
            "Entertainment": ["cinema", "gaming", "steam", "playstation", "casino"],
        }
    }

    def __init__(self):
        # Simple cache for merchant matching to emulate rule-based parsing
        self.merchant_cache = {}

    def clean_merchant_name(self, raw_string: str) -> str:
        """
        NLP-lite: Cleans messy transaction strings.
        Example: "TST* COFFEE SHOP #4521 NY" -> "Coffee Shop"
        """
        # Remove common transaction noise
        cleaned = re.sub(r'(TST\*|#\d+|[A-Z]{2}$|\s\d{4,})', '', raw_string, flags=re.IGNORECASE)
        cleaned = cleaned.strip().strip('*').strip('-')
        
        # Simple title casing for consistency
        return cleaned.title()

    def categorize_transaction(self, merchant: str, raw_string: str) -> Tuple[str, str]:
        """
        Classification & Categorization: Assigns hierarchical categories.
        """
        merchant_lower = merchant.lower()
        raw_lower = raw_string.lower()

        for category, sub_cats in self.CATEGORY_MAP.items():
            for sub_cat, keywords in sub_cats.items():
                if any(kw in merchant_lower or kw in raw_lower for kw in keywords):
                    return category, sub_cat
        
        return "Uncategorized", "General"

    def is_recurring(self, amount: float, raw_string: str) -> bool:
        """
        Rule-Based Parsing: Detects predictable bills based on keywords or value.
        """
        recurring_keywords = ["subscription", "monthly", "insurance", "rent", "netflix", "spotify"]
        if any(kw in raw_string.lower() for kw in recurring_keywords):
            return True
        return False

    def process_transaction_log(self, raw_logs: List[Dict[str, Any]]) -> List[CleanedTransaction]:
        """
        Full Pipeline Execution
        Input: List of dicts with {'date', 'description', 'amount'}
        """
        cleaned_data = []
        for log in raw_logs:
            raw_desc = log.get('description', '')
            amount = float(log.get('amount', 0.0))
            date = log.get('date', datetime.now())

            merchant = self.clean_merchant_name(raw_desc)
            category, sub_category = self.categorize_transaction(merchant, raw_desc)
            recurring = self.is_recurring(amount, raw_desc)

            cleaned_data.append(CleanedTransaction(
                raw_string=raw_desc,
                merchant=merchant,
                category=category,
                sub_category=sub_category,
                amount=amount,
                date=date,
                is_recurring=recurring
            ))
        return cleaned_data

    def analyze_behavioral_patterns(self, transactions: List[CleanedTransaction]) -> Dict[str, Any]:
        """
        Behavioral Clustering: Identifies lifestyle creep and spending spikes.
        """
        if not transactions:
            return {}

        category_spend = {}
        for tx in transactions:
            category_spend[tx.category] = category_spend.get(tx.category, 0.0) + tx.amount

        total_spend = sum(tx.amount for tx in transactions)
        
        # Identify "Leakage" (High proportion of non-essential spending)
        lifestyle_creep = (category_spend.get("Lifestyle", 0.0) / total_spend) if total_spend > 0 else 0
        
        return {
            "category_breakdown": category_spend,
            "lifestyle_creep_index": round(lifestyle_creep, 3),
            "total_spend": round(total_spend, 2),
            "critical_leaks": [cat for cat, amt in category_spend.items() if amt > (total_spend * 0.4)],
        }
