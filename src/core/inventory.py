"""Inventory tracking and reconciliation."""
from dataclasses import dataclass
from typing import Dict, List
from datetime import datetime, timedelta
import json


@dataclass
class InventoryItem:
    name: str
    quantity: float
    unit: str
    expiry_date: datetime = None
    
    def to_dict(self) -> Dict:
        return {
            'name': self.name,
            'quantity': self.quantity,
            'unit': self.unit,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'InventoryItem':
        expiry = datetime.fromisoformat(data['expiry_date']) if data.get('expiry_date') else None
        return cls(
            name=data['name'],
            quantity=data['quantity'],
            unit=data['unit'],
            expiry_date=expiry
        )


class InventoryDB:
    """Manages inventory tracking."""
    
    def __init__(self, storage):
        self.storage = storage
        self._inventory: Dict[str, InventoryItem] = {}
    
    def load(self):
        """Load inventory from encrypted storage."""
        data = self.storage.read('inventory')
        if data:
            inventory_data = json.loads(data)
            self._inventory = {
                item['name']: InventoryItem.from_dict(item)
                for item in inventory_data
            }
    
    def save(self):
        """Save inventory to encrypted storage."""
        inventory_data = [item.to_dict() for item in self._inventory.values()]
        self.storage.write('inventory', json.dumps(inventory_data))
    
    def add_item(self, item: InventoryItem):
        """Add or update inventory item."""
        if item.name in self._inventory:
            # Merge quantities
            existing = self._inventory[item.name]
            existing.quantity += item.quantity
        else:
            self._inventory[item.name] = item
        self.save()
    
    def consume(self, name: str, quantity: float):
        """Consume quantity from inventory."""
        if name in self._inventory:
            self._inventory[name].quantity -= quantity
            if self._inventory[name].quantity <= 0:
                del self._inventory[name]
            self.save()
    
    def get_quantity(self, name: str) -> float:
        """Get available quantity of item."""
        return self._inventory.get(name, InventoryItem(name, 0, 'unit')).quantity
    
    def check_deficit(self, required: Dict[str, float]) -> Dict[str, float]:
        """Check what's missing from inventory."""
        deficit = {}
        for name, qty in required.items():
            available = self.get_quantity(name)
            if available < qty:
                deficit[name] = qty - available
        return deficit
    
    def list_items(self) -> List[InventoryItem]:
        """List all inventory items."""
        return list(self._inventory.values())
