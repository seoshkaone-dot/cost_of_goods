import json


class CostManager:
    def __init__(self, path='cost_price_and_recipes.json'):
        self.cost_price_and_recipes = self.load_cost_price_and_recipes(path)
    
    def load_cost_price_and_recipes(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_names(self):
        return list(self.cost_price_and_recipes)
    
    def get_ingredients(self, recipe_name):
        return list(self.recipes[recipe_name])