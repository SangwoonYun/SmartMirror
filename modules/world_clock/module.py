# modules/world_clock/module.py

from module import BaseModule


class WorldClockModule(BaseModule):
    """여러 도시의 현재 날짜와 시각을 한 줄로 표시하는 모듈.

    shape 설정:
        - digital: 숫자로 표시 (기본값)
        - analog: 원형 시계로 표시 (크기는 font-size에 비례)

    coordinates에 도시의 (위도, 경도)를 넣으면 원형 시계의 배경이 해가 떠 있는 동안 밝아집니다.
    """

    defaults = {
        'shape': 'digital',
        'cities': {},  # {표시 이름: 시간대}
        'coordinates': {},  # {표시 이름: (위도, 경도)}
        'refresh_interval': 1000,  # 1초 (밀리초)
    }
