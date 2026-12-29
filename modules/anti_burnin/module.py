# modules/anti_burnin/module.py

from module import BaseModule


class AntiBurnInModule(BaseModule):
    """OLED 화면의 번인(burn-in) 방지를 위한 모듈.

    주기적으로 화면 전체를 랜덤하게 이동시켜 같은 위치에
    픽셀이 고정되는 것을 방지합니다.
    """

    defaults = {
        'max_step': 30,  # 최대 이동 거리 (픽셀)
        'refresh_interval': 300000,  # 5분 (밀리초)
    }
