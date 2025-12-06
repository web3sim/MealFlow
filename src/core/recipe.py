"""Recipe parsing and management."""
from dataclasses import dataclass
from typing import List, Dict
import json


@dataclass
class Ingredient:
    name: str
    quantity: float
    unit: str
    sku: str = None  # Marketplace SKU


@dataclass
class Recipe:
    id: str
    name: str
    ingredients: List[Ingredient]
    servings: int
    instructions: str = ""
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'name': self.name,
            'servings': self.servings,
            'instructions': self.instructions,
            'ingredients': [
                {'name': i.name, 'quantity': i.quantity, 'unit': i.unit, 'sku': i.sku}
                for i in self.ingredients
            ]
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Recipe':
        ingredients = [
            Ingredient(**ing) for ing in data.get('ingredients', [])
        ]
        return cls(
            id=data['id'],
            name=data['name'],
            servings=data['servings'],
            instructions=data.get('instructions', ''),
            ingredients=ingredients
        )


class RecipeStore:
    """Manages user recipes."""
    
    def __init__(self, storage):
        self.storage = storage
        self._recipes = {}
    
    def load(self):
        """Load recipes from encrypted storage."""
        data = self.storage.read('recipes')
        if data:
            recipes_data = json.loads(data)
            self._recipes = {
                r['id']: Recipe.from_dict(r) for r in recipes_data
            }
    
    def save(self):
        """Save recipes to encrypted storage."""
        recipes_data = [r.to_dict() for r in self._recipes.values()]
        self.storage.write('recipes', json.dumps(recipes_data))
    
    def add_recipe(self, recipe: Recipe):
        """Add or update a recipe."""
        self._recipes[recipe.id] = recipe
        self.save()
    
    def get_recipe(self, recipe_id: str) -> Recipe:
        """Get recipe by ID."""
        return self._recipes.get(recipe_id)
    
    def list_recipes(self) -> List[Recipe]:
        """List all recipes."""
        return list(self._recipes.values())
    
    def parse_ingredient_text(self, text: str) -> Ingredient:
        """Parse ingredient from text (e.g., '2 cups flour')."""
        parts = text.strip().split(maxsplit=2)
        if len(parts) >= 3:
            return Ingredient(name=parts[2], quantity=float(parts[0]), unit=parts[1])
        elif len(parts) == 2:
            return Ingredient(name=parts[1], quantity=float(parts[0]), unit='unit')
        else:
            return Ingredient(name=text, quantity=1.0, unit='unit')
