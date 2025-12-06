"""Meal planning and forecasting logic."""
from dataclasses import dataclass
from typing import List, Dict
from datetime import datetime, timedelta
from collections import defaultdict


@dataclass
class MealPlan:
    recipe_id: str
    recipe_name: str
    scheduled_date: datetime
    servings: int


class MealPlanner:
    """Handles meal planning and forecasting."""
    
    def __init__(self, recipe_store, inventory_db):
        self.recipe_store = recipe_store
        self.inventory_db = inventory_db
        self.meal_schedule: List[MealPlan] = []
    
    def create_weekly_plan(self, recipe_frequencies: Dict[str, int]) -> List[MealPlan]:
        """
        Create a weekly meal plan based on recipe frequencies.
        
        Args:
            recipe_frequencies: {recipe_id: times_per_week}
        """
        plan = []
        start_date = datetime.now()
        
        for recipe_id, frequency in recipe_frequencies.items():
            recipe = self.recipe_store.get_recipe(recipe_id)
            if not recipe:
                continue
            
            # Distribute meals across the week
            for i in range(frequency):
                scheduled_date = start_date + timedelta(days=i * (7 // frequency))
                plan.append(MealPlan(
                    recipe_id=recipe.id,
                    recipe_name=recipe.name,
                    scheduled_date=scheduled_date,
                    servings=recipe.servings
                ))
        
        self.meal_schedule = sorted(plan, key=lambda x: x.scheduled_date)
        return self.meal_schedule
    
    def compute_required_ingredients(self) -> Dict[str, float]:
        """Compute total ingredients needed for meal plan."""
        required = defaultdict(float)
        
        for meal in self.meal_schedule:
            recipe = self.recipe_store.get_recipe(meal.recipe_id)
            if recipe:
                for ingredient in recipe.ingredients:
                    # Normalize ingredient name
                    key = ingredient.name.lower()
                    required[key] += ingredient.quantity
        
        return dict(required)
    
    def get_shopping_needs(self) -> Dict[str, float]:
        """Get ingredients that need to be purchased."""
        required = self.compute_required_ingredients()
        deficit = self.inventory_db.check_deficit(required)
        return deficit
    
    def forecast_reorder_schedule(self) -> Dict[str, str]:
        """
        Forecast when items should be reordered.
        Returns: {ingredient: frequency} e.g., {'milk': 'weekly', 'spices': 'monthly'}
        """
        # Simple heuristic based on perishability
        perishable = ['milk', 'eggs', 'meat', 'fish', 'produce', 'vegetables', 'fruits']
        schedule = {}
        
        required = self.compute_required_ingredients()
        for ingredient in required.keys():
            if any(p in ingredient.lower() for p in perishable):
                schedule[ingredient] = 'weekly'
            else:
                schedule[ingredient] = 'monthly'
        
        return schedule
