import json


class CostManager:
    def __init__(
        self,
        recipes_path="recipes.json",
        cost_price_path="cost_price.json",
    ):
        self.recipes = self._load_json(recipes_path)
        self.cost_price = self._load_json(cost_price_path)

    def _load_json(self, path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
        
    def _save_cost(self, cost_price):
        with open(self.cost_price_path, "w", encoding="utf-8") as f:
            json.dump(cost_price, f, ensure_ascii=False, indent=2)
            f.write("\n")