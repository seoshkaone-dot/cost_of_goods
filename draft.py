from cost_manager import CostManager

manager = CostManager()

while True:
    print('1 - Вывод цен на продукты', '2 - Расчет по рецепту', sep='\n')
    c = int(input(': '))
    if c == 1:
        for i in manager.products():
            print(i, ':', manager.products()[i])
        if input('Желаете поменять цену у продукта? y/n - ') == 'y':
            l = list(manager.products())
            for i in range(len(l)):
                print(i + 1, '-', l[i])
            c0 = l[int(input(': ')) - 1]
            print(c0, manager.products()[c0])
            new_price = int(input('Новая цена: '))
            manager.products_and_recipes["products"][c0] = new_price
            manager.save_products_and_recipes(manager.products_and_recipes)
        else:
            continue
    elif c == 2:
        l = list(manager.recipes())
        for i in range(len(l)):
            print(i + 1, '-', l[i])
        c0 = l[int(input(': ')) - 1]
        p = int(input('Процент наценки: '))
        recipe = manager.recipes()[c0]
        products = manager.products()
        s0 = sum(recipe.values())
        s1 = sum(products[name] * grams / 1000 for name, grams in recipe.items())

        print(c0, '100% -', int(s1 / (s0 / 1000)), str(p) + '%', int((s1 / (s0 / 1000)) * (p / 100)))