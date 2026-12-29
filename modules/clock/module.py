# modules/clock/module.py

from module import BaseModule


class ClockModule(BaseModule):
    """현재 시각을 표시하는 모듈. 포맷은 common/datetime_formatter.js를 따릅니다."""

    defaults = {
        'time_format': '%H:%M:%S',
        'refresh_interval': 1000,  # 1초 (밀리초)
        'timezone': None,  # None이면 브라우저 시간대
    }
