import os
import flet as ft
import requests

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"
ICON_URL = "https://www.jma.go.jp/bosai/forecast/img/{}.svg"

AREA_CODE_ALIAS = {
    "014030": "014100",
    "460040": "460100",
}

WEATHER_MAP = {
    "100": ("晴", "100"),
    "101": ("晴時々曇", "101"),
    "102": ("晴一時雨", "102"),
    "103": ("晴時々雨", "102"),
    "104": ("晴一時雪", "104"),
    "105": ("晴時々雪", "104"),
    "110": ("晴後時々曇", "110"),
    "111": ("晴後曇", "110"),
    "112": ("晴後一時雨", "112"),
    "114": ("晴後雨", "112"),
    "115": ("晴後一時雪", "115"),
    "200": ("曇", "200"),
    "201": ("曇時々晴", "201"),
    "202": ("曇一時雨", "202"),
    "203": ("曇時々雨", "202"),
    "204": ("曇一時雪", "204"),
    "205": ("曇時々雪", "204"),
    "210": ("曇後時々晴", "210"),
    "211": ("曇後晴", "210"),
    "212": ("曇後一時雨", "212"),
    "214": ("曇後雨", "212"),
    "215": ("曇後一時雪", "215"),
    "300": ("雨", "300"),
    "301": ("雨時々晴", "301"),
    "302": ("雨時々止む", "302"),
    "303": ("雨時々雪", "303"),
    "308": ("大雨", "308"),
    "311": ("雨後晴", "311"),
    "313": ("雨後曇", "313"),
    "314": ("雨後時々雪", "314"),
    "400": ("雪", "400"),
    "401": ("雪時々晴", "401"),
    "402": ("雪時々止む", "402"),
    "403": ("雪時々雨", "403"),
    "406": ("大雪", "406"),
    "411": ("雪後晴", "411"),
    "413": ("雪後曇", "413"),
    "414": ("雪後雨", "414"),
}


def get_weather_info(code: str):
    if code in WEATHER_MAP:
        text, fallback_code = WEATHER_MAP[code]
    elif code.startswith("1"):
        text, fallback_code = "晴", "100"
    elif code.startswith("2"):
        text, fallback_code = "曇", "200"
    elif code.startswith("3"):
        text, fallback_code = "雨", "300"
    elif code.startswith("4"):
        text, fallback_code = "雪", "400"
    else:
        text, fallback_code = f"天気({code})", "100"

    if os.path.exists(f"src/assets/weather/{code}.svg"):
        icon_src = f"weather/{code}.svg"
    elif os.path.exists(f"src/assets/weather/{fallback_code}.svg"):
        icon_src = f"weather/{fallback_code}.svg"
    else:
        icon_src = ICON_URL.format(fallback_code)

    return text, icon_src


@ft.control
class WeatherCard(ft.Container):
    date_str: str = ""
    weather_text: str = ""
    min_temp: str = ""
    max_temp: str = ""
    icon_src: str = ""

    def init(self):
        self.col = {"xs": 6, "sm": 4, "md": 3}
        self.bgcolor = ft.Colors.WHITE
        self.border_radius = 12
        self.padding = 20
        self.content = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Text(self.date_str, weight=ft.FontWeight.BOLD, size=14, color=ft.Colors.BLACK),
                ft.Image(
                    src=self.icon_src,
                    width=70,
                    height=55,
                    fit=ft.BoxFit.CONTAIN,
                ),
                ft.Text(self.weather_text, size=14, color=ft.Colors.BLACK),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Text(f"{self.min_temp}°C", color=ft.Colors.BLUE, size=13),
                        ft.Text("/", color=ft.Colors.GREY, size=13),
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

        self.header_title = ft.Text("天気予報", color=ft.Colors.WHITE, size=22, weight=ft.FontWeight.BOLD)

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
                            self.header_title,
                        ],
                    ),
                    ft.Icon(ft.Icons.MORE_VERT, color=ft.Colors.WHITE),
                ],
            ),
        )

        self.weather_grid = ft.ResponsiveRow(
            spacing=15,
            run_spacing=15,
            controls=[],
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

    def fetch_weather_cards(self, area_code: str):
        cards = []
        target_code = AREA_CODE_ALIAS.get(area_code, area_code)

        try:
            url = FORECAST_URL.format(target_code)
            response = requests.get(url)
            if response.status_code != 200:
                cards.append(
                    ft.Text("この地域の週間予報データは提供されていません。", color=ft.Colors.WHITE, size=16)
                )
                return cards

            res = response.json()
            weekly_weather = res[1]["timeSeries"][0]
            weekly_temps = res[1]["timeSeries"][1]

            dates = weekly_weather["timeDefines"]
            weather_codes = weekly_weather["areas"][0]["weatherCodes"]
            temps_min = weekly_temps["areas"][0]["tempsMin"]
            temps_max = weekly_temps["areas"][0]["tempsMax"]

            for i in range(len(dates)):
                date_str = dates[i][:10]
                code = weather_codes[i]
                w_text, icon_src = get_weather_info(code)

                t_min = temps_min[i] if i < len(temps_min) and temps_min[i] != "" else ""
                t_max = temps_max[i] if i < len(temps_max) and temps_max[i] != "" else ""

                cards.append(
                    WeatherCard(
                        date_str=date_str,
                        weather_text=w_text,
                        min_temp=t_min,
                        max_temp=t_max,
                        icon_src=icon_src,
                    )
                )
        except Exception as e:
            print(f"データ取得エラー ({area_code}): {e}")
            cards.append(
                ft.Text("この地域の週間予報データは取得できませんでした。", color=ft.Colors.WHITE, size=16)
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
        self.header_title.value = f"天気予報（{area_name}）"
        self.weather_grid.controls = self.fetch_weather_cards(area_code)
        self.update()


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.padding = 0
    page.bgcolor = "#9eb0b8"

    app = WeatherApp()
    page.add(app)


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")