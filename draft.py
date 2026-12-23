from cost_manager import CostManager

manager = CostManager()

while True:
    print('1 - Вывод цен на продукты', '2 - Расчет по рецепту', sep='\n')
    c = int(input(': '))
    if c == 1:
        for i in manager.products():
            print(i, ':', manager.products()[i])
    elif c == 2:
        l = list(manager.recipes())
        for i in range(len(l)):
            print(i + 1, '-', l[i])
        c0 = l[int(input(': ')) - 1]
        recipe = manager.recipes()[c0]
        products = manager.products()
        s0 = sum(recipe.values())
        s1 = sum(products[name] * grams / 1000 for name, grams in recipe.items())

        print(c0, int(s1 / (s0 / 1000)))