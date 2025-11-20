# 컴포넌트화 아키텍처

## 현재 구조

```
acronym_dict/
├── app.py                 # Flask 서버
├── database.py            # 데이터베이스 로직
├── parser.py              # 파싱 로직
├── templates/
│   └── index.html         # 메인 페이지 (HTML만)
├── static/
│   └── js/
│       └── app.js         # 모든 JavaScript 로직 (모듈화됨)
└── acronym.db             # SQLite 데이터베이스
```

## 현재 컴포넌트 구조

`static/js/app.js`는 다음과 같이 모듈화되어 있습니다:

### 1. SearchModule

- 검색 UI 초기화 및 이벤트 핸들링
- 검색 결과 표시
- 필드별 검색 옵션 관리

### 2. RegisterModule

- 토큰 등록 폼 처리
- 등록 성공/실패 메시지 표시

### 3. ParseModule

- 단어 파싱 요청
- 파싱 결과 표시 (조합, 토큰 목록)
- 원문/해석 표시 옵션 관리

### 4. TokenModule

- 토큰 수정 (update)
- 토큰 삭제 (delete)
- 검색 결과 및 파싱 결과에서 공통 사용

## 추가 컴포넌트화 방안

### 방안 1: 기능별 파일 분리 (권장)

```
static/js/
├── app.js              # 메인 진입점, 모듈 초기화
├── modules/
│   ├── search.js       # SearchModule
│   ├── register.js     # RegisterModule
│   ├── parse.js        # ParseModule
│   └── token.js        # TokenModule
└── utils/
    └── api.js          # API 호출 유틸리티 (선택사항)
```

**장점:**

- 파일이 작아져 유지보수 용이
- 각 기능별로 독립적 수정 가능
- 코드 탐색이 쉬움

**단점:**

- 파일 수가 증가
- 모듈 간 의존성 관리 필요

**구현 방법:**

```javascript
// static/js/modules/search.js
const SearchModule = {
  init() {
    /* ... */
  },
  displayResults(results) {
    /* ... */
  },
};

// static/js/app.js
import { SearchModule } from "./modules/search.js";
// 또는
// <script src="{{ url_for('static', filename='js/modules/search.js') }}"></script>
```

### 방안 2: 클래스 기반 컴포넌트

```javascript
// static/js/components/SearchComponent.js
class SearchComponent {
  constructor($container) {
    this.$container = $container;
    this.init();
  }

  init() {
    /* ... */
  }
  displayResults(results) {
    /* ... */
  }
}

// static/js/app.js
const searchComponent = new SearchComponent($("#search-section"));
```

**장점:**

- 객체 지향적 구조
- 인스턴스별 상태 관리 가능
- 재사용성 향상

**단점:**

- 현재 프로젝트 규모에서는 과도할 수 있음
- 복잡도 증가

### 방안 3: 템플릿 분리 (HTML 컴포넌트)

```
templates/
├── index.html          # 메인 레이아웃
├── components/
│   ├── search.html     # 검색 UI
│   ├── register.html   # 등록 UI
│   └── parse.html      # 파싱 UI
```

**Flask에서 include 사용:**

```html
<!-- templates/index.html -->
{% include 'components/search.html' %} {% include 'components/register.html' %}
{% include 'components/parse.html' %}
```

**장점:**

- HTML 구조가 명확해짐
- 재사용 가능한 UI 컴포넌트
- 유지보수 용이

**단점:**

- Flask 템플릿 엔진 의존성
- JavaScript와의 연동 고려 필요

### 방안 4: 현재 구조 유지 + 네임스페이스 강화

현재 구조를 유지하되, 각 모듈을 더 명확하게 분리:

```javascript
// static/js/app.js
const AcronymDict = {
  Search: {
    /* ... */
  },
  Register: {
    /* ... */
  },
  Parse: {
    /* ... */
  },
  Token: {
    /* ... */
  },
};
```

**장점:**

- 파일 수 증가 없음
- 네임스페이스로 충돌 방지
- 간단한 구조 유지

**단점:**

- 파일이 길어질 수 있음
- 모듈 간 의존성 관리 필요

## 권장 사항

**현재 프로젝트 규모에서는 방안 1 (기능별 파일 분리)을 권장합니다.**

### 구현 예시

1. **파일 구조:**

```
static/js/
├── app.js
├── modules/
│   ├── search.js
│   ├── register.js
│   ├── parse.js
│   └── token.js
```

2. **app.js (메인 진입점):**

```javascript
// 모듈 로드 (HTML에서 script 태그로 순서대로 로드)
$(document).ready(() => {
  AcronymDict.Search.init();
  AcronymDict.Register.init();
  AcronymDict.Parse.init();
});
```

3. **각 모듈 파일:**

```javascript
// static/js/modules/search.js
const AcronymDict = AcronymDict || {};
AcronymDict.Search = {
  init() {
    /* ... */
  },
  displayResults(results) {
    /* ... */
  },
};
```

4. **HTML에서 로드:**

```html
<script src="{{ url_for('static', filename='js/modules/search.js') }}"></script>
<script src="{{ url_for('static', filename='js/modules/register.js') }}"></script>
<script src="{{ url_for('static', filename='js/modules/parse.js') }}"></script>
<script src="{{ url_for('static', filename='js/modules/token.js') }}"></script>
<script src="{{ url_for('static', filename='js/app.js') }}"></script>
```

## 추가 개선 사항

1. **API 유틸리티 모듈 추가:**

```javascript
// static/js/utils/api.js
const Api = {
  async request(url, method, data) {
    return await $.ajax({
      url,
      method,
      contentType: "application/json",
      data: JSON.stringify(data),
    });
  },
};
```

2. **에러 핸들링 통합:**

```javascript
// static/js/utils/error.js
const ErrorHandler = {
  handle(error, defaultMessage) {
    const message = error.responseJSON?.error || defaultMessage;
    alert(message);
    console.error(error);
  },
};
```

3. **상태 관리 (필요시):**

```javascript
// static/js/store.js
const Store = {
  currentParseWord: "",
  currentParseData: null,
  // ...
};
```
