import re
from typing import List, Dict, Any, Optional, Tuple
from decimal import Decimal
from src.core.models import (
    GroceryItemQuote,
    BasketComparisonResult,
    TillSlipItem,
    TillSlipAnalysisResult
)

class GroceryPriceAndSlipEngine:
    """
    South African Retail Price Comparison & Till Slip Ingestion Engine.
    - Differentiates strictly between 'Needs' (zero-rated staples, nutrition, hygiene, electricity)
      and 'Wants' (discretionary sodas, alcohol, takeaway snacks, luxury confectionery).
    - Compares prices across Shoprite, USave, Boxer, Pick n Pay, Checkers, and Spaza shops.
    - Analyzes till slips to calculate spending leakage and recommend automated micro-sweeps.
    """

    # Comprehensive price catalog across major South African outlets
    RETAIL_CATALOG = [
        {
            "item_id": "staple_maize_5kg",
            "item_name": "White Star Super Maize Meal 5kg",
            "standard_unit": "5kg",
            "classification": "NEED",
            "category": "Staple Food",
            "prices": {
                "USave": 65.99,
                "Shoprite": 68.99,
                "Boxer": 67.99,
                "Pick n Pay": 74.99,
                "Checkers": 72.99,
                "Local Spaza": 75.00
            }
        },
        {
            "item_id": "staple_oil_2l",
            "item_name": "Sunfoil Pure Sunflower Cooking Oil 2L",
            "standard_unit": "2L",
            "classification": "NEED",
            "category": "Staple Food",
            "prices": {
                "USave": 69.99,
                "Shoprite": 72.99,
                "Boxer": 71.50,
                "Pick n Pay": 79.99,
                "Checkers": 78.99,
                "Local Spaza": 82.00
            }
        },
        {
            "item_id": "staple_bread_white",
            "item_name": "Albany Superior Sliced White Bread 700g",
            "standard_unit": "1 loaf",
            "classification": "NEED",
            "category": "Staple Food",
            "prices": {
                "USave": 17.50,
                "Shoprite": 17.99,
                "Boxer": 17.80,
                "Pick n Pay": 19.99,
                "Checkers": 19.49,
                "Local Spaza": 20.00
            }
        },
        {
            "item_id": "staple_milk_2l",
            "item_name": "Clover Full Cream Fresh Milk 2L",
            "standard_unit": "2L",
            "classification": "NEED",
            "category": "Dairy",
            "prices": {
                "USave": 34.99,
                "Shoprite": 35.99,
                "Boxer": 36.50,
                "Pick n Pay": 39.99,
                "Checkers": 38.99,
                "Local Spaza": 42.00
            }
        },
        {
            "item_id": "staple_eggs_30",
            "item_name": "Large Eggs 30-Pack Tray",
            "standard_unit": "30-pack",
            "classification": "NEED",
            "category": "Dairy / Protein",
            "prices": {
                "USave": 74.99,
                "Shoprite": 77.99,
                "Boxer": 76.00,
                "Pick n Pay": 84.99,
                "Checkers": 82.99,
                "Local Spaza": 88.00
            }
        },
        {
            "item_id": "staple_rice_2kg",
            "item_name": "Tastic Parboiled Long Grain Rice 2kg",
            "standard_unit": "2kg",
            "classification": "NEED",
            "category": "Staple Food",
            "prices": {
                "USave": 38.99,
                "Shoprite": 39.99,
                "Boxer": 39.50,
                "Pick n Pay": 44.99,
                "Checkers": 43.99,
                "Local Spaza": 45.00
            }
        },
        {
            "item_id": "staple_sugar_2_5kg",
            "item_name": "Selati Pure White Sugar 2.5kg",
            "standard_unit": "2.5kg",
            "classification": "NEED",
            "category": "Staple Food",
            "prices": {
                "USave": 54.99,
                "Shoprite": 56.99,
                "Boxer": 55.50,
                "Pick n Pay": 61.99,
                "Checkers": 59.99,
                "Local Spaza": 64.00
            }
        },
        {
            "item_id": "staple_beans_410g",
            "item_name": "KOO Baked Beans in Tomato Sauce 410g",
            "standard_unit": "410g",
            "classification": "NEED",
            "category": "Staple Food",
            "prices": {
                "USave": 14.99,
                "Shoprite": 15.99,
                "Boxer": 15.50,
                "Pick n Pay": 17.99,
                "Checkers": 16.99,
                "Local Spaza": 18.00
            }
        },
        {
            "item_id": "hygiene_washing_powder_2kg",
            "item_name": "Sunlight 2-in-1 Hand Washing Powder 2kg",
            "standard_unit": "2kg",
            "classification": "NEED",
            "category": "Household & Hygiene",
            "prices": {
                "USave": 59.99,
                "Shoprite": 62.99,
                "Boxer": 61.00,
                "Pick n Pay": 69.99,
                "Checkers": 67.99,
                "Local Spaza": 72.00
            }
        },
        # Discretionary Wants
        {
            "item_id": "want_coke_2l",
            "item_name": "Coca-Cola Original Less Sugar 2L",
            "standard_unit": "2L",
            "classification": "WANT",
            "category": "Discretionary Beverage",
            "prices": {
                "USave": 26.99,
                "Shoprite": 27.99,
                "Boxer": 27.50,
                "Pick n Pay": 29.99,
                "Checkers": 29.49,
                "Local Spaza": 30.00
            }
        },
        {
            "item_id": "want_energy_drink",
            "item_name": "Monster Energy Drink Original 500ml",
            "standard_unit": "500ml",
            "classification": "WANT",
            "category": "Discretionary Beverage",
            "prices": {
                "USave": 21.99,
                "Shoprite": 22.99,
                "Boxer": 22.50,
                "Pick n Pay": 25.99,
                "Checkers": 24.99,
                "Local Spaza": 26.00
            }
        },
        {
            "item_id": "want_chips_125g",
            "item_name": "Simba Potato Chips Smoked Beef 120g",
            "standard_unit": "120g",
            "classification": "WANT",
            "category": "Discretionary Snacks",
            "prices": {
                "USave": 18.99,
                "Shoprite": 19.99,
                "Boxer": 19.50,
                "Pick n Pay": 22.99,
                "Checkers": 21.99,
                "Local Spaza": 23.00
            }
        },
        {
            "item_id": "want_chocolate_slab",
            "item_name": "Cadbury Dairy Milk Chocolate Slab 150g",
            "standard_unit": "150g",
            "classification": "WANT",
            "category": "Discretionary Snacks",
            "prices": {
                "USave": 29.99,
                "Shoprite": 31.99,
                "Boxer": 30.50,
                "Pick n Pay": 36.99,
                "Checkers": 34.99,
                "Local Spaza": 38.00
            }
        },
        {
            "item_id": "want_beer_6pack",
            "item_name": "Castle Lite Lager Cans 6x440ml",
            "standard_unit": "6-pack",
            "classification": "WANT",
            "category": "Alcohol / Entertainment",
            "prices": {
                "USave": 98.00,
                "Shoprite": 99.99,
                "Boxer": 99.00,
                "Pick n Pay": 109.99,
                "Checkers": 108.99,
                "Local Spaza": 120.00
            }
        }
    ]

    # Needs vs Wants classification taxonomy
    NEEDS_KEYWORDS = [
        "maize", "meal", "pap", "oil", "bread", "milk", "eggs", "rice", "sugar",
        "beans", "flour", "samp", "potatoes", "onions", "chicken", "beef", "salt",
        "soap", "powder", "toothpaste", "bleach", "pads", "toilet paper", "electricity", "water"
    ]

    WANTS_KEYWORDS = [
        "coke", "coca", "pepsi", "fanta", "sprite", "monster", "red bull", "energy",
        "chips", "simba", "doritos", "lays", "chocolate", "cadbury", "sweets", "candy",
        "beer", "cider", "wine", "vodka", "whisky", "cigarette", "tab", "takeaway", "burger", "pizza"
    ]

    @classmethod
    def get_all_catalog_items(cls) -> List[Dict[str, Any]]:
        return cls.RETAIL_CATALOG

    @classmethod
    def classify_item(cls, item_description: str) -> Tuple[str, str, Optional[str], float]:
        """
        Classifies an item into NEED or WANT with rationale and cheaper substitute advice.
        Returns: (classification, reason, alternative_suggestion, potential_saving_zar)
        """
        desc_lower = item_description.lower()

        # Check for wants first
        for kw in cls.WANTS_KEYWORDS:
            if kw in desc_lower:
                if kw in ["monster", "red bull", "energy"]:
                    return (
                        "WANT",
                        "Energy drink: High-margin discretionary stimulant.",
                        "Swap with home-brewed black tea/coffee or chilled water (save ~R18.00/drink).",
                        18.00
                    )
                elif kw in ["coke", "coca", "pepsi", "fanta", "sprite"]:
                    return (
                        "WANT",
                        "Carbonated soda: Non-essential added sugar expense.",
                        "Substitute with 1L diluted fruit concentrate/squash or water (save ~R15.00).",
                        15.00
                    )
                elif kw in ["chips", "simba", "doritos", "lays", "chocolate", "cadbury", "sweets"]:
                    return (
                        "WANT",
                        "Discretionary confectionery/snack: Low nutritional value per Rand.",
                        "Prepare boiled eggs or ground peanuts at home (save ~R14.00).",
                        14.00
                    )
                elif kw in ["beer", "cider", "wine", "vodka", "whisky"]:
                    return (
                        "WANT",
                        "Alcoholic beverage: Discretionary leisure expenditure.",
                        "Cap leisure units and allocate 50% of round price into emergency stokvel.",
                        45.00
                    )
                return (
                    "WANT",
                    "Discretionary convenience purchase.",
                    "Review if this purchase can be postponed to protect the R250 liquid buffer.",
                    10.00
                )

        # Check for needs
        for kw in cls.NEEDS_KEYWORDS:
            if kw in desc_lower:
                return (
                    "NEED",
                    "Essential subsistence staple / basic household nutrition and hygiene.",
                    None,
                    0.0
                )

        # Default classification: If zero-rated VAT indicator (*) is in text, it's a staple need
        if "*" in item_description:
            return ("NEED", "Zero-rated basic food staple under South African VAT Act.", None, 0.0)

        # Neutral fallback
        return ("NEED", "General household commodity.", None, 0.0)

    @classmethod
    def compare_grocery_basket(cls, item_ids: List[str]) -> BasketComparisonResult:
        """
        Calculates store-by-store basket totals, computes arbitrage savings,
        and isolates Needs vs Wants subtotals.
        """
        selected_quotes: List[GroceryItemQuote] = []
        store_names = ["USave", "Shoprite", "Boxer", "Pick n Pay", "Checkers", "Local Spaza"]
        store_totals = {store: 0.0 for store in store_names}
        total_needs = 0.0
        total_wants = 0.0

        for item_id in item_ids:
            found = next((item for item in cls.RETAIL_CATALOG if item["item_id"] == item_id), None)
            if not found:
                continue

            prices = found["prices"]
            for store, price in prices.items():
                store_totals[store] = round(store_totals[store] + price, 2)

            lowest_store = min(prices, key=prices.get)
            lowest_price = prices[lowest_store]
            priciest_store = max(prices, key=prices.get)
            highest_price = prices[priciest_store]
            variance = round(highest_price - lowest_price, 2)

            if found["classification"] == "NEED":
                total_needs += lowest_price
            else:
                total_wants += lowest_price

            selected_quotes.append(GroceryItemQuote(
                item_id=found["item_id"],
                item_name=found["item_name"],
                standard_unit=found["standard_unit"],
                classification=found["classification"],
                category=found["category"],
                prices_by_store=prices,
                cheapest_store=lowest_store,
                lowest_price_zar=lowest_price,
                highest_price_zar=highest_price,
                price_variance_zar=variance
            ))

        cheapest_store = min(store_totals, key=store_totals.get)
        priciest_store = max(store_totals, key=store_totals.get)
        potential_savings = round(store_totals[priciest_store] - store_totals[cheapest_store], 2)
        total_basket = total_needs + total_wants
        wants_pct = round((total_wants / total_basket * 100), 1) if total_basket > 0 else 0.0

        recommendation = (
            f"Buying this basket at {cheapest_store} costs R{store_totals[cheapest_store]:.2f}, "
            f"saving you R{potential_savings:.2f} compared to {priciest_store}. "
            f"Needs comprise R{total_needs:.2f} ({100-wants_pct:.0f}%), while Wants comprise R{total_wants:.2f} ({wants_pct:.0f}%). "
            f"You can safely sweep the R{potential_savings:.2f} saving directly into your Emergency Pocket!"
        )

        return BasketComparisonResult(
            items=selected_quotes,
            store_totals_zar=store_totals,
            cheapest_store=cheapest_store,
            priciest_store=priciest_store,
            potential_savings_zar=potential_savings,
            total_needs_cost_zar=round(total_needs, 2),
            total_wants_cost_zar=round(total_wants, 2),
            wants_percentage_of_basket=wants_pct,
            optimization_recommendation=recommendation
        )

    @classmethod
    def parse_and_analyze_till_slip(cls, receipt_text: str, language: str = "isiZulu") -> TillSlipAnalysisResult:
        """
        Parses South African till slip / receipt text, identifies store,
        extracts line items and prices, classifies every item as NEED or WANT,
        and computes discretionary spending leakage.
        """
        lines = receipt_text.strip().split("\n")
        store_detected = "South African Supermarket"
        date_detected = None

        # Detect store from header lines
        header_sample = " ".join(lines[:6]).upper()
        if "SHOPRITE" in header_sample:
            store_detected = "Shoprite"
        elif "CHECKERS" in header_sample:
            store_detected = "Checkers"
        elif "BOXER" in header_sample:
            store_detected = "Boxer Superstores"
        elif "USAVE" in header_sample:
            store_detected = "USave"
        elif "PICK N PAY" in header_sample or "PNP" in header_sample:
            store_detected = "Pick n Pay"
        elif "SPAZA" in header_sample:
            store_detected = "Local Spaza Store"

        # Regex for price parsing (e.g., R69.99, 69.99, R12.50)
        price_pattern = re.compile(r'(?:R\s*)?(\d{1,4}[.,]\d{2})')
        date_pattern = re.compile(r'(\d{2}[/-]\d{2}[/-]\d{2,4})')

        items: List[TillSlipItem] = []
        total_needs = Decimal('0.00')
        total_wants = Decimal('0.00')
        total_savings_suggested = Decimal('0.00')

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue

            # Look for date
            if not date_detected:
                d_match = date_pattern.search(line_str)
                if d_match:
                    date_detected = d_match.group(1)

            # Ignore total / change / subtotal lines
            line_upper = line_str.upper()
            if any(k in line_upper for k in ["TOTAL", "SUBTOTAL", "BALANCE", "CHANGE", "CASH", "CARD", "VAT", "TAX INVOICE", "TEL:", "TAX NO"]):
                continue

            # Extract price at end of line
            matches = list(price_pattern.finditer(line_str))
            if matches:
                last_match = matches[-1]
                price_val = float(last_match.group(1).replace(",", "."))
                item_name = line_str[:last_match.start()].strip()

                if len(item_name) < 2:
                    continue

                classification, reason, alternative, alt_saving = cls.classify_item(item_name)
                category = "Staple Food & Household" if classification == "NEED" else "Discretionary / Luxury"

                if classification == "NEED":
                    total_needs += Decimal(str(price_val))
                else:
                    total_wants += Decimal(str(price_val))
                    total_savings_suggested += Decimal(str(alt_saving))

                items.append(TillSlipItem(
                    name=item_name,
                    price_zar=price_val,
                    classification=classification,
                    category=category,
                    reason=reason,
                    alternative_suggestion=alternative,
                    potential_saving_zar=alt_saving
                ))

        total_spent = total_needs + total_wants
        wants_pct = round(float((total_wants / total_spent) * 100), 1) if total_spent > 0 else 0.0

        # Assess leakage
        if wants_pct > 30.0:
            leakage = (
                f"High Spending Leakage ({wants_pct}% Wants). R{float(total_wants):.2f} went to discretionary items "
                f"that threaten your upcoming 30-day liquidity buffer."
            )
        elif wants_pct > 15.0:
            leakage = (
                f"Moderate Spending Leakage ({wants_pct}% Wants). R{float(total_wants):.2f} discretionary spending. "
                "Minor substitution can unlock R40-R80 monthly savings."
            )
        else:
            leakage = (
                f"Healthy Disciplined Basket ({wants_pct}% Wants). Over {100-wants_pct:.0f}% of funds went to subsistence needs!"
            )

        # Vernacular localized summary advice
        if language == "isiZulu":
            advice = (
                f"I-Till slip yakwa-{store_detected} ibonisa ukuthi usebenzise u-R{float(total_spent):.2f}. "
                f"Izinto ezidingekayo: u-R{float(total_needs):.2f}. Izinto zokuchitha isikhathi (Wants): u-R{float(total_wants):.2f}. "
                f"Ungonga u-R{float(total_savings_suggested):.2f} ngokususa lezi zinto zokuzithokozisa!"
            )
        elif language == "Sesotho":
            advice = (
                f"Till slip ya {store_detected} e bontsha hore o sebedisitse R{float(total_spent):.2f}. "
                f"Tse hlokahalang: R{float(total_needs):.2f}. Ditakatso tse sa hlokahaleng: R{float(total_wants):.2f}. "
                f"O ka boloka R{float(total_savings_suggested):.2f} ka ho fokotsa ditakatso tsena."
            )
        elif language == "Afrikaans":
            advice = (
                f"Kasaslip van {store_detected} toon 'n totale besteding van R{float(total_spent):.2f}. "
                f"Noodsaaklikhede: R{float(total_needs):.2f}. Luukshede/Wense: R{float(total_wants):.2f}. "
                f"Jy kan R{float(total_savings_suggested):.2f} spaar deur goedkoper alternatiewe te kies!"
            )
        else:
            advice = (
                f"Your {store_detected} till slip totaled R{float(total_spent):.2f}. "
                f"Needs: R{float(total_needs):.2f} vs Wants: R{float(total_wants):.2f}. "
                f"By swapping discretionary snacks/drinks, you can unlock R{float(total_savings_suggested):.2f} for micro-savings."
            )

        return TillSlipAnalysisResult(
            store_detected=store_detected,
            slip_date=date_detected or "2026-10-08",
            total_spent_zar=round(float(total_spent), 2),
            total_needs_zar=round(float(total_needs), 2),
            total_wants_zar=round(float(total_wants), 2),
            wants_percentage=wants_pct,
            items=items,
            leakage_assessment=leakage,
            recommended_sweep_from_savings_zar=round(float(min(total_wants * Decimal('0.5'), total_savings_suggested)), 2),
            actionable_advice_vernacular=advice
        )
