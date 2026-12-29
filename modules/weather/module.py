# modules/weather/module.py

import re
from contextlib import contextmanager
from functools import lru_cache
from threading import Lock

import requests
import toml
from bs4 import BeautifulSoup
from flask import request
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from module import BaseModule


class WeatherModule(BaseModule):
    """네이버 날씨 정보를 표시하는 모듈.

    Selenium을 사용하여 네이버 날씨 페이지를 크롤링하고,
    현재 날씨, 주간 예보, 미세먼지 정보를 수집합니다.

    성능 최적화:
        - 필요할 때만 WebDriver 생성
        - Chrome 하나의 탭 두 개로 날씨/미세먼지 동시 조회
        - Context Manager로 리소스 자동 정리
    """

    defaults = {'refresh_interval': 1500000}

    # 상수 정의
    # 지역 코드가 비어 있으면 네이버가 서버 IP 기준 위치를 사용
    WEATHER_URL = 'https://weather.naver.com/today/{region}?cpName=ACCUWEATHER'
    AIR_URL = 'https://weather.naver.com/air/{region}'
    REVERSE_GEOCODE_URL = 'https://nominatim.openstreetmap.org/reverse'
    REGION_SEARCH_URL = 'https://ac.weather.naver.com/ac'
    # 넓은 지역부터 좁은 지역 순서
    ADDRESS_KEYS = (
        'province', 'city', 'county', 'borough', 'city_district',
        'town', 'suburb', 'village', 'quarter',
    )
    WAIT_TIMEOUT = 5

    # 동시에 설치하면 같은 zip 파일을 덮어써 BadZipFile이 발생하므로 한 번에 하나만 실행
    _install_lock = Lock()

    # 정규 표현식
    IMG_PATTERN = re.compile(r'^ico(?:_animation)?_wt\d+$')
    TEMP_PATTERN = re.compile(r'-?(?:\d+\.\d+|\d+)')

    def __init__(self, instance_name, config):
        super().__init__(instance_name, config)
        self._selector = None
        self._chrome_options = None

    @property
    def chrome_options(self):
        """Chrome 옵션 lazy 생성."""
        if self._chrome_options is None:
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--disable-gpu')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-logging')
            options.add_argument('--log-level=3')
            self._chrome_options = options
        return self._chrome_options

    @property
    def selector(self):
        """Selector lazy 로딩."""
        if self._selector is None:
            tag_path = self.directory / 'tag.toml'
            with open(tag_path, 'r') as file:
                self._selector = toml.load(file)
        return self._selector

    def api(self):
        """날씨 API 데이터 반환.

        Chrome 하나에서 날씨와 미세먼지 페이지를 두 탭으로 동시에 로드합니다.
        요청 파라미터 lat, lng가 있으면 해당 위치, 없으면 서버 위치의 날씨를 조회합니다.

        Returns:
            dict: 날씨 데이터
                {
                    'location': str,
                    'alarm': list,
                    'weekly': list,
                    'weather': dict (미세먼지 정보 포함)
                }
        """
        region = self._get_region_code(
            request.args.get('lat', type=float),
            request.args.get('lng', type=float)
        )
        with self._create_driver_context() as driver:
            # 미세먼지 페이지를 새 탭에서 로드하는 동안 날씨 페이지도 함께 로드
            weather_tab = driver.current_window_handle
            driver.execute_script('window.open(arguments[0]);', self.AIR_URL.format(region=region))
            air_tab = next(tab for tab in driver.window_handles if tab != weather_tab)

            driver.get(self.WEATHER_URL.format(region=region))
            result = self._read_weather_data(driver)

            driver.switch_to.window(air_tab)
            result['weather'].update(self._read_air_data(driver))
        return result

    def _get_region_code(self, lat, lng):
        """좌표의 네이버 지역 코드 반환. 알 수 없으면 빈 문자열(서버 위치 사용)."""
        if lat is None or lng is None:
            return ''
        try:
            # 소수점 3자리(약 100m)로 반올림하여 같은 위치의 반복 조회 방지
            return self._find_region_code(round(lat, 3), round(lng, 3))
        except Exception as e:
            print(f'Weather region error: {e}')
            return ''

    @classmethod
    @lru_cache(maxsize=32)
    def _find_region_code(cls, lat, lng):
        """좌표를 주소로 변환한 뒤 네이버 날씨에서 지역 코드를 검색."""
        response = requests.get(
            cls.REVERSE_GEOCODE_URL,
            params={'lat': lat, 'lon': lng, 'format': 'jsonv2', 'accept-language': 'ko', 'zoom': 14},
            headers={'User-Agent': 'weather-widget/1.0'},
            timeout=10
        )
        response.raise_for_status()
        address = response.json().get('address', {})
        if address.get('country_code') != 'kr':
            return ''

        # 결과가 나올 때까지 좁은 지역부터 제외하며 검색
        names = [address[key] for key in cls.ADDRESS_KEYS if key in address]
        while len(names) >= 2:
            response = requests.get(
                cls.REGION_SEARCH_URL,
                params={
                    'q': ' '.join(names), 'q_enc': 'utf-8', 'r_enc': 'utf-8',
                    'r_format': 'json', 'r_lt': 1, 'st': 1,
                },
                timeout=10
            )
            response.raise_for_status()
            items = response.json()['items']
            if items and items[0]:
                return items[0][0][1][0]
            names.pop()
        return ''

    def _read_weather_data(self, driver):
        """현재 탭에서 날씨 데이터 추출 (위치, 알림, 주간예보, 현재날씨)."""
        soup = self._get_soup(self.selector['location']['location'], driver)

        # 하나의 soup으로 모든 데이터 추출
        return {
            'location': self._extract_location(soup),
            'alarm': self._extract_alarm(soup),
            'weekly': self._extract_weekly(soup),
            'weather': self._extract_weather(soup),
        }

    def _read_air_data(self, driver):
        """현재 탭에서 미세먼지 데이터 추출."""
        soup = self._get_soup(self.selector['weather']['quick_air_check'], driver)
        return self._extract_air(soup)

    @contextmanager
    def _create_driver_context(self):
        """WebDriver context manager (자동 정리)."""
        driver = None
        try:
            with self._install_lock:
                driver_path = ChromeDriverManager().install()
            driver = webdriver.Chrome(
                service=Service(driver_path),
                options=self.chrome_options
            )
            yield driver
        finally:
            if driver:
                try:
                    driver.quit()
                except Exception as e:
                    print(f"Error closing driver: {e}")

    def _get_soup(self, css_selector, driver, timeout=None):
        """페이지 로드 대기 후 BeautifulSoup 반환."""
        timeout = timeout or self.WAIT_TIMEOUT
        try:
            WebDriverWait(driver, timeout=timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, css_selector))
            )
        except WebDriverException:
            pass
        return BeautifulSoup(driver.page_source, 'html.parser')

    def _extract_location(self, soup):
        """위치 정보 추출."""
        selector = self.selector['location']['location']
        element = soup.select_one(selector)
        return element.get_text() if element else ''

    def _extract_alarm(self, soup):
        """알림 정보 추출."""
        selector = self.selector['alarm']['alarm']
        alarm_list = soup.select(selector)
        return [
            a.get_text(strip=True)
            for alarm in alarm_list
            for a in alarm.select('a.common_item_text')
            if a.get_text(strip=True)
        ]

    def _extract_weather(self, soup):
        """현재 날씨 정보 추출."""
        selector = self.selector['weather']

        # 날씨 아이콘
        now_img_tag = soup.select_one(selector['now_img'])
        now_img = self._get_img_url(now_img_tag.get('class', []))

        # 날씨 상태
        now_weather_tag = soup.select_one(selector['now_weather'])
        now_weather = now_weather_tag.get_text() if now_weather_tag else ''

        # 현재 온도
        now_temp_tag = soup.select_one(selector['now_temperature'])
        now_temperature = self._parse_decimal(
            now_temp_tag.get_text(strip=True, separator=' ')
        ) if now_temp_tag else ''

        # 강수량
        quick_rain_tag = soup.select_one(selector['quick_rain'])
        if quick_rain_tag:
            now_weather += f' {quick_rain_tag.get_text()}mm'

        # 습도
        quick_humidity_tag = soup.select_one(selector['quick_humidity'])
        quick_humidity = quick_humidity_tag.get_text() if quick_humidity_tag else ''

        # 체감온도
        quick_app_temp_tag = soup.select_one(selector['quick_apparent_temperature'])
        quick_apparent_temperature = self._parse_decimal(
            quick_app_temp_tag.get_text()
        ) if quick_app_temp_tag else ''

        # 풍향
        quick_wind_dir_tag = soup.select_one(selector['quick_wind_direction'])
        quick_wind_direction = quick_wind_dir_tag.get_text() if quick_wind_dir_tag else ''

        # 풍속
        quick_wind_speed_tag = soup.select_one(selector['quick_wind_speed'])
        quick_wind_speed = quick_wind_speed_tag.get_text() if quick_wind_speed_tag else ''

        # UV 지수
        quick_uv = self._extract_uv(soup, selector)

        return {
            'now_img': now_img,
            'now_weather': now_weather,
            'now_temperature': now_temperature,
            'quick_humidity': quick_humidity,
            'quick_apparent_temperature': quick_apparent_temperature,
            'quick_wind_direction': quick_wind_direction,
            'quick_wind_speed': quick_wind_speed,
            'quick_uv': quick_uv,
            'quick_uv_color': self._get_uv_state(quick_uv),
        }

    def _extract_uv(self, soup, selector):
        """UV 지수 추출."""
        quick_base_tag = soup.select_one(selector['quick_tags'])
        if not quick_base_tag:
            return ''

        for uv_child in quick_base_tag.find_all('div', recursive=False):
            span = uv_child.find('span')
            if span and span.get_text(strip=True) == 'UV':
                quick_uv_tag = uv_child.select_one(selector['quick_uv'])
                return quick_uv_tag.get_text() if quick_uv_tag else ''
        return ''

    def _extract_weekly(self, soup):
        """주간 예보 정보 추출."""
        selector = self.selector['weekly']
        weekly = []

        for week in soup.select(selector['weekly_list']):
            day_tag = week.find('strong', class_='day')
            date_tag = week.find('span', class_='date')

            data = {
                'weekly_day': day_tag.get_text() if day_tag else '',
                'weekly_date': date_tag.get_text() if date_tag else '',
            }

            # AM/PM 아이콘
            for idx, ico in enumerate(week.find_all('i', class_='ico')):
                key = f'weekly_{"ap" if idx else "am"}_img'
                data[key] = self._get_img_url(ico.get('class', []))

            # AM/PM 강수량
            for idx, span in enumerate(week.find_all('span', class_='rainfall')):
                key = f'weekly_{"ap" if idx else "am"}_rainfall'
                data[key] = self._parse_decimal(span.get_text())

            # 최저/최고 온도
            lowest_tag = week.find('span', class_='lowest')
            highest_tag = week.find('span', class_='highest')

            data['weekly_low_temperature'] = self._parse_decimal(
                lowest_tag.get_text()
            ) if lowest_tag else ''
            data['weekly_high_temperature'] = self._parse_decimal(
                highest_tag.get_text()
            ) if highest_tag else ''

            weekly.append(data)

        return weekly

    def _extract_air(self, soup):
        """미세먼지 정보 추출."""
        air_soup = soup.select_one(self.selector['weather']['quick_air'])
        if not air_soup:
            return {
                'quick_pm10': '',
                'quick_pm10_color': [],
                'quick_pm25': '',
                'quick_pm25_color': [],
            }

        tags = air_soup.find_all('div', class_='card_data_item')
        if len(tags) < 2:
            return {
                'quick_pm10': '',
                'quick_pm10_color': [],
                'quick_pm25': '',
                'quick_pm25_color': [],
            }

        # PM 10
        pm10_value = tags[0].find('span', class_='dount_value_text')
        pm10 = pm10_value.get_text() if pm10_value else ''
        pm10_color = tags[0].get('class', [])

        # PM 2.5
        pm25_value = tags[1].find('span', class_='dount_value_text')
        pm25 = pm25_value.get_text() if pm25_value else ''
        pm25_color = tags[1].get('class', [])

        return {
            'quick_pm10': pm10,
            'quick_pm10_color': pm10_color,
            'quick_pm25': pm25,
            'quick_pm25_color': pm25_color,
        }

    def _get_img_url(self, class_list):
        """클래스 리스트에서 날씨 이미지 URL 생성."""
        matches = [cls for cls in class_list if self.IMG_PATTERN.match(cls)]
        if not matches:
            return ''

        img_index = matches[0]
        return f'https://ssl.pstatic.net/static/weather/image/icon_weather/{img_index}.svg'

    def _parse_decimal(self, text):
        """텍스트에서 숫자 추출."""
        if not text:
            return ''
        match = re.search(self.TEMP_PATTERN, text)
        return match.group() if match else ''

    @staticmethod
    def _get_uv_state(quick_uv):
        """UV 지수에 따른 상태 반환."""
        if not quick_uv:
            return 'level4_1'

        try:
            uv = int(quick_uv)
        except (ValueError, TypeError):
            return 'level4_1'

        if uv >= 11:
            return 'level4_5'
        elif uv >= 8:
            return 'level4_4'
        elif uv >= 6:
            return 'level4_3'
        elif uv >= 3:
            return 'level4_2'
        else:
            return 'level4_1'
