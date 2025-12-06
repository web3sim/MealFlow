"""MealFlow CLI entry point."""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from storage.db import EncryptedStorage
from core.recipe import RecipeStore, Recipe, Ingredient
from core.inventory import InventoryDB, InventoryItem
from core.planner import MealPlanner
from core.cart import ShoppingCart
from integrations.marketplace import MarketplaceAPI


def demo_workflow():
    """Demonstrate the MealFlow workflow."""
    print("=== MealFlow Demo ===\n")
    
    # Initialize components
    storage = EncryptedStorage('data')
    recipe_store = RecipeStore(storage)
    inventory_db = InventoryDB(storage)
    marketplace = MarketplaceAPI(sandbox=True)
    
    # Load existing data
    recipe_store.load()
    inventory_db.load()
    
    # Step 1: Add sample recipes
    print("1. Adding sample recipes...")
    pasta_recipe = Recipe(
        id='pasta-001',
        name='Spaghetti Carbonara',
        servings=4,
        ingredients=[
            Ingredient('spaghetti', 1.0, 'lb'),
            Ingredient('eggs', 4.0, 'unit'),
            Ingredient('bacon', 0.5, 'lb'),
            Ingredient('parmesan', 1.0, 'cup')
        ],
        instructions='Cook pasta, fry bacon, mix with eggs and cheese.'
    )
    recipe_store.add_recipe(pasta_recipe)
    print(f"   Added: {pasta_recipe.name}")
    
    # Step 2: Check inventory
    print("\n2. Current inventory:")
    inventory_db.add_item(InventoryItem('eggs', 6.0, 'unit'))
    for item in inventory_db.list_items():
        print(f"   {item.name}: {item.quantity} {item.unit}")
    
    # Step 3: Create meal plan
    print("\n3. Creating weekly meal plan...")
    planner = MealPlanner(recipe_store, inventory_db)
    meal_plan = planner.create_weekly_plan({'pasta-001': 2})  # 2x per week
    for meal in meal_plan:
        print(f"   {meal.scheduled_date.strftime('%A')}: {meal.recipe_name}")
    
    # Step 4: Compute shopping needs
    print("\n4. Computing shopping needs...")
    deficit = planner.get_shopping_needs()
    for ingredient, qty in deficit.items():
        print(f"   Need: {qty} {ingredient}")
    
    # Step 5: Generate shopping cart
    print("\n5. Generating shopping cart...")
    cart = ShoppingCart(marketplace)
    cart.generate_from_deficit(deficit)
    cart.deduplicate()
    
    print(f"   Cart items: {len(cart.items)}")
    for item in cart.items:
        status = f"(${item.price})" if item.price else "(not found)"
        print(f"   - {item.name}: {item.quantity} {status}")
    print(f"   Total: ${cart.get_total_cost():.2f}")
    
    # Step 6: Approval flow (simulated)
    print("\n6. Order approval...")
    print("   [User would review and approve here]")
    user_approved = True
    
    if user_approved:
        order_result = marketplace.place_order(
            [item.to_dict() for item in cart.items],
            user_approval=True
        )
        print(f"   Order status: {order_result['status']}")
        if order_result.get('order_id'):
            print(f"   Order ID: {order_result['order_id']}")
    
    print("\n=== Demo Complete ===")


def main():
    """Main entry point."""
    if len(sys.argv) > 1 and sys.argv[1] == 'demo':
        demo_workflow()
    else:
        print("MealFlow - Inventory-Aware Meal Planner")
        print("\nUsage:")
        print("  python src/main.py demo    # Run demo workflow")
        print("\nFull CLI coming soon...")


if __name__ == '__main__':
    main()
