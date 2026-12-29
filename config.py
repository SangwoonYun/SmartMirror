# config.py

"""
Configuration settings for the Smart Mirror project.

This file contains layout and positioning settings for modules.

Each key is an instance name and also the folder under modules/ to load.
Common settings (all optional):
    - module: Folder name, if different from the key (to show one module several times).
    - enabled: Set to False to turn the module off.
    - position: 'top-left', 'top', 'top-right', 'left', 'center', 'right',
      'bottom-left', 'bottom' or 'bottom-right'.
    - width, height: CSS size of the module.
    - display: CSS display of the module ('inline-block' to place modules side by side).
    - options: CSS properties applied to the module.
Everything else is specific to the module.
"""

MODULE_LAYOUT = {
    'today_kr': {
        'module': 'today',
        'position': 'top-left',
        'width': '1000px',
        'date_format': '%Y년 %m월 %d일 %K요일',
        'refresh_interval': 100,
        'options': {
            'font-size': '82px',
            'font-family': 'Arial, sans-serif',
            'font-weight': 'bold',
        },
    },
    'clock_kr': {
        'module': 'clock',
        'position': 'top-left',
        'width': '1000px',
        'time_format': '%P %I:%M:%S',
        'refresh_interval': 100,
        'timezone': 'Asia/Seoul',
        'options': {
            'font-size': '150px',
            'font-family': 'Arial, sans-serif',
            'font-weight': 'bold',
        },
    },
    'clock_kor': {
        'module': 'world_clock',
        'position': 'top-right',
        'width': '240px',
        'display': 'inline-block',  # 시계들을 나란히 배치
        'shape': 'analog',  # 'digital' (기본값) 또는 'analog'
        'refresh_interval': 1000,
        'cities': {'KOR': 'Asia/Seoul'},
        'coordinates': {'KOR': (37.57, 126.98)},  # (위도, 경도). 낮에 시계 배경을 밝게 표시
        'options': {
            'font-size': '40px',
            'font-family': 'Arial, sans-serif',
            'font-weight': 'bold',
        },
    },
    'clock_sav': {
        'module': 'world_clock',
        'position': 'top-right',
        'width': '240px',
        'display': 'inline-block',  # 시계들을 나란히 배치
        'shape': 'analog',  # 'digital' (기본값) 또는 'analog'
        'refresh_interval': 1000,
        'cities': {'SAV': 'America/New_York'},
        'coordinates': {'SAV': (32.08, -81.09)},
        'options': {
            'font-size': '40px',
            'font-family': 'Arial, sans-serif',
            'font-weight': 'bold',
        },
    },
    'clock_hou': {
        'module': 'world_clock',
        'position': 'top-right',
        'width': '240px',
        'display': 'inline-block',  # 시계들을 나란히 배치
        'shape': 'analog',  # 'digital' (기본값) 또는 'analog'
        'refresh_interval': 1000,
        'cities': {'HOU': 'America/Chicago'},
        'coordinates': {'HOU': (29.76, -95.37)},
        'options': {
            'font-size': '40px',
            'font-family': 'Arial, sans-serif',
            'font-weight': 'bold',
        },
    },
    'clock_phx': {
        'module': 'world_clock',
        'position': 'top-right',
        'width': '240px',
        'display': 'inline-block',  # 시계들을 나란히 배치
        'shape': 'analog',  # 'digital' (기본값) 또는 'analog'
        'refresh_interval': 1000,
        'cities': {'PHX': 'America/Phoenix'},
        'coordinates': {'PHX': (33.45, -112.07)},
        'options': {
            'font-size': '40px',
            'font-family': 'Arial, sans-serif',
            'font-weight': 'bold',
        },
    },
    'clock_la': {
        'module': 'world_clock',
        'position': 'top-right',
        'width': '240px',
        'display': 'inline-block',  # 시계들을 나란히 배치
        'shape': 'analog',  # 'digital' (기본값) 또는 'analog'
        'refresh_interval': 1000,
        'cities': {'LA': 'America/Los_Angeles'},
        'coordinates': {'LA': (34.05, -118.24)},
        'options': {
            'font-size': '40px',
            'font-family': 'Arial, sans-serif',
            'font-weight': 'bold',
        },
    },
    'weather': {
        'position': 'top-left',
        'width': '1000px',
        'refresh_interval': 3600000,
        'options': {
            'font-size': '20px',
            'font-family': 'Arial, sans-serif',
            'text-align': 'center',
        },
    },
    'hyu_meal': {
        'enabled': False,
        'position': 'top-right',
        'width': '1300px',
        'height': '400px',
        'refresh_interval': 3600000,
        'options': {
            'font-size': '18px',
            'font-family': 'Arial, sans-serif',
            'text-align': 'center',
            'min-width': '60px',
        },
    },
    'kbo': {
        'position': 'top-right',
        'width': '1300px',
        'height': '410px',
        'refresh_interval': 3600000,
        'options': {
            'font-size': '18px',
            'font-family': 'Arial, sans-serif',
            'text-align': 'center',
            'min-width': '60px',
        },
    },
    'hyu_shuttle': {
        'position': 'top-right',  # kbo 아래에 표시. 비시즌에는 kbo가 숨겨져 그 자리로 올라감
        'width': '1300px',
        'refresh_interval': 300000,
        'count': 3,  # 노선별로 표시할 다음 버스 수
        # 표시할 노선. {제목: '출발 정류장/목적지'}
        #   출발 정류장: dormitory_o(기숙사), shuttlecock_o(셔틀콕), station(한대앞역),
        #               terminal(예술인A), jungang_stn(중앙역), shuttlecock_i(셔틀콕 건너편)
        #   목적지: STATION(한대앞역), TERMINAL(예술인A), JUNGANG(중앙역), CAMPUS(캠퍼스)
        'routes': {
            '셔틀콕 → 한대앞역': 'shuttlecock_o/STATION',
            '셔틀콕 → 예술인A': 'shuttlecock_o/TERMINAL',
            '셔틀콕 → 중앙역': 'shuttlecock_o/JUNGANG',
        },
        'options': {
            'font-size': '24px',
            'font-family': 'Arial, sans-serif',
            'text-align': 'center',
            'margin-top': '20px',  # 위 모듈과의 간격
        },
    },
    'anti_burnin': {
        'max_step': 30,
        'refresh_interval': 300000,
    },
    'cloudwatch': {
        'enabled': False,
        'position': 'top-right',
        'width': '1300px',
        'height': '900px',
        'refresh_interval': 900000,
        'time_range_hours': 8,
        'period': 900,
        'title': 'AWS CloudWatch',
        'region': 'us-west-2',
        'dashboard_name': 'Production',

        # 병렬 처리 설정
        'parallel_mode': 'threading',  # 'threading' 또는 'async'
        'max_workers': 24,  # threading 모드에서 사용할 스레드 수 (기본값: 위젯 개수)

        # 옵션 1: AWS에서 대시보드 가져오기 (dashboard_name 사용)

        # 옵션 2: 대시보드 JSON을 직접 정의 (dashboard_body 사용)
        # 'dashboard_body': {
        #     'widgets': [
        #         {
        #             'type': 'metric',
        #             'x': 0,
        #             'y': 0,
        #             'width': 12,
        #             'height': 6,
        #             'properties': {
        #                 'metrics': [
        #                     # 예시: RDS CPU 사용률
        #                     # ['AWS/RDS', 'CPUUtilization', 'DBInstanceIdentifier', 'my-db', {'stat': 'Average'}],
        #                     # 예시: EC2 CPU 사용률
        #                     # ['AWS/EC2', 'CPUUtilization', 'InstanceId', 'i-1234567890abcdef0', {'stat': 'Average'}],
        #                 ],
        #                 'period': 900,  # 15분 간격 (설정하지 않으면 default_period 값 사용)
        #                 'stat': 'Average',
        #                 'region': 'us-west-2',
        #                 'title': 'Sample Metrics'
        #             }
        #         }
        #     ]
        # },

        'options': {
            'font-family': 'Arial, sans-serif',
            'text-align': 'center',
        },
    },
    # Additional module configurations can be added here.
}
