import json


class CostManager:
    def __init__(self, path='products_and_recipes.json'):
        self.path = path
        self.products_and_recipes = self.load_products_and_recipes(path)
    
    def load_products_and_recipes(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_products_and_recipes(self, products_and_recipes):
        self.products_and_recipes = products_and_recipes

        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.products_and_recipes, f, ensure_ascii=False, indent=4)

    def recipes(self):
        recipes = self.products_and_recipes['recipes']
        return recipes

    def products(self):
        products = self.products_and_recipes['products']
        return products
    
    def list_recipes(self):
        return list(self.products_and_recipes['recipes'])

    def list_products(self):
        return list(self.products_and_recipes['products'])