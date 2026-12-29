# modules/hyu_meal/module.py

import re

import requests
from bs4 import BeautifulSoup

from module import BaseModule


class HYUMealModule(BaseModule):
    """Module that displays Hanyang University's meal with dynamic updates."""

    defaults = {'refresh_interval': 3600000}

    def api(self):
        """Return API data for the module.

        Modules that expose backend API endpoints must implement this method
        to return a dictionary containing the API data.

        Returns:
            dict: API data for the module.
        """
        return {
            'meal_bi_info': self.get_meal_info('re15', 1),
            'meal_sc_info': self.get_meal_info('re11', 3),
        }

    @staticmethod
    def get_meal_info(page, row):
        """식당 페이지의 식단표에서 지정한 행의 요일별 메뉴 목록을 반환."""
        try:
            response = requests.get(
                f'https://www.hanyang.ac.kr/web/www/{page}',
                headers={'User-Agent': 'Mozilla/5.0'},
                timeout=10
            )
            soup = BeautifulSoup(response.text, 'html.parser')
            meal_section = soup.select_one(
                '#_foodView_WAR_foodportlet_tab_2 > div.box.tables-board-wrap > '
                f'table > tbody > tr:nth-child({row})'
            )
            if not meal_section:
                return []
            return [
                [
                    re.sub(r'^\[[^]]+\]\s*', '', item.get_text(strip=True))
                    for item in column.find_all('li')
                ]
                for column in meal_section.find_all('td')[1:-1]
            ]
        except Exception as e:
            print(f'Meal Info Error ({page}):', e)
            return []
