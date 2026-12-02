"""Community Cloud 쿠키 시험 화면. 실제 데이터 없음."""
import json

import streamlit as st

import probe_routes as R

st.set_page_config(page_title="쿠키 시험", page_icon="🍪")
st.title("🍪 로그인 유지 쿠키 시험 (Community Cloud)")
st.caption("실제 회원·상품 데이터가 없는 시험 앱입니다. 버튼을 누르면 무작위 시험용 토큰 쿠키만 만들고 지웁니다.")

# 같은 페이지 기준 주소: 로컬은 /_probe/..., Cloud는 /~/+/_probe/... (본 프로그램과 같은 방식)
BASE = "var b=location.pathname.replace(/[^/]*$/,'');"

# ---- ① 서버(Streamlit 화면 쪽)가 읽은 쿠키
try:
    raw = st.context.cookies.get(R.COOKIE)
except Exception:
    raw = None
tok = raw if isinstance(raw, str) and raw else None
st.subheader("① 새로고침 뒤 서버가 쿠키를 읽었는가")
if tok and R.token_known(tok):
    st.success("✅ 쿠키를 읽었고, 서버가 만든 토큰과 일치합니다 → 로그인 유지 가능")
elif tok:
    st.warning("쿠키는 있지만 이 서버가 모르는 토큰입니다(앱이 다시 시작됐을 수 있음). ②를 다시 누르세요.")
else:
    st.info("쿠키 없음. ②의 '쿠키 만들기'를 누른 뒤 **브라우저 새로고침(F5)** 하세요.")

# ---- ② 쿠키 만들기 / 지우기 (본 프로그램과 같은 흐름: 일회용 교환권 → 서버 경로가 HttpOnly 쿠키 설정)
st.subheader("② 쿠키 만들기·지우기")
c1, c2 = st.columns(2)
if c1.button("쿠키 만들기", type="primary"):
    t = R.new_ticket()
    st.html(f"<div id='pr-out'>요청 중…</div><script>{BASE}"
            f"fetch(b+'_probe/start',{{method:'POST',credentials:'same-origin',headers:{{'Content-Type':'text/plain'}},"
            f"body:{json.dumps(t)}}}).then(r=>r.json().then(j=>{{document.getElementById('pr-out').textContent="
            "'응답 '+r.status+' · '+JSON.stringify(j)+' · 주소 '+b+'_probe/start'}))"
            ".catch(e=>{document.getElementById('pr-out').textContent='요청 실패: '+e});</script>",
            unsafe_allow_javascript=True)
if c2.button("쿠키 지우기"):
    st.html(f"<div id='pr-del'>요청 중…</div><script>{BASE}"
            "fetch(b+'_probe/end',{method:'POST',credentials:'same-origin'}).then(r=>r.json().then(j=>{"
            "document.getElementById('pr-del').textContent='응답 '+r.status+' · '+JSON.stringify(j)}))"
            ".catch(e=>{document.getElementById('pr-del').textContent='요청 실패: '+e});</script>",
            unsafe_allow_javascript=True)

# ---- ③ 브라우저·서버 경로 진단
st.subheader("③ 진단 정보")
st.html(f"<pre id='pr-info' style='white-space:pre-wrap;font-size:12px'>확인 중…</pre><script>{BASE}"
        "var o={page_path:location.pathname, in_iframe:(window.top!==window.self),"
        "script_can_see_cookie:document.cookie.indexOf('probe_session=')>=0};"
        "fetch(b+'_probe/info',{credentials:'same-origin'}).then(r=>r.json().then(j=>{o.route_status=r.status;o.route=j;"
        "document.getElementById('pr-info').textContent=JSON.stringify(o,null,2)}))"
        ".catch(e=>{o.route_error=String(e);document.getElementById('pr-info').textContent=JSON.stringify(o,null,2)});</script>",
        unsafe_allow_javascript=True)
st.caption("기대값: route_status 200 · origin_ok는 쿠키 만들기 때 확인 · script_can_see_cookie false(HttpOnly) · "
           "쿠키를 만든 뒤 새로고침하면 cookie_received true, cookie_valid true, ①이 ✅.")
