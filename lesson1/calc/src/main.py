from dataclasses import field
import math
import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK

@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors.WHITE_10
    color: ft.Colors.WHITE

@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)

        self.basic_panel = ft.Column(
            expand=4,
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

        self.is_scientific = False

        self.sci_panel = ft.Column(
            visible=False,
            expand=2,
            controls=[
                ft.Row(
                    controls=[
                        ScientificButton(content="sin", on_click=self.button_clicked),
                        ScientificButton(content="cos", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="tan", on_click=self.button_clicked),
                        ScientificButton(content="log", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="ln", on_click=self.button_clicked),
                        ScientificButton(content="√", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="x²", on_click=self.button_clicked),
                        ScientificButton(content="x^y", on_click=self.button_clicked),
                    ]
                ),
            ],
        )

        self.mode_button = ft.TextButton(
            content="科学計算: OFF",
            style=ft.ButtonStyle(color=ft.Colors.ORANGE),
            on_click=self.toggle_mode,
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.mode_button, self.result],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Row(
                    controls=[self.sci_panel, self.basic_panel],
                ),
            ]
        )

    def toggle_mode(self, e):
        self.is_scientific = not self.is_scientific
        self.sci_panel.visible = self.is_scientific
        self.width = 520 if self.is_scientific else 350
        self.mode_button.content = (
            "科学計算: ON" if self.is_scientific else "科学計算: OFF"
        )
        self.update() 

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")
        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data in ("+", "-", "*", "/","x^y"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = "0"
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data in ("="):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data in ("%"):
            self.result.value = float(self.result.value) / 100
            self.reset()

        elif data in ("+/-"):
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)

            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )

        elif data in ("sin", "cos", "tan"):
            self.result.value = self.calculate_trig(float(self.result.value), data)
            self.new_operand = True

        elif data in ("log", "ln", "√", "x²"):
            self.result.value = self.calculate_unary(float(self.result.value), data)
            self.new_operand = True
        
        self.update()

    def calculate_trig(self, val, func):
        if func == "sin":
            res = math.sin(math.radians(val))
        elif func == "cos":
            res = math.cos(math.radians(val))
        elif func == "tan":
            if val % 180 == 90:
                return "Error"
            res = math.tan(math.radians(val))
        return self.format_number(round(res, 10))

    def calculate_unary(self, val, func):
        if func == "log":
            if val <= 0:
                return "Error"
            res = math.log10(val)
        elif func == "ln":
            if val <= 0:
                return "Error"
            res = math.log(val)
        elif func == "√":
            if val < 0:
                return "Error"
            res = math.sqrt(val)
        elif func == "x²":
            res = val ** 2
        return self.format_number(round(res, 10))
    
    def format_number(self, num):
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)

        elif operator == "-":
            return self.format_number(operand1 - operand2)

        elif operator == "*":
            return self.format_number(operand1 * operand2)

        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

        elif operator == "x^y":
            try:
                return self.format_number(operand1 ** operand2)
            except Exception:
                return "Error"

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    # create application instance
    calc = CalculatorApp()

    # add application's root control to the page
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)