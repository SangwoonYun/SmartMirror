# modules/today/module.py

from module import BaseModule


class TodayModule(BaseModule):
    """오늘 날짜를 표시하는 모듈. 포맷은 common/datetime_formatter.js를 따릅니다."""

    defaults = {
        'date_format': '%Y-%m-%d',
        'refresh_interval': 60000,  # 1분 (밀리초)
    }
