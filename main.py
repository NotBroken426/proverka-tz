# -*- coding: utf-8 -*-
"""Android-версия формы ввода на Kivy."""

from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


class FormApp(App):
    def build(self):
        self.title = "Проверка ТЗ"
        self.fields = {}

        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(12), size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))

        header = Label(text="Данные товара", font_size="24sp", bold=True,
                       size_hint_y=None, height=dp(50))
        content.add_widget(header)

        entries = [
            ("ID", "ID", False),
            ("Ссылка", "link", False),
            ("ЦЕОЗ", "COZ", False),
            ("КОЗ (целое число)", "KOZ", True),
            ("Производитель", "PR", False),
            ("Доставка", "Dostavka", False),
        ]
        for caption, key, numeric in entries:
            label = Label(text=caption, font_size="17sp", halign="left",
                          valign="middle", size_hint_y=None, height=dp(30))
            label.bind(size=lambda obj, size: setattr(obj, "text_size", size))
            content.add_widget(label)
            field = TextInput(multiline=False, font_size="18sp", size_hint_y=None,
                              height=dp(48), input_filter="int" if numeric else None)
            content.add_widget(field)
            self.fields[key] = field

        submit = Button(text="Сформировать результат", font_size="18sp",
                        size_hint_y=None, height=dp(54))
        submit.bind(on_release=self.show_result)
        content.add_widget(submit)

        self.result = TextInput(text="", readonly=True, font_size="17sp",
                                size_hint_y=None, height=dp(200))
        content.add_widget(self.result)

        copy_button = Button(text="Скопировать результат", font_size="17sp",
                             size_hint_y=None, height=dp(50))
        copy_button.bind(on_release=self.copy_result)
        content.add_widget(copy_button)

        self.notice = Label(text="", font_size="15sp", size_hint_y=None, height=dp(32))
        content.add_widget(self.notice)

        scroll.add_widget(content)
        return scroll

    def show_result(self, *_):
        data = {key: field.text.strip() for key, field in self.fields.items()}
        if data["KOZ"]:
            try:
                koz = int(data["KOZ"])
            except ValueError:
                self.notice.text = "КОЗ должен быть целым числом"
                return
        else:
            koz = None

        lines = [
            data["ID"],
            data["link"],
            f'ЦЕОЗ: {data["COZ"]}',
            f'КОЗ: {koz if koz is not None else "None"}',
            f'Производитель: {data["PR"]}',
            f'Доставка: {data["Dostavka"]}',
            "Полностью удовлетворяет тз",
        ]
        self.result.text = "\n".join(lines)
        self.notice.text = "Результат сформирован"

    def copy_result(self, *_):
        if self.result.text:
            Clipboard.copy(self.result.text)
            self.notice.text = "Результат скопирован"
        else:
            self.notice.text = "Сначала сформируйте результат"


if __name__ == "__main__":
    FormApp().run()
