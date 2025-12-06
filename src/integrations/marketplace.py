"""Marketplace integration (Amazon/Walmart sandbox)."""
import requests
from typing import List, Dict, Optional


class MarketplaceAPI:
    """Interface for marketplace APIs."""
    
    def __init__(self, api_key: str = None, sandbox: bool = True):
        self.api_key = api_key
        self.sandbox = sandbox
        self.base_url = "https://sandbox.marketplace.example.com/api/v1"
    
    def search_product(self, query: str) -> List[Dict]:
        """
        Search for products by ingredient name.
        Returns list of products with id, name, size, price.
        """
        if self.sandbox:
            # Mock response for sandbox
            return self._mock_search(query)
        
        try:
            response = requests.get(
                f"{self.base_url}/products/search",
                params={'q': query},
                headers={'Authorization': f'Bearer {self.api_key}'}
            )
            response.raise_for_status()
            return response.json().get('products', [])
        except requests.RequestException as e:
            print(f"Marketplace search error: {e}")
            return []
    
    def _mock_search(self, query: str) -> List[Dict]:
        """Mock product search for testing."""
        # Comprehensive mock data with realistic prices
        mock_products = {
            'spaghetti': [
                {'id': 'PASTA-001', 'name': 'Spaghetti 1lb', 'size': 1.0, 'price': 1.99},
                {'id': 'PASTA-002', 'name': 'Spaghetti 2lb', 'size': 2.0, 'price': 3.49}
            ],
            'pasta': [
                {'id': 'PASTA-001', 'name': 'Spaghetti 1lb', 'size': 1.0, 'price': 1.99},
                {'id': 'PASTA-002', 'name': 'Spaghetti 2lb', 'size': 2.0, 'price': 3.49}
            ],
            'eggs': [
                {'id': 'EGG-001', 'name': 'Large Eggs 12ct', 'size': 12.0, 'price': 3.49},
                {'id': 'EGG-002', 'name': 'Large Eggs 18ct', 'size': 18.0, 'price': 4.99}
            ],
            'bacon': [
                {'id': 'BACON-001', 'name': 'Bacon 1lb', 'size': 1.0, 'price': 6.99},
                {'id': 'BACON-002', 'name': 'Bacon 12oz', 'size': 0.75, 'price': 5.49}
            ],
            'parmesan': [
                {'id': 'CHEESE-001', 'name': 'Parmesan Cheese 8oz', 'size': 0.5, 'price': 4.99},
                {'id': 'CHEESE-002', 'name': 'Parmesan Cheese 16oz', 'size': 1.0, 'price': 8.99}
            ],
            'cheese': [
                {'id': 'CHEESE-001', 'name': 'Parmesan Cheese 8oz', 'size': 0.5, 'price': 4.99},
                {'id': 'CHEESE-002', 'name': 'Parmesan Cheese 16oz', 'size': 1.0, 'price': 8.99}
            ],
            'pepper': [
                {'id': 'SPICE-001', 'name': 'Black Pepper 2oz', 'size': 1.0, 'price': 2.99}
            ],
            'chicken': [
                {'id': 'CHICKEN-001', 'name': 'Chicken Breast 1lb', 'size': 1.0, 'price': 5.99},
                {'id': 'CHICKEN-002', 'name': 'Chicken Breast 2lb', 'size': 2.0, 'price': 10.99}
            ],
            'breast': [
                {'id': 'CHICKEN-001', 'name': 'Chicken Breast 1lb', 'size': 1.0, 'price': 5.99},
                {'id': 'CHICKEN-002', 'name': 'Chicken Breast 2lb', 'size': 2.0, 'price': 10.99}
            ],
            'broccoli': [
                {'id': 'VEG-001', 'name': 'Fresh Broccoli 1lb', 'size': 1.0, 'price': 2.49}
            ],
            'bell': [
                {'id': 'VEG-002', 'name': 'Bell Peppers 3-pack', 'size': 3.0, 'price': 3.99}
            ],
            'peppers': [
                {'id': 'VEG-002', 'name': 'Bell Peppers 3-pack', 'size': 3.0, 'price': 3.99}
            ],
            'soy': [
                {'id': 'SAUCE-001', 'name': 'Soy Sauce 10oz', 'size': 0.625, 'price': 2.99}
            ],
            'sauce': [
                {'id': 'SAUCE-001', 'name': 'Soy Sauce 10oz', 'size': 0.625, 'price': 2.99}
            ],
            'garlic': [
                {'id': 'VEG-003', 'name': 'Garlic Bulb 3-pack', 'size': 3.0, 'price': 1.99}
            ],
            'ginger': [
                {'id': 'SPICE-002', 'name': 'Fresh Ginger 4oz', 'size': 0.25, 'price': 1.49}
            ],
            'rice': [
                {'id': 'RICE-001', 'name': 'White Rice 2lb', 'size': 2.0, 'price': 3.49},
                {'id': 'RICE-002', 'name': 'White Rice 5lb', 'size': 5.0, 'price': 7.99}
            ],
            'cucumber': [
                {'id': 'VEG-004', 'name': 'Cucumber 2-pack', 'size': 2.0, 'price': 1.99}
            ],
            'tomatoes': [
                {'id': 'VEG-005', 'name': 'Tomatoes 1lb', 'size': 1.0, 'price': 2.99}
            ],
            'tomato': [
                {'id': 'VEG-005', 'name': 'Tomatoes 1lb', 'size': 1.0, 'price': 2.99}
            ],
            'onion': [
                {'id': 'VEG-006', 'name': 'Red Onion 2lb', 'size': 2.0, 'price': 2.49}
            ],
            'feta': [
                {'id': 'CHEESE-003', 'name': 'Feta Cheese 8oz', 'size': 0.5, 'price': 4.49}
            ],
            'olives': [
                {'id': 'OLIVE-001', 'name': 'Kalamata Olives 12oz', 'size': 0.75, 'price': 3.99}
            ],
            'olive': [
                {'id': 'OIL-001', 'name': 'Olive Oil 16oz', 'size': 1.0, 'price': 7.99}
            ],
            'oil': [
                {'id': 'OIL-001', 'name': 'Olive Oil 16oz', 'size': 1.0, 'price': 7.99}
            ],
            'lemon': [
                {'id': 'FRUIT-001', 'name': 'Lemons 5-pack', 'size': 5.0, 'price': 2.99}
            ],
            'milk': [
                {'id': 'MILK-001', 'name': 'Whole Milk 1 Gallon', 'size': 1.0, 'price': 4.99},
                {'id': 'MILK-002', 'name': 'Whole Milk Half Gallon', 'size': 0.5, 'price': 2.99}
            ],
            'flour': [
                {'id': 'FLOUR-001', 'name': 'All-Purpose Flour 5lb', 'size': 5.0, 'price': 3.99}
            ]
        }
        
        query_lower = query.lower()
        # Try to find exact or partial matches
        for key, products in mock_products.items():
            if key in query_lower or query_lower in key:
                return products
        
        # Default fallback product if nothing matches
        return [{'id': 'GENERIC-001', 'name': f'{query} (Generic)', 'size': 1.0, 'price': 4.99}]
    
    def place_order(self, cart_items: List[Dict], user_approval: bool = False) -> Dict:
        """
        Place order with marketplace.
        Requires user approval before submission.
        """
        if not user_approval:
            return {'status': 'pending_approval', 'message': 'User approval required'}
        
        if self.sandbox:
            return self._mock_order(cart_items)
        
        try:
            response = requests.post(
                f"{self.base_url}/orders",
                json={'items': cart_items},
                headers={'Authorization': f'Bearer {self.api_key}'}
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {'status': 'error', 'message': str(e)}
    
    def _mock_order(self, cart_items: List[Dict]) -> Dict:
        """Mock order placement for testing."""
        return {
            'status': 'success',
            'order_id': 'ORD-MOCK-12345',
            'items': cart_items,
            'message': 'Sandbox order placed successfully'
        }
