"""Community Cloud 로그인 유지 쿠키 시험 앱 — 실행 진입점.

쇼피 상품 발굴기의 serve.py와 같은 구조(st.App + 사용자 경로 + HttpOnly 쿠키)만 시험한다.
실제 데이터·DB·비밀값 없음. 토큰은 서버 메모리에만 두고 재시작하면 사라진다.
"""
from pathlib import Path

import streamlit as st

from probe_routes import routes

app = st.App(str(Path(__file__).with_name("probe_page.py")), routes=routes())
