import flet as ft
import pdfplumber
from docx import Document

def main(page: ft.Page):
    page.title = "LegIT"
    page.window_width = 800
    page.window_height = 600
    page.theme_mode = ft.ThemeMode.DARK

    # Текстовое поле для вывода результата
    result_text = ft.Text(value="Результаты анализа появятся здесь", size=16, weight=ft.FontWeight.BOLD)

    # Контейнер для сообщений о выбранном файле
    status_text = ft.Text(value="", size=14)

    # Словарь рисков
    risk_phrases = ["штраф", "неустойка", "ответственность за", "нарушение условий", "расторжение договора"]

    def extract_text(file_path):
        if file_path.lower().endswith(".pdf"):
            with pdfplumber.open(file_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() or ""
                return text
        elif file_path.lower().endswith((".docx", ".doc")):
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        elif file_path.lower().endswith(".txt"):
            with open(file_path, "r", encoding="utf-8") as file:
                return file.read()
        else:
            return None

    def on_file_picked(e: ft.FilePickerResultEvent):
        print("on_file_picked вызван")  # Отладочный вывод
        status_text.value = ""  # Очищаем предыдущее сообщение
        if e.files:
            file_path = e.files[0].path
            status_text.value = f"Выбран файл: {e.files[0].name}"
            status_text.color = ft.Colors.BLUE_700
            try:
                text = extract_text(file_path)
                if text is not None:
                    found_risks = [phrase for phrase in risk_phrases if phrase.lower() in text.lower()]
                    if found_risks:
                        result_text.value = f"⚠️ Обнаружены риски:\n{', '.join(found_risks)}"
                        result_text.color = ft.Colors.RED_700
                    else:
                        result_text.value = "✅ Риски не обнаружены"
                        result_text.color = ft.Colors.GREEN_700
                else:
                    result_text.value = f"Формат {e.files[0].name.split('.')[-1]} не поддерживается полностью. Анализ доступен только для .pdf, .docx, .txt."
                    result_text.color = ft.Colors.ORANGE_700
            except Exception as ex:
                result_text.value = f"Ошибка при обработке файла: {str(ex)}"
                result_text.color = ft.Colors.RED_700
        else:
            status_text.value = "Файл не выбран или диалог не работает корректно"
            status_text.color = ft.Colors.ORANGE_700
        page.update()

    file_picker = ft.FilePicker(on_result=on_file_picked)
    page.overlay.append(file_picker)

    def on_button_click(e):
        print("Кнопка нажата")  # Отладочный вывод
        file_picker.pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.ANY,
            dialog_title="Выберите файл"
        )

    # Интерфейс
    page.add(
        ft.Column([
            ft.ElevatedButton(
                "Загрузить документ",
                on_click=on_button_click,
                style=ft.ButtonStyle(
                    bgcolor=ft.Colors.BLUE_500,
                    color=ft.Colors.WHITE,
                    padding=15,
                    shape=ft.RoundedRectangleBorder(radius=8),
                ),
            ),
            status_text,
            ft.Tabs(
                selected_index=0,
                tabs=[
                    ft.Tab(
                        text="Анализ",
                        content=ft.Container(
                            ft.Column([result_text], scroll=ft.ScrollMode.AUTO, spacing=10),
                            padding=20,
                            bgcolor=ft.Colors.GREY_100,
                            border_radius=10,
                        ),
                    ),
                    ft.Tab(
                        text="Проверка",
                        content=ft.Container(
                            ft.Text("Проверка подлинности (в разработке)", size=16),
                            padding=20,
                        ),
                    ),
                    ft.Tab(
                        text="Поиск",
                        content=ft.Container(
                            ft.Text("Умный поиск (в разработке)", size=16),
                            padding=20,
                        ),
                    ),
                ],
            ),
        ], spacing=20, alignment=ft.MainAxisAlignment.START, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )

ft.app(target=main)