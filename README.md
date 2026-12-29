# SmartMirror
The Smart Mirror Project is a customizable display system built as a Flask-based web application that dynamically loads and arranges modular components on a sleek, mirror-like interface. The application is designed to show a variety of information—such as the current time, date— creating a modern, minimalist aesthetic.


## 모듈 추가하기

### 1. 폴더와 템플릿 만들기

`modules/hello/templates/base.html`

```html
<div style='{{ style }}'>{{ message }}</div>
```

`config.py`에 적은 설정은 모두 같은 이름으로 템플릿에서 쓸 수 있고, 다음 변수가 추가로 제공됩니다.

| 변수 | 설명 |
| --- | --- |
| `style` | `options`를 인라인 CSS로 변환한 값 |
| `instance_name` | `config.py`의 키. 같은 모듈을 여러 개 띄울 때 HTML id가 겹치지 않게 사용 |
| `api_url` | `api()` 결과를 받아올 주소 |

### 2. `config.py`의 `MODULE_LAYOUT`에 등록

```python
'hello': {
    'position': 'center',
    'message': '안녕하세요',
    'options': {'font-size': '50px'},
},
```

끄려면 `'enabled': False`를 추가합니다. 같은 모듈을 여러 개 띄우려면 키를 다르게 하고 `'module': 'hello'`로 폴더를 지정합니다.

### 3. (선택) 기본 설정이나 서버 데이터가 필요하면 `modules/hello/module.py` 작성

```python
from module import BaseModule


class HelloModule(BaseModule):
    defaults = {'refresh_interval': 60000}

    def api(self):
        return {'message': self.config['message']}
```

`api()`를 정의하면 `/api/<키>` 주소가 자동으로 생깁니다. 템플릿에서는 `fetch('{{ api_url }}')`로 호출합니다.
