# modules/today.py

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
        meal_bi_info = self.get_meal_bi_info()
        meal_sc_info = self.get_meal_sc_info()
        
        return {
            'meal_bi_info': meal_bi_info,
            'meal_sc_info': meal_sc_info,
        }

    @staticmethod
    def get_meal_bi_info():
        headers = {'User-Agent': 'Mozilla/5.0'}
        try:
            response = requests.get('https://www.hanyang.ac.kr/web/www/re15', headers=headers)
            soup = BeautifulSoup(response.text, 'html.parser')
            meal_section = soup.select_one(
                '#_foodView_WAR_foodportlet_tab_2 > div.box.tables-board-wrap > '
                'table > tbody > tr:nth-child(1)'
            )
            
            if meal_section:
                meal_data = []
                cols = meal_section.find_all('td')
                for col_section in cols[1:-1]:
                    col_group = col_section.find_all('li')
                    meal_list = [
                        re.sub(r'^\[[^]]+\]\s*', '', col.get_text(strip=True))
                        for col in col_group
                    ]
                    meal_data.append(meal_list)
                return meal_data
            else:
                return []
        except Exception as e:
            print('Meal BI Info Error:', e)
            return []

    @staticmethod
    def get_meal_sc_info():
        headers = {'User-Agent': 'Mozilla/5.0'}
        try:
            response = requests.get('https://www.hanyang.ac.kr/web/www/re11', headers=headers)
            soup = BeautifulSoup(response.text, 'html.parser')
            meal_section = soup.select_one(
                '#_foodView_WAR_foodportlet_tab_2 > div.box.tables-board-wrap > '
                'table > tbody > tr:nth-child(3)'
            )
            
            if meal_section:
                meal_data = []
                cols = meal_section.find_all('td')
                for col_section in cols[1:-1]:
                    col_group = col_section.find_all('li')
                    meal_list = [
                        re.sub(r'^\[[^]]+\]\s*', '', col.get_text(strip=True))
                        for col in col_group
                    ]
                    meal_data.append(meal_list)
                return meal_data
            else:
                return []
        except Exception as e:
            print('Meal SC Info Error:', e)
            return []
