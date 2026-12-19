import random
import time
import streamlit as st
from streamlit_autorefresh import st_autorefresh

# =========================================================
# PRO PLAYER LAB - Original esports training simulator
# =========================================================

st.set_page_config(
    page_title="PRO PLAYER LAB",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------- Session state ----------
DEFAULTS = {
    "nav": "BRIEFING",
    "aim_active": False, "aim_done": False, "aim_start": None,
    "aim_target": 0, "aim_shown": None, "aim_hits": 0,
    "aim_misses": 0, "aim_times": [],
    "multi_active": False, "multi_done": False, "multi_start": None,
    "multi_round": 0, "multi_correct": 0, "multi_wrong": 0,
    "multi_times": [], "multi_trial": None,
    "sj_active": False, "sj_done": False, "sj_start": None,
    "sj_index": 0, "sj_correct": 0, "sj_wrong": 0,
    "sj_question_start": None, "sj_times": [],
    "results": {},
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_all():
    # Keep the current navigation widget value; Streamlit does not allow
    # changing a widget key after that widget has been rendered in the same run.
    for key, value in DEFAULTS.items():
        if key != "nav":
            st.session_state[key] = value


def reset_test(prefix):
    mapping = {
        "aim": ["aim_active", "aim_done", "aim_start", "aim_target",
                "aim_shown", "aim_hits", "aim_misses", "aim_times"],
        "multi": ["multi_active", "multi_done", "multi_start", "multi_round",
                  "multi_correct", "multi_wrong", "multi_times", "multi_trial"],
        "sj": ["sj_active", "sj_done", "sj_start", "sj_index",
               "sj_correct", "sj_wrong", "sj_question_start", "sj_times"],
    }
    for key in mapping[prefix]:
        st.session_state[key] = DEFAULTS[key]
    st.session_state.results.pop(prefix, None)


def finish_aim():
    hits = st.session_state.aim_hits
    misses = st.session_state.aim_misses
    total = hits + misses
    accuracy = hits / total * 100 if total else 0
    avg = sum(st.session_state.aim_times) / len(st.session_state.aim_times) if st.session_state.aim_times else 0
    # Accuracy 60% + reaction speed 40%; speed component is capped.
    speed_score = max(0, min(100, 100 - avg * 100))
    score = round(accuracy * 0.6 + speed_score * 0.4)
    st.session_state.results["aim"] = {
        "score": score, "hits": hits, "misses": misses,
        "accuracy": round(accuracy), "avg_time": round(avg, 3),
    }
    st.session_state.aim_active = False
    st.session_state.aim_done = True


def finish_multi():
    score = round(st.session_state.multi_correct / 10 * 100)
    times = st.session_state.multi_times
    avg = sum(times) / len(times) if times else 0
    st.session_state.results["multi"] = {
        "score": score, "correct": st.session_state.multi_correct,
        "wrong": st.session_state.multi_wrong, "avg_time": round(avg, 2),
    }
    st.session_state.multi_active = False
    st.session_state.multi_done = True


def finish_sj():
    score = round(st.session_state.sj_correct / len(QUESTIONS) * 100)
    times = st.session_state.sj_times
    avg = sum(times) / len(times) if times else 0
    st.session_state.results["sj"] = {
        "score": score, "correct": st.session_state.sj_correct,
        "wrong": st.session_state.sj_wrong, "avg_time": round(avg, 2),
    }
    st.session_state.sj_active = False
    st.session_state.sj_done = True


# ---------- Questions ----------
QUESTIONS = [
    {
        "question": "팀 과제 제출 마감이 얼마 남지 않았는데 역할 분담이 아직 끝나지 않았다. 가장 먼저 할 행동은?",
        "choices": [
            "각자 맡을 일을 정하고 진행 상황을 공유한다.",
            "다른 사람이 먼저 나서기를 기다린다.",
            "혼자서 모든 일을 처리하려고 한다.",
            "시간이 부족하니 과제를 대충 마무리한다.",
        ],
        "answer": 0,
        "tag": "TEAMWORK",
    },
    {
        "question": "공부 중 이해되지 않는 개념을 발견했다. 가장 효과적인 대응은?",
        "choices": [
            "이해하지 못한 채 다음 내용으로 넘어간다.",
            "관련 자료를 찾아보고 모르는 부분을 질문한다.",
            "무조건 외우기만 한다.",
            "공부를 바로 그만둔다.",
        ],
        "answer": 1,
        "tag": "PROBLEM SOLVING",
    },
    {
        "question": "약속 시간에 늦을 것 같다는 사실을 알게 되었다. 가장 적절한 행동은?",
        "choices": [
            "아무 말 없이 늦게 도착한다.",
            "약속을 취소하고 연락하지 않는다.",
            "상대방에게 미리 연락해 상황을 알린다.",
            "늦는 사실을 숨긴다.",
        ],
        "answer": 2,
        "tag": "COMMUNICATION",
    },
    {
        "question": "인터넷에서 흥미로운 정보를 발견했지만 출처가 불분명하다. 어떻게 해야 할까?",
        "choices": [
            "흥미로운 내용이므로 바로 공유한다.",
            "출처와 다른 자료를 확인한 뒤 판단한다.",
            "댓글이 많으면 무조건 믿는다.",
            "제목만 읽고 사실이라고 생각한다.",
        ],
        "answer": 1,
        "tag": "INFORMATION",
    },
    {
        "question": "여러 과제가 같은 날 마감이다. 가장 효율적인 처리 방법은?",
        "choices": [
            "가장 쉬운 과제만 계속한다.",
            "모든 과제를 동시에 시작한다.",
            "마감일과 예상 소요 시간을 고려해 우선순위를 정한다.",
            "아무 과제도 시작하지 않는다.",
        ],
        "answer": 2,
        "tag": "PRIORITY",
    },
    {
        "question": "팀 활동 중 팀원과 의견이 크게 다르다. 가장 적절한 해결 방법은?",
        "choices": [
            "상대방의 의견을 듣고 근거를 비교한다.",
            "내 의견만 옳다고 주장한다.",
            "대화를 피하고 혼자 결정한다.",
            "팀 활동을 포기한다.",
        ],
        "answer": 0,
        "tag": "DECISION",
    },
]


# ---------- Styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=Noto+Sans+KR:wght@400;500;700;900&display=swap');

:root {
    --bg: #080d17;
    --panel: #111b2b;
    --panel2: #17253a;
    --line: #263c58;
    --blue: #36c8ff;
    --cyan: #83eaff;
    --red: #ff526d;
    --muted: #9aacc4;
}
.stApp {
    background:
      radial-gradient(ellipse at 12% 0%, rgba(31,113,170,.22), transparent 38%),
      radial-gradient(ellipse at 90% 15%, rgba(161,39,74,.15), transparent 34%),
      linear-gradient(135deg, #080d17 0%, #0b1422 55%, #080d17 100%);
    color: #edf5ff;
    font-family: 'Noto Sans KR', sans-serif;
}
.block-container {max-width: 1180px; padding-top: 1.5rem; padding-bottom: 3rem;}
h1,h2,h3,h4,p,label {color: #edf5ff;}
h1,h2,h3 {font-family: 'Rajdhani','Noto Sans KR',sans-serif; letter-spacing: .5px;}
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #17263b, #101a2a);
    border: 1px solid #2b4562;
    border-radius: 12px;
    padding: 14px 16px;
}
[data-testid="stMetricLabel"] {color: #9aacc4 !important;}
[data-testid="stMetricValue"] {color: #83eaff !important; font-family: 'Rajdhani',sans-serif;}
div.stButton > button, div.stFormSubmitButton > button {
    border: 1px solid #3189b7;
    background: linear-gradient(110deg, #12618c, #17436a);
    color: white;
    border-radius: 8px;
    min-height: 44px;
    font-weight: 800;
    transition: .15s ease;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {
    border-color: #83eaff;
    color: white;
    background: linear-gradient(110deg, #167ba9, #1b527e);
}
div[data-testid="stRadio"] label, div[data-testid="stCheckbox"] label {color:#e7f1ff;}
div[data-testid="stProgressBar"] > div > div {background: linear-gradient(90deg,#1b9bd1,#83eaff);}
hr {border-color: #263c58;}
section[data-testid="stSidebar"] {background:#0b1422;}
.hud-top {
    border: 1px solid #2c4864; border-left: 4px solid #36c8ff;
    background: linear-gradient(100deg,rgba(20,43,66,.96),rgba(12,22,37,.96));
    padding: 17px 20px; border-radius: 12px; margin-bottom: 14px;
}
.brand {font-family:'Rajdhani',sans-serif; font-weight:700; font-size:34px; letter-spacing:2px;}
.brand span {color:#36c8ff;}
.kicker {font-family:'Rajdhani',sans-serif; color:#83eaff; letter-spacing:3px; font-size:12px;}
.panel {
    background: linear-gradient(145deg, rgba(23,37,58,.96), rgba(13,24,40,.96));
    border:1px solid #2a405b; border-radius:13px; padding:18px; height:100%;
}
.panel-title {font-family:'Rajdhani',sans-serif; font-size:22px; font-weight:700; letter-spacing:1px;}
.panel-desc {color:#a9bad0; font-size:14px; line-height:1.7;}
.tag {
    display:inline-block; color:#83eaff; border:1px solid #28658a;
    background:rgba(27,119,164,.13); padding:3px 9px; border-radius:4px;
    font-size:11px; letter-spacing:1px; font-weight:700;
}
.big-number {font-family:'Rajdhani',sans-serif; font-size:48px; font-weight:700; color:#83eaff; line-height:1.1;}
.muted {color:#9aacc4; font-size:13px;}
.stProgress {margin-top:4px;}
</style>
""", unsafe_allow_html=True)


# ---------- Header / navigation ----------
st.markdown("""
<div class="hud-top">
  <div class="kicker">ESPORTS PERFORMANCE SIMULATOR</div>
  <div class="brand">PRO PLAYER <span>LAB</span></div>
  <div class="muted">REACTION  /  MULTITASKING  /  SITUATION JUDGMENT</div>
</div>
""", unsafe_allow_html=True)

nav_options = ["BRIEFING", "AIM TRAINING", "MULTITASKING", "SITUATION JUDGMENT", "PLAYER REPORT"]
nav_to_page = {
    "BRIEFING": "BRIEFING",
    "AIM TRAINING": "AIM",
    "MULTITASKING": "MULTI",
    "SITUATION JUDGMENT": "SJ",
    "PLAYER REPORT": "REPORT",
}
selected = st.radio(
    "Navigation",
    nav_options,
    horizontal=True,
    label_visibility="collapsed",
    key="nav",
)
page = nav_to_page[selected]

# Refresh only while a timed test is running.
if st.session_state.aim_active or st.session_state.multi_active or st.session_state.sj_active:
    st_autorefresh(interval=500, key="active_test_refresh")

st.markdown("---")


# =========================================================
# BRIEFING
# =========================================================
if page == "BRIEFING":
    st.markdown('<div class="kicker">MISSION CONTROL / 00</div>', unsafe_allow_html=True)
    st.title("훈련을 시작할 준비가 되었나요?")
    st.write("게임 경험이 없어도 참여할 수 있는 3가지 미션으로 플레이어 수행 능력을 확인합니다.")

    a, b, c = st.columns(3)
    with a:
        st.markdown("""
        <div class="panel">
          <div class="tag">MISSION 01</div>
          <div class="panel-title">🎯 AIM TRAINING</div>
          <p class="panel-desc">나타나는 표적을 빠르게 찾아 클릭하세요.<br><br><b>측정:</b> 반응 속도 · 정확도</p>
          <div class="muted">30 SEC / TARGET PRACTICE</div>
        </div>""", unsafe_allow_html=True)
    with b:
        st.markdown("""
        <div class="panel">
          <div class="tag">MISSION 02</div>
          <div class="panel-title">🧠 MULTITASKING</div>
          <p class="panel-desc">색깔·숫자·기호 정보를 동시에 확인하고 조건에 맞는 항목을 선택하세요.<br><br><b>측정:</b> 정보 처리 · 동시 판단</p>
          <div class="muted">10 ROUNDS / 60 SEC</div>
        </div>""", unsafe_allow_html=True)
    with c:
        st.markdown("""
        <div class="panel">
          <div class="tag">MISSION 03</div>
          <div class="panel-title">⚡ SITUATION JUDGMENT</div>
          <p class="panel-desc">일상생활에서 일어날 수 있는 상황을 읽고 가장 적절한 대응을 선택하세요.<br><br><b>측정:</b> 상황 판단 · 문제 해결</p>
          <div class="muted">6 QUESTIONS / 90 SEC</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("### ▶ MISSION STATUS")
    status_cols = st.columns(3)
    for col, key, label in zip(status_cols, ["aim", "multi", "sj"], ["AIM", "MULTITASKING", "JUDGMENT"]):
        done = key in st.session_state.results
        col.metric(label, "COMPLETE" if done else "STANDBY")
    st.info("각 미션을 완료하면 PLAYER REPORT에서 점수와 결과를 확인할 수 있습니다.")

    if st.button("전체 테스트 초기화", use_container_width=False):
        reset_all()
        st.rerun()


# =========================================================
# AIM TRAINING
# =========================================================
elif page == "AIM":
    st.markdown('<div class="kicker">MISSION 01 / TARGET ACQUISITION</div>', unsafe_allow_html=True)
    st.title("🎯 AIM TRAINING")
    st.write("훈련장에 나타나는 표적을 찾아 최대한 빠르게 클릭하세요.")

    with st.expander("미션 규칙", expanded=not st.session_state.aim_active):
        st.write("30초 동안 5×5 훈련장에 나타나는 🎯 표적을 클릭합니다. 다른 칸을 누르면 실수로 기록됩니다. 평균 반응 속도와 정확도를 바탕으로 점수를 계산합니다.")

    if not st.session_state.aim_active and not st.session_state.aim_done:
        if st.button("훈련 시작  ▶", type="primary", use_container_width=True):
            reset_test("aim")
            st.session_state.aim_active = True
            st.session_state.aim_start = time.time()
            st.session_state.aim_shown = time.time()
            st.session_state.aim_target = random.randrange(25)
            st.rerun()

    if st.session_state.aim_active:
        elapsed = time.time() - st.session_state.aim_start
        remaining = max(0, 30 - int(elapsed))
        st.progress(remaining / 30)
        top = st.columns(3)
        top[0].metric("TIME LEFT", f"{remaining}s")
        top[1].metric("HITS", st.session_state.aim_hits)
        top[2].metric("MISSES", st.session_state.aim_misses)

        st.markdown("#### TRAINING RANGE")
        st.caption("표적이 있는 칸을 클릭하세요.")
        for r in range(5):
            cols = st.columns(5, gap="small")
            for c in range(5):
                idx = r * 5 + c
                target = idx == st.session_state.aim_target
                label = "🎯" if target else "＋"
                if cols[c].button(label, key=f"aim_cell_{r}_{c}", use_container_width=True):
                    if target:
                        st.session_state.aim_times.append(time.time() - st.session_state.aim_shown)
                        st.session_state.aim_hits += 1
                        st.session_state.aim_target = random.randrange(25)
                        st.session_state.aim_shown = time.time()
                    else:
                        st.session_state.aim_misses += 1
                    st.rerun()

        if remaining <= 0:
            finish_aim()
            st.rerun()

    if st.session_state.aim_done:
        result = st.session_state.results["aim"]
        st.success("MISSION COMPLETE")
        x, y, z = st.columns(3)
        x.metric("AIM SCORE", f"{result['score']} / 100")
        y.metric("ACCURACY", f"{result['accuracy']}%")
        z.metric("AVG. REACTION", f"{result['avg_time']} sec")
        st.caption(f"성공 {result['hits']}회 · 실수 {result['misses']}회")
        if st.button("이 미션 다시 하기"):
            reset_test("aim")
            st.rerun()


# =========================================================
# MULTITASKING
# =========================================================
elif page == "MULTI":
    st.markdown('<div class="kicker">MISSION 02 / MULTI-CHANNEL SCAN</div>', unsafe_allow_html=True)
    st.title("🧠 MULTITASKING")
    st.write("세 가지 정보를 한 번에 확인하고 조건에 해당하는 항목을 모두 선택하세요.")

    with st.expander("미션 규칙", expanded=not st.session_state.multi_active):
        st.markdown("""
        - **색깔:** 파란색이면 선택
        - **숫자:** 짝수이면 선택
        - **기호:** 번개(⚡) 모양이면 선택
        - 총 10라운드이며, 60초 안에 가능한 한 정확하게 답하세요.
        """)

    if not st.session_state.multi_active and not st.session_state.multi_done:
        if st.button("훈련 시작  ▶", type="primary", use_container_width=True):
            reset_test("multi")
            st.session_state.multi_active = True
            st.session_state.multi_start = time.time()
            st.rerun()

    if st.session_state.multi_active:
        elapsed = time.time() - st.session_state.multi_start
        remaining = max(0, 60 - int(elapsed))
        if remaining <= 0 or st.session_state.multi_round >= 10:
            finish_multi()
            st.rerun()

        if st.session_state.multi_trial is None:
            st.session_state.multi_trial = {
                "color": random.choice(["파랑", "빨강", "초록"]),
                "number": random.randint(1, 9),
                "symbol": random.choice(["⚡", "★", "●"]),
                "start": time.time(),
            }

        trial = st.session_state.multi_trial
        st.progress(st.session_state.multi_round / 10)
        metrics = st.columns(3)
        metrics[0].metric("TIME LEFT", f"{remaining}s")
        metrics[1].metric("ROUND", f"{st.session_state.multi_round + 1}/10")
        metrics[2].metric("CORRECT", st.session_state.multi_correct)

        st.markdown("#### TACTICAL SCAN")
        c1, c2, c3 = st.columns(3)
        with c1:
            color_code = {"파랑": "#248cff", "빨강": "#ff526d", "초록": "#35c78a"}[trial["color"]]
            st.markdown(f"""
            <div class="panel" style="text-align:center;">
              <div class="muted">CHANNEL 01 / COLOR</div>
              <div style="height:82px;display:flex;align-items:center;justify-content:center;">
                <div style="width:54px;height:54px;border-radius:50%;background:{color_code};box-shadow:0 0 22px {color_code};"></div>
              </div>
              <b>{trial['color']}</b>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="panel" style="text-align:center;">
              <div class="muted">CHANNEL 02 / NUMBER</div>
              <div class="big-number" style="padding:12px 0;">{trial['number']}</div>
              <b>NUMBER SCAN</b>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class="panel" style="text-align:center;">
              <div class="muted">CHANNEL 03 / SIGNAL</div>
              <div class="big-number" style="padding:12px 0;">{trial['symbol']}</div>
              <b>SIGNAL SCAN</b>
            </div>""", unsafe_allow_html=True)

        with st.form(key=f"multi_answer_{st.session_state.multi_round}"):
            st.write("조건에 해당하는 항목을 모두 선택하세요.")
            pick_color = st.checkbox("색깔이 파란색이다", key=f"mc_{st.session_state.multi_round}")
            pick_number = st.checkbox("숫자가 짝수이다", key=f"mn_{st.session_state.multi_round}")
            pick_symbol = st.checkbox("번개 모양이다", key=f"ms_{st.session_state.multi_round}")
            submitted = st.form_submit_button("답안 제출  ▶", use_container_width=True)

        if submitted:
            expected = [
                trial["color"] == "파랑",
                trial["number"] % 2 == 0,
                trial["symbol"] == "⚡",
            ]
            chosen = [pick_color, pick_number, pick_symbol]
            st.session_state.multi_times.append(time.time() - trial["start"])
            if chosen == expected:
                st.session_state.multi_correct += 1
            else:
                st.session_state.multi_wrong += 1
            st.session_state.multi_round += 1
            st.session_state.multi_trial = None
            if st.session_state.multi_round >= 10:
                finish_multi()
            st.rerun()

    if st.session_state.multi_done:
        result = st.session_state.results["multi"]
        st.success("MISSION COMPLETE")
        x, y, z = st.columns(3)
        x.metric("MULTI SCORE", f"{result['score']} / 100")
        y.metric("CORRECT", f"{result['correct']} / 10")
        z.metric("AVG. RESPONSE", f"{result['avg_time']} sec")
        st.caption(f"오답 {result['wrong']}회")
        if st.button("이 미션 다시 하기"):
            reset_test("multi")
            st.rerun()


# =========================================================
# SITUATION JUDGMENT
# =========================================================
elif page == "SJ":
    st.markdown('<div class="kicker">MISSION 03 / DECISION PROTOCOL</div>', unsafe_allow_html=True)
    st.title("⚡ SITUATION JUDGMENT")
    st.write("일상적인 상황을 읽고 가장 적절한 대응을 선택하세요.")

    with st.expander("미션 규칙", expanded=not st.session_state.sj_active):
        st.write("총 6문제이며 제한 시간은 90초입니다. 게임 지식은 필요하지 않습니다. 상황을 읽고 가장 적절하다고 생각하는 답 하나를 선택하세요.")

    if not st.session_state.sj_active and not st.session_state.sj_done:
        if st.button("훈련 시작  ▶", type="primary", use_container_width=True):
            reset_test("sj")
            st.session_state.sj_active = True
            st.session_state.sj_start = time.time()
            st.session_state.sj_question_start = time.time()
            st.rerun()

    if st.session_state.sj_active:
        elapsed = time.time() - st.session_state.sj_start
        remaining = max(0, 90 - int(elapsed))
        if remaining <= 0 or st.session_state.sj_index >= len(QUESTIONS):
            finish_sj()
            st.rerun()

        q = QUESTIONS[st.session_state.sj_index]
        st.progress(st.session_state.sj_index / len(QUESTIONS))
        m1, m2, m3 = st.columns(3)
        m1.metric("TIME LEFT", f"{remaining}s")
        m2.metric("QUESTION", f"{st.session_state.sj_index + 1}/6")
        m3.metric("CORRECT", st.session_state.sj_correct)

        st.markdown(f'<div class="tag">{q["tag"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="panel" style="margin-top:12px;"><div class="panel-title">DECISION REQUIRED</div><p style="font-size:18px;line-height:1.8;">{q["question"]}</p></div>', unsafe_allow_html=True)

        with st.form(key=f"sj_form_{st.session_state.sj_index}"):
            answer = st.radio(
                "가장 적절한 대응을 선택하세요.",
                q["choices"],
                index=None,
                key=f"sj_choice_{st.session_state.sj_index}",
            )
            submitted = st.form_submit_button("선택 확정  ▶", use_container_width=True)

        if submitted and answer is not None:
            response_time = time.time() - st.session_state.sj_question_start
            st.session_state.sj_times.append(response_time)
            selected_index = q["choices"].index(answer)
            if selected_index == q["answer"]:
                st.session_state.sj_correct += 1
            else:
                st.session_state.sj_wrong += 1
            st.session_state.sj_index += 1
            st.session_state.sj_question_start = time.time()
            if st.session_state.sj_index >= len(QUESTIONS):
                finish_sj()
            st.rerun()

    if st.session_state.sj_done:
        result = st.session_state.results["sj"]
        st.success("MISSION COMPLETE")
        x, y, z = st.columns(3)
        x.metric("JUDGMENT SCORE", f"{result['score']} / 100")
        y.metric("CORRECT", f"{result['correct']} / 6")
        z.metric("AVG. RESPONSE", f"{result['avg_time']} sec")
        st.caption(f"오답 {result['wrong']}회")
        if st.button("이 미션 다시 하기"):
            reset_test("sj")
            st.rerun()


# =========================================================
# PLAYER REPORT
# =========================================================
elif page == "REPORT":
    st.markdown('<div class="kicker">POST-MISSION ANALYSIS / 04</div>', unsafe_allow_html=True)
    st.title("🏆 PLAYER REPORT")
    st.write("완료한 미션의 기록을 확인하고 영역별 수행 결과를 비교합니다.")

    results = st.session_state.results
    names = {"aim": "AIM", "multi": "MULTITASKING", "sj": "JUDGMENT"}
    for key in ["aim", "multi", "sj"]:
        if key in results:
            st.markdown(f"**{names[key]}**")
            st.progress(results[key]["score"] / 100)
            st.caption(f"{results[key]['score']} / 100")
        else:
            st.markdown(f"**{names[key]}** — 미완료")

    if len(results) == 3:
        scores = {
            "AIM": results["aim"]["score"],
            "MULTITASKING": results["multi"]["score"],
            "JUDGMENT": results["sj"]["score"],
        }
        overall = round(sum(scores.values()) / 3)
        if overall >= 90:
            grade, desc = "PRO", "이번 테스트에서 매우 높은 수행 점수를 기록했습니다."
        elif overall >= 75:
            grade, desc = "SEMI-PRO", "세 영역에서 전반적으로 높은 수행 점수를 기록했습니다."
        elif overall >= 60:
            grade, desc = "AMATEUR", "기본적인 수행 결과를 확인했습니다. 반복 훈련으로 발전시켜 보세요."
        else:
            grade, desc = "ROOKIE", "각 미션을 연습하며 자신의 수행 기록을 개선해 보세요."

        st.markdown(f"""
        <div class="hud-top" style="text-align:center;border-left:0;border-top:4px solid #36c8ff;">
          <div class="kicker">FINAL PLAYER RANK</div>
          <div class="big-number" style="font-size:64px;">{grade}</div>
          <div style="font-family:Rajdhani;font-size:28px;font-weight:700;">{overall} <span style="font-size:16px;color:#9aacc4;">/ 100 POINTS</span></div>
          <div class="muted">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### PERFORMANCE BREAKDOWN")
        cols = st.columns(3)
        for col, (name, score) in zip(cols, scores.items()):
            col.metric(name, f"{score} / 100")

        best = max(scores, key=scores.get)
        lowest = min(scores, key=scores.get)
        st.markdown("### FIELD ANALYSIS")
        st.success(f"상대적으로 높은 점수 영역: **{best}**")
        st.info(f"추가로 연습해 볼 영역: **{lowest}**")

        st.markdown("### RECORD DETAILS")
        d1, d2, d3 = st.columns(3)
        d1.metric("AIM AVG. REACTION", f"{results['aim']['avg_time']} sec")
        d2.metric("MULTITASKING CORRECT", f"{results['multi']['correct']} / 10")
        d3.metric("JUDGMENT CORRECT", f"{results['sj']['correct']} / 6")
    else:
        st.info(f"현재 {len(results)} / 3개 미션을 완료했습니다. 모든 미션을 마치면 최종 등급이 표시됩니다.")

    st.warning("이 결과는 웹앱 내 자체 점수 기준에 따른 참고용 기록입니다. 실제 인지능력, 게임 실력 또는 프로게이머 적성을 진단하거나 예측하는 검사는 아닙니다.")

    if st.button("전체 기록 초기화 및 재도전", type="primary"):
        reset_all()
        st.rerun()
