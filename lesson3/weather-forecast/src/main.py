import flet as ft
import requests

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"


@ft.control
class WeatherCard(ft.Container):
    date_str: str = ""
    weather_text: str = ""
    min_temp: str = "-"
    max_temp: str = "-"
    icon_name: str = ft.Icons.WB_SUNNY
    icon_color: str = ft.Colors.ORANGE

    def init(self):
        self.col = {"xs": 6, "sm": 4, "md": 3}
        self.bgcolor = ft.Colors.WHITE
        self.border_radius = 12
        self.padding = 20
        self.content = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Text(self.date_str, weight=ft.FontWeight.BOLD, size=14, color=ft.Colors.BLACK_87),
                ft.Icon(self.icon_name, color=self.icon_color, size=48),
                ft.Text(self.weather_text, size=14, color=ft.Colors.BLACK_87),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Text(f"{self.min_temp}°C", color=ft.Colors.BLUE, size=13),
                        ft.Text("/", color=ft.Colors.BLACK_54, size=13),
                        ft.Text(f"{self.max_temp}°C", color=ft.Colors.RED, size=13),
                    ],
                ),
            ],
        )


@ft.control
class AreaListTile(ft.ListTile):
    area_name: str = ""
    area_code: str = ""

    def init(self):
        self.title = ft.Text(self.area_name, color=ft.Colors.WHITE, size=14)
        self.subtitle = ft.Text(self.area_code, color=ft.Colors.WHITE_70, size=11)
        self.data = self.area_code


@ft.control
class RegionExpansionTile(ft.ExpansionTile):
    region_code: str = ""

    def init(self):
        self.subtitle = ft.Text(self.region_code, color=ft.Colors.WHITE_70, size=11)
        self.icon_color = ft.Colors.WHITE
        self.collapsed_icon_color = ft.Colors.WHITE_70


@ft.control
class WeatherApp(ft.Container):
    def init(self):
        self.expand = True

        self.header = ft.Container(
            bgcolor="#281e8c",
            padding=ft.Padding.symmetric(horizontal=20, vertical=15),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Row(
                        spacing=15,
                        controls=[
                            ft.Icon(ft.Icons.WB_SUNNY, color=ft.Colors.WHITE, size=26),
                            ft.Text("天気予報", color=ft.Colors.WHITE, size=22, weight=ft.FontWeight.BOLD),
                        ],
                    ),
                    ft.Icon(ft.Icons.MORE_VERT, color=ft.Colors.WHITE),
                ],
            ),
        )

        self.weather_grid = ft.ResponsiveRow(
            spacing=15,
            run_spacing=15,
            controls=self.create_dummy_cards(),
        )

        self.sidebar_list = ft.ListView(
            height=600,
            controls=self.create_sidebar_from_api(),
        )

        self.main_body = ft.Row(
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[

                ft.Container(
                    width=240,
                    bgcolor="#546e7a",
                    content=self.sidebar_list,
                ),
                # 右側：天気カード表示エリア
                ft.Container(
                    expand=True,
                    padding=30,
                    content=self.weather_grid,
                ),
            ],
        )

        self.content = ft.Column(
            spacing=0,
            controls=[
                self.header,
                self.main_body,
            ],
        )

    def create_dummy_cards(self):
        cards = []
        for i in range(7):
            cards.append(
                WeatherCard(
                    date_str=f"2024-11-{27 + i}",
                    weather_text="晴時々曇",
                    min_temp="7",
                    max_temp="17",
                )
            )
        return cards

    def create_sidebar_from_api(self):
        items = [
            ft.ListTile(
                title=ft.Text("地域を選択", color=ft.Colors.WHITE_70, size=14),
                trailing=ft.Icon(ft.Icons.ARROW_DROP_DOWN, color=ft.Colors.WHITE_70),
            ),
            ft.Divider(height=1, color=ft.Colors.WHITE_24),
        ]

        res = requests.get(AREA_URL).json()
        centers = res["centers"]
        offices = res["offices"]

        for center_code, center_info in centers.items():
            child_tiles = []
            for office_code in center_info["children"]:
                if office_code in offices:
                    child_tiles.append(
                        AreaListTile(
                            area_name=offices[office_code]["name"],
                            area_code=office_code,
                            on_click=self.area_clicked,
                        )
                    )

            items.append(
                RegionExpansionTile(
                    title=ft.Text(center_info["name"], color=ft.Colors.WHITE, size=15),
                    region_code=center_code,
                    controls=child_tiles,
                )
            )

        return items

    def area_clicked(self, e):
        area_code = e.control.data
        area_name = e.control.area_name
        print(f"選択された地域: {area_name} ({area_code})")
        self.update()


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.padding = 0
    page.bgcolor = "#9eb0b8"

    app = WeatherApp()
    page.add(app)


if __name__ == "__main__":
    ft.run(main)