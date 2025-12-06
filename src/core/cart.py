"""Shopping cart generation and optimization."""
from dataclasses import dataclass
from typing import List, Dict, Optional
import json


@dataclass
class CartItem:
    name: str
    quantity: float
    unit: str
    product_id: Optional[str] = None
    package_size: Optional[float] = None
    price: Optional[float] = None
    
    def to_dict(self) -> Dict:
        return {
            'name': self.name,
            'quantity': self.quantity,
            'unit': self.unit,
            'product_id': self.product_id,
            'package_size': self.package_size,
            'price': self.price
        }


class ShoppingCart:
    """Manages shopping cart generation and optimization."""
    
    def __init__(self, marketplace):
        self.marketplace = marketplace
        self.items: List[CartItem] = []
    
    def generate_from_deficit(self, deficit: Dict[str, float]) -> List[CartItem]:
        """Generate shopping cart from ingredient deficit."""
        self.items = []
        
        for ingredient, quantity in deficit.items():
            # Search marketplace for product
            products = self.marketplace.search_product(ingredient)
            
            if products:
                # Choose optimal package size
                best_product = self._choose_optimal_package(products, quantity)
                self.items.append(CartItem(
                    name=ingredient,
                    quantity=quantity,
                    unit='unit',
                    product_id=best_product.get('id'),
                    package_size=best_product.get('size'),
                    price=best_product.get('price')
                ))
            else:
                # No match found, add without product ID
                self.items.append(CartItem(
                    name=ingredient,
                    quantity=quantity,
                    unit='unit'
                ))
        
        return self.items
    
    def _choose_optimal_package(self, products: List[Dict], required_qty: float) -> Dict:
        """Choose package size that minimizes waste and cost."""
        best = None
        best_score = float('inf')
        
        for product in products:
            size = product.get('size', 1.0)
            price = product.get('price', 0.0)
            
            # Calculate packages needed
            packages_needed = (required_qty + size - 1) // size  # Ceiling division
            total_cost = packages_needed * price
            waste = (packages_needed * size) - required_qty
            
            # Score: minimize cost per use + waste penalty
            score = total_cost + (waste * 0.1)
            
            if score < best_score:
                best_score = score
                best = product
        
        return best or products[0]
    
    def deduplicate(self):
        """Merge duplicate items in cart."""
        merged = {}
        for item in self.items:
            key = (item.name, item.product_id)
            if key in merged:
                merged[key].quantity += item.quantity
            else:
                merged[key] = item
        self.items = list(merged.values())
    
    def get_total_cost(self) -> float:
        """Calculate total cart cost."""
        return sum(item.price or 0.0 for item in self.items)
    
    def to_dict(self) -> Dict:
        """Export cart as dictionary."""
        return {
            'items': [item.to_dict() for item in self.items],
            'total_cost': self.get_total_cost()
        }
