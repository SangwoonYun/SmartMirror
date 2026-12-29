# modules/hyu_shuttle/module.py

from datetime import datetime, timedelta

import requests
from pytz import timezone

from module import BaseModule


class HYUShuttleModule(BaseModule):
    """Module that displays the next shuttle buses of Hanyang University ERICA."""

    defaults = {'refresh_interval': 3600000, 'count': 3}

    # 휴아봇(https://github.com/hyuabot-developers) 공개 API
    API_URL = 'https://backend.hyuabot.app/graphql'
    QUERY = '''
        query ($date: Date!, $stops: [ShuttleStopInput!]!) {
            shuttle(input: {date: $date, stops: $stops}) {
                stops { name timetable { destination { destination entries { time } } } }
            }
        }
    '''
    # 운행일이 바뀌는 시각. 이보다 이른 00시대 버스는 전날 운행일의 막차임
    DAY_START_HOUR = 4

    def api(self):
        """Return the departures of the current operating day.

        Returns:
            dict[str, list[str]]: Sorted ISO 8601 departure times by '<stop>/<destination>'.
        """
        now = datetime.now(timezone('Asia/Seoul'))
        today = (now - timedelta(hours=self.DAY_START_HOUR)).date()
        tomorrow = today + timedelta(days=1)
        return {
            f'{stop["name"]}/{group["destination"]}': sorted(
                f'{tomorrow if int(entry["time"][:2]) < self.DAY_START_HOUR else today}'
                f'T{entry["time"]}+09:00'
                for entry in group['entries']
            )
            for stop in self.get_stops(today)
            for group in stop['timetable']['destination']
        }

    def get_stops(self, date):
        """지정한 날짜의 정류장별 시간표를 반환 (학기/방학, 주말, 휴일은 API가 반영)."""
        names = {route.split('/')[0] for route in self.config['routes'].values()}
        stops = [{'name': name, 'limit': {'order': 0, 'destination': None}} for name in names]
        response = requests.post(
            self.API_URL,
            json={'query': self.QUERY, 'variables': {'date': str(date), 'stops': stops}},
            timeout=10
        )
        response.raise_for_status()
        return response.json()['data']['shuttle']['stops']
