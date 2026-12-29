# modules/world_clock/module.py

import os

from config import MODULE_LAYOUT
from module import BaseModule


class WorldClockModule(BaseModule):
    """여러 도시의 현재 날짜와 시각을 한 줄로 표시하는 모듈.

    shape 설정:
        - digital: 숫자로 표시 (기본값)
        - analog: 원형 시계로 표시 (크기는 font-size에 비례)

    coordinates에 도시의 (위도, 경도)를 넣으면 원형 시계의 배경이 해가 떠 있는 동안 밝아집니다.
    """

    def __init__(self, name='world_clock'):
        self._name = name

    @property
    def name(self):
        """Get the unique name of the module."""
        return self._name

    def render(self):
        """Render the clocks of the configured cities as an HTML string."""
        config = MODULE_LAYOUT.get(self.name, {})
        options = config.get('options', {})
        return self.render_template(
            f'{os.path.dirname(os.path.abspath(__file__))}/templates/base.html',
            name=self.name,
            style=' '.join(f'{key}: {value};' for key, value in options.items()),
            shape=config.get('shape', 'digital'),
            cities=config.get('cities', {}),
            coordinates=config.get('coordinates', {}),
            refresh_interval=config.get('refresh_interval', 1000),
        )


def get_module(name='world_clock'):
    """Factory function to create and return an instance of WorldClockModule."""
    return WorldClockModule(name)
