from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.graphics import Color, InstructionGroup, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


BACKGROUND = (0.94, 0.96, 0.98, 1)
SURFACE = (1, 1, 1, 1)
INPUT = (0.92, 0.95, 0.98, 1)
INK = (0.09, 0.15, 0.24, 1)
MUTED = (0.29, 0.36, 0.46, 1)
ACCENT = (0.11, 0.32, 0.76, 1)
PRESSED = (0.07, 0.23, 0.58, 1)
ERROR = (0.68, 0.13, 0.13, 1)
TRANSPARENT = (0, 0, 0, 0)


def rounded_background(widget, color, radius):
    background = InstructionGroup()
    fill = Color(*color)
    shape = RoundedRectangle(pos=widget.pos, size=widget.size, radius=[dp(radius)])
    background.add(fill)
    background.add(shape)
    # Draw before Kivy paints the TextInput cursor and sets the text color.
    widget.canvas.before.insert(0, background)

    def update_shape(*_):
        shape.pos = widget.pos
        shape.size = widget.size

    widget.bind(pos=update_shape, size=update_shape)
    return fill


def caption(text, font_size, height, color=INK, bold=False):
    label = Label(
        text=text, color=color, font_size=font_size, bold=bold, halign="left",
        valign="middle", size_hint_y=None, height=dp(height),
    )
    label.bind(size=lambda widget, size: setattr(widget, "text_size", size))
    return label


def card():
    panel = BoxLayout(
        orientation="vertical", size_hint_y=None, padding=dp(18), spacing=dp(12),
    )
    panel.bind(minimum_height=panel.setter("height"))
    rounded_background(panel, SURFACE, 20)
    return panel


def action(text, callback, primary=False):
    normal, active = (ACCENT, PRESSED) if primary else (INPUT, BACKGROUND)
    button = Button(
        text=text, bold=True, font_size="16sp", size_hint_y=None, height=dp(52),
        color=SURFACE if primary else ACCENT, background_normal="", background_down="",
        background_color=TRANSPARENT,
    )
    fill = rounded_background(button, normal, 12)
    button.bind(state=lambda _, state: setattr(fill, "rgba", active if state == "down" else normal))
    button.bind(on_release=callback)
    return button


def text_box(height, **options):
    field = TextInput(
        font_size="16sp", size_hint_y=None, height=dp(height), foreground_color=INK,
        hint_text_color=MUTED, cursor_color=ACCENT, background_normal="",
        background_active="", background_disabled_normal="", background_color=TRANSPARENT,
        padding=[dp(14), dp(12)],
        **options,
    )
    rounded_background(field, INPUT, 12)
    return field


class FormApp(App):
    def build(self):
        self.title = "Проверка ТЗ"
        self.fields = {}
        Window.clearcolor = BACKGROUND
        Window.softinput_mode = "resize"

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        rounded_background(scroll, BACKGROUND, 0)
        frame = AnchorLayout(
            anchor_x="center", anchor_y="top", size_hint_y=None, padding=dp(16),
        )
        content = BoxLayout(orientation="vertical", spacing=dp(16), size_hint=(None, None))
        content.bind(minimum_height=content.setter("height"))
        content.bind(height=lambda _, height: setattr(frame, "height", height + dp(32)))
        frame.bind(width=lambda _, width: setattr(content, "width", min(dp(1080), width - dp(32))))
        frame.add_widget(content)
        scroll.add_widget(frame)

        content.add_widget(caption("Данные товара", "26sp", 42, bold=True))
        sections = GridLayout(cols=1, spacing=dp(16), size_hint_y=None)
        sections.bind(minimum_height=sections.setter("height"))
        content.bind(width=lambda _, width: setattr(sections, "cols", 2 if width >= dp(760) else 1))
        content.add_widget(sections)

        form = card()
        fields = GridLayout(cols=1, spacing=dp(12), size_hint_y=None)
        fields.bind(minimum_height=fields.setter("height"))
        fields.bind(width=lambda _, width: setattr(fields, "cols", 2 if width >= dp(330) else 1))
        entries = (
            ("ID", "ID", False),
            ("Ссылка", "link", False),
            ("ЦЕОЗ", "COZ", False),
            ("КОЗ (целое число)", "KOZ", True),
            ("Производитель", "PR", False),
            ("Доставка", "Dostavka", False),
        )
        for title, key, numeric in entries:
            group = BoxLayout(orientation="vertical", spacing=dp(4), size_hint_y=None, height=dp(78))
            group.add_widget(caption(title, "14sp", 22, bold=True))
            field = text_box(
                52, multiline=False, input_filter="int" if numeric else None,
                input_type="number" if numeric else "text",
            )
            group.add_widget(field)
            fields.add_widget(group)
            self.fields[key] = field
        form.add_widget(fields)
        form.add_widget(action("Сформировать результат", self.show_result, primary=True))
        sections.add_widget(form)

        output = card()
        output.add_widget(caption("Результат", "20sp", 30, bold=True))
        self.result = text_box(172, readonly=True, hint_text="Здесь появится результат")
        output.add_widget(self.result)
        output.add_widget(action("Скопировать результат", self.copy_result))
        self.notice = caption("", "14sp", 32, color=MUTED)
        self.notice.bind(text=self.update_notice)
        output.add_widget(self.notice)
        sections.add_widget(output)
        return scroll

    def update_notice(self, widget, text):
        widget.color = (
            ERROR if text in ("КОЗ должен быть целым числом", "Сначала сформируйте результат")
            else MUTED
        )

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
