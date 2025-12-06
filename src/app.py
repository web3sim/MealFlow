"""MealFlow Web UI."""
from flask import Flask, render_template, request, jsonify, redirect, url_for
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))

from storage.db import EncryptedStorage
from core.recipe import RecipeStore, Recipe, Ingredient
from core.inventory import InventoryDB, InventoryItem
from core.planner import MealPlanner
from core.cart import ShoppingCart
from integrations.marketplace import MarketplaceAPI

app = Flask(__name__)

# Initialize components
storage = EncryptedStorage('data')
recipe_store = RecipeStore(storage)
inventory_db = InventoryDB(storage)
marketplace = MarketplaceAPI(sandbox=True)

# Load data
recipe_store.load()
inventory_db.load()

# Add sample recipes if none exist
def init_sample_recipes():
    """Initialize sample recipes for testing."""
    if len(recipe_store.list_recipes()) == 0:
        samples = [
            Recipe(
                id='pasta-carbonara',
                name='Spaghetti Carbonara',
                servings=4,
                ingredients=[
                    Ingredient('spaghetti', 1.0, 'lb'),
                    Ingredient('eggs', 4.0, 'unit'),
                    Ingredient('bacon', 0.5, 'lb'),
                    Ingredient('parmesan cheese', 1.0, 'cup'),
                    Ingredient('black pepper', 1.0, 'tsp')
                ],
                instructions='Cook pasta. Fry bacon until crispy. Mix eggs and cheese. Combine hot pasta with bacon, then add egg mixture off heat. Season with pepper.'
            ),
            Recipe(
                id='chicken-stir-fry',
                name='Chicken Stir Fry',
                servings=4,
                ingredients=[
                    Ingredient('chicken breast', 1.5, 'lb'),
                    Ingredient('broccoli', 2.0, 'cup'),
                    Ingredient('bell peppers', 2.0, 'unit'),
                    Ingredient('soy sauce', 0.25, 'cup'),
                    Ingredient('garlic', 3.0, 'clove'),
                    Ingredient('ginger', 1.0, 'tbsp'),
                    Ingredient('rice', 2.0, 'cup')
                ],
                instructions='Cook rice. Cut chicken into cubes. Stir-fry chicken with garlic and ginger. Add vegetables and soy sauce. Serve over rice.'
            ),
            Recipe(
                id='greek-salad',
                name='Greek Salad',
                servings=4,
                ingredients=[
                    Ingredient('cucumber', 2.0, 'unit'),
                    Ingredient('tomatoes', 4.0, 'unit'),
                    Ingredient('red onion', 1.0, 'unit'),
                    Ingredient('feta cheese', 0.5, 'lb'),
                    Ingredient('olives', 1.0, 'cup'),
                    Ingredient('olive oil', 0.25, 'cup'),
                    Ingredient('lemon', 1.0, 'unit')
                ],
                instructions='Chop vegetables. Crumble feta. Mix all ingredients. Dress with olive oil and lemon juice. Season with salt and oregano.'
            )
        ]
        for recipe in samples:
            recipe_store.add_recipe(recipe)

init_sample_recipes()


@app.route('/')
def index():
    """Home page."""
    return render_template('index.html')


@app.route('/recipes')
def recipes():
    """Recipe management page."""
    all_recipes = recipe_store.list_recipes()
    return render_template('recipes.html', recipes=all_recipes)


@app.route('/api/recipes', methods=['GET', 'POST'])
def api_recipes():
    """Recipe API."""
    if request.method == 'POST':
        data = request.json
        ingredients = [
            Ingredient(
                name=ing['name'],
                quantity=float(ing['quantity']),
                unit=ing['unit']
            ) for ing in data.get('ingredients', [])
        ]
        recipe = Recipe(
            id=data['id'],
            name=data['name'],
            servings=int(data['servings']),
            instructions=data.get('instructions', ''),
            ingredients=ingredients
        )
        recipe_store.add_recipe(recipe)
        return jsonify({'status': 'success', 'recipe': recipe.to_dict()})
    
    recipes = [r.to_dict() for r in recipe_store.list_recipes()]
    return jsonify({'recipes': recipes})


@app.route('/inventory')
def inventory():
    """Inventory management page."""
    items = inventory_db.list_items()
    return render_template('inventory.html', items=items)


@app.route('/api/inventory', methods=['GET', 'POST'])
def api_inventory():
    """Inventory API."""
    if request.method == 'POST':
        data = request.json
        item = InventoryItem(
            name=data['name'],
            quantity=float(data['quantity']),
            unit=data['unit']
        )
        inventory_db.add_item(item)
        return jsonify({'status': 'success'})
    
    items = [item.to_dict() for item in inventory_db.list_items()]
    return jsonify({'items': items})


@app.route('/planner')
def planner():
    """Meal planner page."""
    recipes = recipe_store.list_recipes()
    return render_template('planner.html', recipes=recipes)


@app.route('/api/plan', methods=['POST'])
def api_plan():
    """Create meal plan."""
    data = request.json
    frequencies = {k: int(v) for k, v in data.get('frequencies', {}).items()}
    
    planner = MealPlanner(recipe_store, inventory_db)
    meal_plan = planner.create_weekly_plan(frequencies)
    deficit = planner.get_shopping_needs()
    
    plan_data = [
        {
            'recipe_id': meal.recipe_id,
            'recipe_name': meal.recipe_name,
            'date': meal.scheduled_date.strftime('%A, %B %d'),
            'servings': meal.servings
        } for meal in meal_plan
    ]
    
    return jsonify({
        'status': 'success',
        'meal_plan': plan_data,
        'shopping_needs': deficit
    })


@app.route('/cart')
def cart():
    """Shopping cart page."""
    return render_template('cart.html')


@app.route('/api/cart/generate', methods=['POST'])
def api_generate_cart():
    """Generate shopping cart from deficit."""
    data = request.json
    deficit = data.get('deficit', {})
    
    shopping_cart = ShoppingCart(marketplace)
    shopping_cart.generate_from_deficit(deficit)
    shopping_cart.deduplicate()
    
    cart_data = {
        'items': [item.to_dict() for item in shopping_cart.items],
        'total': shopping_cart.get_total_cost()
    }
    
    return jsonify({'status': 'success', 'cart': cart_data})


@app.route('/api/order', methods=['POST'])
def api_order():
    """Place order."""
    data = request.json
    cart_items = data.get('items', [])
    
    result = marketplace.place_order(cart_items, user_approval=True)
    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
