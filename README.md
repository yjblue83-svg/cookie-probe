# 로그인 유지 쿠키 시험 앱 (Streamlit Community Cloud)

쇼피 상품 발굴기의 로그인 유지 방식(`st.App` + 서버 경로 + HttpOnly 쿠키)이 **Streamlit Community Cloud에서도 동작하는지**만 확인하는 작은 앱입니다.

- 실제 회원·상품 데이터, DB 연결, 비밀값(Secrets)이 **전혀 없습니다**. 공개 저장소로 올려도 됩니다.
- 버튼을 누르면 무작위 시험용 토큰 쿠키(`probe_session`)만 만들고 지웁니다. 토큰은 앱 메모리에만 있고 앱이 다시 시작되면 사라집니다.
- 운영 앱과 운영 DB에는 영향이 없습니다.

## 파일
| 파일 | 내용 |
|---|---|
| `streamlit_app.py` | 실행 진입점. `st.App`에 시험용 경로를 붙임(본 프로그램의 `serve.py`와 같은 구조) |
| `probe_routes.py` | `POST _probe/start`(쿠키 만들기) · `POST _probe/end`(지우기) · `GET _probe/info`(진단). 본 프로그램 `finder/session_routes.py`와 같은 규칙 |
| `probe_page.py` | 시험 화면 |
| `requirements.txt` | `streamlit==1.67.0` (본 프로그램과 같은 버전) |

## 1. 공개 GitHub 저장소 만들기 (강사님 계정)
1. GitHub에서 **New repository** → 이름 예: `cookie-probe` → **Public** 선택 → 만들기.
2. 이 폴더의 파일 4개(`streamlit_app.py`, `probe_routes.py`, `probe_page.py`, `requirements.txt`)와 이 `README.md`를 올립니다.
   - **Add file → Upload files**로 끌어다 놓아도 됩니다.
   - ⚠️ 이 폴더 밖의 파일(특히 `shopee-finder` 폴더, `data` 폴더)은 올리지 마세요.

## 2. Community Cloud에 공개 앱으로 배포
1. https://share.streamlit.io → **Create app** → GitHub 저장소 `cookie-probe` 선택.
2. **Main file path**: `streamlit_app.py`
3. **App URL**: 원하는 이름(예: `cookie-probe-test`)
4. Advanced settings의 **Secrets는 비워 둡니다**.
5. Deploy. 공개 앱은 무료이고 개수 제한이 없어 운영 앱(비공개 1개)에 영향이 없습니다.

## 3. 확인 순서 (2분)
배포된 주소(예: `https://cookie-probe-test.streamlit.app`)를 크롬으로 엽니다.

1. 화면 ③ **진단 정보**를 봅니다.
   - `route_status`가 **200**인지
   - `page_path`가 `/~/+/`로 시작하는지 (Cloud 특성)
2. ② **쿠키 만들기**를 누릅니다. 아래 응답 줄을 확인합니다.
   - 기대값: `응답 200 · {"ok":true,"secure":true,"httponly":true,"samesite":"strict",...}`
   - `응답 403 · {"why":"origin",...}`이 나오면 그 줄 전체를 알려 주세요(같은 사이트 확인 방식을 조정해야 함).
3. **브라우저 새로고침(F5)**
   - ①이 **✅ 쿠키를 읽었고 … 로그인 유지 가능**인지
   - ③의 `cookie_received: true`, `cookie_valid: true`, `script_can_see_cookie: false`인지
4. 새 탭으로 같은 주소를 열어도 ①이 ✅인지
5. ② **쿠키 지우기** → 응답 200 → 새로고침 → ①이 '쿠키 없음'인지

## 4. 결과 알려 주기
아래를 알려 주시면 됩니다(쿠키 값은 화면에 나오지 않으니 그대로 복사해도 됩니다).
- 2번의 응답 줄
- 3번 뒤 ①의 문구와 ③ 진단 정보 전체

| 결과 | 의미 | 다음 |
|---|---|---|
| ①이 ✅ | Cloud에서 HttpOnly 로그인 유지 가능 | 최종 운영 반영 때 Main file을 `serve.py`로 |
| 2번이 403(origin) | Cloud 머리글이 예상과 다름 | 진단 정보로 확인 방식 조정 후 재시험 |
| 2번 200인데 새로고침 뒤 ①이 '쿠키 없음' | Cloud가 쿠키를 앱에 전달하지 않음 | 대안 ①(로그인 유지 끔) 또는 ②(화면 스크립트 쿠키) 결정 |
| `route_status`가 200이 아님 / 앱이 안 뜸 | Cloud가 st.App 경로를 지원하지 않음 | 위와 같음 |

## 5. 시험이 끝나면
- Community Cloud에서 앱을 **Delete**하고, GitHub 저장소도 지우거나 보관(Archive)하면 됩니다.
- 공개 앱은 12시간 동안 접속이 없으면 잠들 수 있습니다. 잠든 화면이 나오면 깨우기 버튼을 누르고 1번부터 다시 하세요(메모리 토큰이 사라지므로 쿠키를 다시 만들어야 함).
