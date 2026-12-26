import json
import os


class CostManager:
    def __init__(self, path=None):
        if path is None:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'products_and_recipes.json')
        self.path = os.path.abspath(path)
        self.products_and_recipes = self.load_products_and_recipes(self.path)

    def load_products_and_recipes(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if not isinstance(data, dict):
            raise ValueError('Файл данных должен содержать объект JSON')
        if not isinstance(data.get('products'), dict):
            raise ValueError('В данных отсутствует раздел «products»')
        if not isinstance(data.get('recipes'), dict):
            raise ValueError('В данных отсутствует раздел «recipes»')
        return data

    def save_products_and_recipes(self, products_and_recipes):
        self.products_and_recipes = products_and_recipes
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(self.products_and_recipes, f, ensure_ascii=False, indent=4)

    def recipes(self):
        return self.products_and_recipes['recipes']

    def products(self):
        return self.products_and_recipes['products']

    def list_recipes(self):
        return list(self.recipes())

    def list_products(self):
        return list(self.products())

    def set_product_price(self, name, price):
        if name not in self.products():
            raise KeyError('Неизвестный продукт: %s' % name)
        try:
            price = float(str(price).strip().replace(',', '.'))
        except (TypeError, ValueError):
            raise ValueError('Введите корректную цену')
        if price < 0:
            raise ValueError('Цена не может быть отрицательной')

        self.products()[name] = price
        self.save_products_and_recipes(self.products_and_recipes)
        return price

    def update_product_price(self, name, price):
        return self.set_product_price(name, price)

    def add_recipe(self, name, ingredients):
        name = str(name).strip()
        if not name:
            raise ValueError('Введите название рецепта')
        if name in self.recipes():
            raise KeyError('Рецепт уже существует: %s' % name)
        if not isinstance(ingredients, dict) or not ingredients:
            raise ValueError('Добавьте хотя бы один ингредиент')

        recipe = {}
        for ingredient_name, grams in ingredients.items():
            ingredient_name = str(ingredient_name).strip()
            if not ingredient_name:
                raise ValueError('Название ингредиента не может быть пустым')
            if ingredient_name not in self.products():
                raise KeyError('Неизвестный продукт: %s' % ingredient_name)
            try:
                grams = float(str(grams).strip().replace(',', '.'))
            except (TypeError, ValueError):
                raise ValueError('Введите корректный вес для продукта: %s' % ingredient_name)
            if grams <= 0:
                raise ValueError('Вес ингредиента должен быть больше нуля')
            recipe[ingredient_name] = grams

        self.recipes()[name] = recipe
        self.save_products_and_recipes(self.products_and_recipes)
        return recipe

    def delete_recipe(self, name):
        name = str(name).strip()
        if name not in self.recipes():
            raise KeyError('Неизвестный рецепт: %s' % name)
        del self.recipes()[name]
        self.save_products_and_recipes(self.products_and_recipes)

    def calculate_recipe(self, recipe_name, markup_percent=0):
        if recipe_name not in self.recipes():
            raise KeyError('Неизвестный рецепт: %s' % recipe_name)

        try:
            markup_percent = float(str(markup_percent).strip().replace(',', '.'))
        except (TypeError, ValueError):
            raise ValueError('Введите корректный процент наценки')
        if markup_percent < 0:
            raise ValueError('Процент наценки не может быть отрицательным')

        recipe = self.recipes()[recipe_name]
        missing = [name for name in recipe if name not in self.products()]
        if missing:
            raise ValueError('Нет цены для продуктов: %s' % ', '.join(missing))

        total_weight = sum(float(weight) for weight in recipe.values())
        if total_weight <= 0:
            raise ValueError('Вес рецепта должен быть больше нуля')

        ingredient_costs = {}
        total_cost = 0.0
        for name, grams in recipe.items():
            grams = float(grams)
            cost = float(self.products()[name]) * grams / 1000
            ingredient_costs[name] = {
                'grams': grams,
                'cost': cost,
            }
            total_cost += cost

        cost_per_kg = total_cost / (total_weight / 1000)
        markup_amount = cost_per_kg * markup_percent / 100
        sale_price = cost_per_kg + markup_amount
        return {
            'name': recipe_name,
            'total_weight': total_weight,
            'ingredient_costs': ingredient_costs,
            'total_cost': total_cost,
            'cost_per_kg': cost_per_kg,
            'markup_percent': markup_percent,
            'markup_amount': markup_amount,
            'sale_price': sale_price,
        }