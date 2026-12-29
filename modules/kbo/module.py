# modules/today.py

from datetime import datetime, timedelta

import requests
from pytz import timezone

from module import BaseModule


class KBOModule(BaseModule):
    """Module that displays KBO with dynamic updates."""

    defaults = {'refresh_interval': 1500000}

    KBO_BASE_URL = 'https://sports.daum.net/api/hermes/game/schedule.json?leagueCode=kbo'
    KBO_RANK_URL = 'https://sports.daum.net/api/hermes/team/rank.json?leagueCode=kbo'
    # 2: 정규시즌, 3: 포스트시즌 (제외 - 1: 시범경기, 4: 올스타전)
    GAME_TYPE_IDS = (2, 3)
    # 최근 N일 내 경기가 없으면 비시즌으로 간주
    LOOKBACK_DAYS = 7

    def api(self):
        """Return API data for the module.

        Modules that expose backend API endpoints must implement this method
        to return a dictionary containing the API data.

        Returns:
            dict: API data for the module.
        """
        return {
            'score': self.get_kbo_info(),
            'rank': self.get_kbo_rank(),
        }

    def get_kbo_info(self):
        now = datetime.now(timezone('Asia/Seoul'))
        from_date = now - timedelta(days=self.LOOKBACK_DAYS)

        headers = {'User-Agent': 'Mozilla/5.0'}
        try:
            response = requests.get(
                f'{self.KBO_BASE_URL}&seasonKey={now.year}'
                f'&fromDate={from_date.strftime("%Y%m%d")}&toDate={now.strftime("%Y%m%d")}',
                headers=headers,
                timeout=10
            )
            data = response.json()['schedule']
            games = []
            for date in sorted(data, reverse=True):
                games = [
                    game for game in data[date]
                    if (game.get('gameType') or {}).get('gameTypeId') in self.GAME_TYPE_IDS
                ]
                if games:
                    break
            result = []
            for game in games:
                game_data = {
                    'game_status': game.get('gameStatus'),
                    'game_inning': game.get('periodType'),
                    'field_name': game.get('fieldName'),
                    'start_date': game.get('startDate'),
                    'start_time': game.get('startTime'),
                    'away_point': game.get('awayResult'),
                    'away_sp': game.get('awayStartPitcher', ''),
                    'away_team': game.get('awayTeamName'),
                    'away_team_img': game.get('awayTeamImageUrl'),
                    'away_wlt': game.get('awayWlt'),
                    'home_point': game.get('homeResult'),
                    'home_sp': game.get('homeStartPitcher', ''),
                    'home_team': game.get('homeTeamName'),
                    'home_team_img': game.get('homeTeamImageUrl'),
                    'home_wlt': game.get('homeWlt'),
                    'win_pitcher': game.get('winPitcher'),
                    'lose_pitcher': game.get('losePitcher'),
                }
                result.append(game_data)
            return result
        except Exception as e:
            print('KBO Info Error:', e)
            return None  # 조회 실패는 비시즌(빈 리스트)과 구분

    def get_kbo_rank(self):
        headers = {'User-Agent': 'Mozilla/5.0'}
        try:
            response = requests.get(self.KBO_RANK_URL, headers=headers, timeout=10)
            data = response.json()['list']
            result = []
            for game in data:
                rank = game.get('rank', {})
                rank_data = {
                    'rank': rank.get('rank'),
                    'team_img': game.get('imageUrl'),
                    'team_name': game.get('shortName'),
                    'game': rank.get('game'),
                    'win': rank.get('win'),
                    'draw': rank.get('draw'),
                    'loss': rank.get('loss'),
                    'wpct': rank.get('wpct'),
                    'gb': rank.get('gb'),
                    'streak': rank.get('streak'),
                }
                result.append(rank_data)
            return result
        except Exception as e:
            print('KBO Info Error:', e)
            return []
