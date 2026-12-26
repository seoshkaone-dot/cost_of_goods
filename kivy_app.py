import os

from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

from cost_manager import CostManager


COLORS = {
    'paper': (0.94, 0.89, 0.78, 0.96),
    'ink': (0.16, 0.12, 0.08, 1),
    'brown': (0.43, 0.27, 0.16, 1),
    'gold': (0.70, 0.52, 0.25, 1),
    'light': (0.98, 0.95, 0.86, 1),
}


class BackgroundLayout(FloatLayout):
    def __init__(self, background_path='', **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(0.88, 0.82, 0.68, 1)
            self.background_rect = Rectangle(source=background_path)
        self.bind(size=self._update_background, pos=self._update_background)

    def _update_background(self, *_args):
        self.background_rect.pos = self.pos
        self.background_rect.size = self.size


class CostPriceApp(App):
    title = 'Интерактивная книга рецептов'

    def build(self):
        Window.minimum_width = 320
        Window.minimum_height = 480
        self.manager = CostManager()

        app_dir = os.path.dirname(os.path.abspath(__file__))
        background_path = os.path.join(app_dir, 'Butcher\u2019s Ledger Kitchen Background.png')
        root = BackgroundLayout(background_path=background_path)

        main = BoxLayout(
            orientation='vertical',
            padding=dp(12),
            spacing=dp(8),
            size_hint=(1, 1),
        )
        main.pos_hint = {'x': 0, 'y': 0}

        title = Label(
            text='BUTCHER\u2019S LEDGER',
            font_size='21sp',
            bold=True,
            color=COLORS['ink'],
            size_hint_y=None,
            height=dp(42),
        )
        main.add_widget(title)

        navigation = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(48),
            spacing=dp(6),
        )
        self.products_button = Button(
            text='Цены продуктов',
            background_normal='',
            background_color=COLORS['brown'],
            color=COLORS['light'],
        )
        self.recipes_button = Button(
            text='Расчёт рецепта',
            background_normal='',
            background_color=COLORS['brown'],
            color=COLORS['light'],
        )
        navigation.add_widget(self.products_button)
        navigation.add_widget(self.recipes_button)
        main.add_widget(navigation)

        self.content = BoxLayout(orientation='vertical')
        main.add_widget(self.content)
        root.add_widget(main)

        self.products_button.bind(on_release=lambda *_args: self.show_products())
        self.recipes_button.bind(on_release=lambda *_args: self.show_recipes())
        self.show_products()
        return root

    def panel(self):
        panel = BoxLayout(
            orientation='vertical',
            padding=dp(10),
            spacing=dp(8),
        )
        panel.canvas.before.clear()
        with panel.canvas.before:
            Color(*COLORS['paper'])
            panel.background = Rectangle(pos=panel.pos, size=panel.size)
        panel.bind(pos=self._update_panel, size=self._update_panel)
        return panel

    def _update_panel(self, panel, *_args):
        panel.background.pos = panel.pos
        panel.background.size = panel.size

    def set_active_button(self, active):
        self.products_button.background_color = (
            COLORS['gold'] if active == 'products' else COLORS['brown']
        )
        self.recipes_button.background_color = (
            COLORS['gold'] if active == 'recipes' else COLORS['brown']
        )

    def show_products(self):
        self.set_active_button('products')
        self.content.clear_widgets()
        panel = self.panel()

        heading = Label(
            text='Цены продуктов',
            color=COLORS['ink'],
            bold=True,
            size_hint_y=None,
            height=dp(32),
        )
        panel.add_widget(heading)

        scroll = ScrollView(do_scroll_x=False)
        rows = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=dp(5),
            padding=[0, dp(4), 0, dp(8)],
        )
        rows.bind(minimum_height=rows.setter('height'))

        for name in self.manager.list_products():
            row = BoxLayout(
                size_hint_y=None,
                height=dp(48),
                spacing=dp(6),
            )
            name_label = Label(
                text=name,
                color=COLORS['ink'],
                halign='left',
                valign='middle',
                text_size=(dp(130), None),
            )
            price = TextInput(
                text=self.format_number(self.manager.products()[name]),
                input_filter='float',
                multiline=False,
                size_hint_x=0.55,
                halign='right',
            )
            unit = Label(
                text='руб/кг',
                color=COLORS['ink'],
                size_hint_x=0.42,
            )
            save = Button(
                text='OK',
                size_hint_x=0.24,
                background_normal='',
                background_color=COLORS['gold'],
                color=COLORS['ink'],
            )
            save.bind(on_release=lambda _button, n=name, field=price: self.save_product(n, field))
            row.add_widget(name_label)
            row.add_widget(price)
            row.add_widget(unit)
            row.add_widget(save)
            rows.add_widget(row)

        scroll.add_widget(rows)
        panel.add_widget(scroll)
        self.content.add_widget(panel)

    def save_product(self, name, field):
        try:
            price = self.manager.set_product_price(name, field.text)
            field.text = self.format_number(price)
            self.show_popup('Сохранено', '%s: %s руб/кг' % (name, field.text))
        except (KeyError, ValueError) as error:
            self.show_popup('Ошибка', str(error))

    def show_recipes(self):
        self.set_active_button('recipes')
        self.content.clear_widgets()
        panel = self.panel()

        panel.add_widget(Label(
            text='Расчёт себестоимости',
            color=COLORS['ink'],
            bold=True,
            size_hint_y=None,
            height=dp(32),
        ))

        controls = GridLayout(
            cols=2,
            size_hint_y=None,
            height=dp(100),
            spacing=dp(6),
            row_force_default=True,
            row_default_height=dp(42),
        )
        controls.add_widget(Label(
            text='Рецепт',
            color=COLORS['ink'],
            halign='left',
            valign='middle',
            text_size=(dp(100), None),
        ))
        self.recipe_spinner = Spinner(
            text=self.manager.list_recipes()[0] if self.manager.list_recipes() else '',
            values=self.manager.list_recipes(),
            background_normal='',
            background_color=(0.98, 0.95, 0.86, 1),
            color=COLORS['ink'],
        )
        controls.add_widget(self.recipe_spinner)
        controls.add_widget(Label(
            text='Наценка, %',
            color=COLORS['ink'],
            halign='left',
            valign='middle',
            text_size=(dp(100), None),
        ))
        self.markup_input = TextInput(
            text='100',
            input_filter='float',
            multiline=False,
            halign='right',
        )
        controls.add_widget(self.markup_input)
        panel.add_widget(controls)

        calculate = Button(
            text='Рассчитать',
            size_hint_y=None,
            height=dp(48),
            background_normal='',
            background_color=COLORS['brown'],
            color=COLORS['light'],
        )
        calculate.bind(on_release=lambda *_args: self.calculate_recipe())
        panel.add_widget(calculate)

        recipe_actions = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(48),
            spacing=dp(6),
        )
        add_recipe = Button(
            text='Добавить рецепт',
            background_normal='',
            background_color=COLORS['gold'],
            color=COLORS['ink'],
        )
        delete_recipe = Button(
            text='Удалить рецепт',
            background_normal='',
            background_color=COLORS['brown'],
            color=COLORS['light'],
        )
        add_recipe.bind(on_release=lambda *_args: self.show_add_recipe_popup())
        delete_recipe.bind(on_release=lambda *_args: self.confirm_delete_recipe())
        recipe_actions.add_widget(add_recipe)
        recipe_actions.add_widget(delete_recipe)
        panel.add_widget(recipe_actions)

        self.result_scroll = ScrollView(do_scroll_x=False)
        self.result_label = Label(
            text='Выберите рецепт и нажмите «Рассчитать»',
            color=COLORS['ink'],
            halign='left',
            valign='top',
            text_size=(Window.width - dp(56), None),
            size_hint_y=None,
        )
        self.result_label.bind(texture_size=self._resize_result)
        Window.bind(on_resize=self._resize_result_text)
        self.result_scroll.add_widget(self.result_label)
        panel.add_widget(self.result_scroll)
        self.content.add_widget(panel)

    def show_add_recipe_popup(self):
        layout = BoxLayout(
            orientation='vertical',
            padding=dp(8),
            spacing=dp(6),
        )
        name_input = TextInput(
            hint_text='Название рецепта',
            multiline=False,
            size_hint_y=None,
            height=dp(42),
        )
        products_hint = ', '.join(self.manager.list_products())
        ingredients_input = TextInput(
            hint_text='Ингредиенты: по одной строке «Продукт: граммы»\nДоступно: %s' % products_hint,
            multiline=True,
        )
        layout.add_widget(name_input)
        layout.add_widget(ingredients_input)

        actions = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(48),
            spacing=dp(6),
        )
        save_button = Button(
            text='Сохранить',
            background_normal='',
            background_color=COLORS['gold'],
            color=COLORS['ink'],
        )
        cancel_button = Button(
            text='Отмена',
            background_normal='',
            background_color=COLORS['brown'],
            color=COLORS['light'],
        )
        actions.add_widget(save_button)
        actions.add_widget(cancel_button)
        layout.add_widget(actions)

        popup = Popup(
            title='Новый рецепт',
            content=layout,
            size_hint=(0.92, 0.68),
            title_color=COLORS['ink'],
            separator_color=COLORS['gold'],
        )
        cancel_button.bind(on_release=lambda *_args: popup.dismiss())
        save_button.bind(on_release=lambda *_args: self.save_recipe_from_popup(
            popup,
            name_input.text,
            ingredients_input.text,
        ))
        popup.open()

    def save_recipe_from_popup(self, popup, name, ingredients_text):
        ingredients = {}
        try:
            for line in ingredients_text.splitlines():
                line = line.strip()
                if not line:
                    continue
                if ':' not in line:
                    raise ValueError('Формат строки: «Продукт: граммы»')
                ingredient_name, grams = line.split(':', 1)
                ingredient_name = ingredient_name.strip()
                grams = grams.strip()
                if ingredient_name in ingredients:
                    raise ValueError('Продукт указан дважды: %s' % ingredient_name)
                ingredients[ingredient_name] = grams

            self.manager.add_recipe(name, ingredients)
        except (KeyError, ValueError) as error:
            self.show_popup('Ошибка', str(error))
            return

        popup.dismiss()
        self.show_popup('Сохранено', 'Рецепт «%s» добавлен' % name.strip())
        self.show_recipes()

    def confirm_delete_recipe(self):
        recipe_names = self.manager.list_recipes()
        if not recipe_names:
            self.show_popup('Ошибка', 'Нет рецептов для удаления')
            return

        layout = BoxLayout(
            orientation='vertical',
            padding=dp(10),
            spacing=dp(8),
        )
        spinner = Spinner(
            text=recipe_names[0],
            values=recipe_names,
            background_normal='',
            background_color=COLORS['light'],
            color=COLORS['ink'],
            size_hint_y=None,
            height=dp(48),
        )
        layout.add_widget(spinner)
        actions = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(48),
            spacing=dp(6),
        )
        delete_button = Button(
            text='Удалить',
            background_normal='',
            background_color=COLORS['brown'],
            color=COLORS['light'],
        )
        cancel_button = Button(
            text='Отмена',
            background_normal='',
            background_color=COLORS['gold'],
            color=COLORS['ink'],
        )
        actions.add_widget(delete_button)
        actions.add_widget(cancel_button)
        layout.add_widget(actions)

        popup = Popup(
            title='Удаление рецепта',
            content=layout,
            size_hint=(0.82, 0.42),
            title_color=COLORS['ink'],
            separator_color=COLORS['gold'],
        )
        cancel_button.bind(on_release=lambda *_args: popup.dismiss())

        def delete_selected(*_args):
            try:
                self.manager.delete_recipe(spinner.text)
            except (KeyError, ValueError) as error:
                self.show_popup('Ошибка', str(error))
                return
            popup.dismiss()
            self.show_popup('Удалено', 'Рецепт «%s» удалён' % spinner.text)
            self.show_recipes()

        delete_button.bind(on_release=delete_selected)
        popup.open()

    def _resize_result(self, instance, size):
        instance.height = max(size[1], dp(120))

    def _resize_result_text(self, *_args):
        if hasattr(self, 'result_label'):
            self.result_label.text_size = (max(Window.width - dp(56), dp(220)), None)

    def calculate_recipe(self):
        if not self.recipe_spinner.text:
            self.show_popup('Ошибка', 'Нет доступных рецептов')
            return
        try:
            result = self.manager.calculate_recipe(
                self.recipe_spinner.text,
                self.markup_input.text,
            )
        except (KeyError, ValueError) as error:
            self.show_popup('Ошибка', str(error))
            return

        lines = [
            '[b]%s[/b]' % result['name'],
            'Вес рецепта: %s г' % self.format_number(result['total_weight']),
            '',
        ]
        for name, data in result['ingredient_costs'].items():
            lines.append('%s — %s г, %s руб' % (
                name,
                self.format_number(data['grams']),
                self.format_number(data['cost']),
            ))
        lines.extend([
            '',
            'Себестоимость партии: %s руб' % self.format_number(result['total_cost']),
            'Себестоимость за 1 кг: %s руб' % self.format_number(result['cost_per_kg']),
            'Наценка (%s%%): %s руб' % (
                self.format_number(result['markup_percent']),
                self.format_number(result['markup_amount']),
            ),
            '[b]Цена с наценкой: %s руб/кг[/b]' % self.format_number(result['sale_price']),
        ])
        self.result_label.text = '\n'.join(lines)
        self.result_label.markup = True

    @staticmethod
    def format_number(value):
        value = float(value)
        if abs(value - round(value)) < 0.005:
            return str(int(round(value)))
        return ('%.2f' % value).rstrip('0').rstrip('.')

    def show_popup(self, title, text):
        popup = Popup(
            title=title,
            content=Label(
                text=str(text),
                color=COLORS['ink'],
                halign='center',
                valign='middle',
            ),
            size_hint=(0.82, 0.38),
            title_color=COLORS['ink'],
            separator_color=COLORS['gold'],
        )
        popup.open()