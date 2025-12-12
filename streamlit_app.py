import streamlit as st
from openai import OpenAI
# import random  # not used anymore
import re
import datetime

# Show title and description.
st.set_page_config(page_title="오늘의 운세", page_icon="🔮")
st.title("🔮 오늘의 운세 🔮")
st.write(
    "안녕하세요. 좋은 아침입니다!"
)

# Cute UI CSS
st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(135deg, #fff7fb 0%, #fffef8 100%); }
    .cute-header { font-family: 'Comic Sans MS', 'Apple Chancery', 'Segoe UI', sans-serif; }
    .chat-box { border-radius: 16px; padding: 10px; background: #fff; box-shadow: 0 6px 18px rgba(0,0,0,0.06); }
    .sidebar .stButton button { border-radius: 8px; }
    .stMarkdown p { font-size:14px }
    </style>
    """,
    unsafe_allow_html=True,
)

def _determine_zodiac(month: int, day: int) -> str:
    # Western zodiac sign ranges (Korean names)
    if (month == 3 and day >= 21) or (month == 4 and day <= 19):
        return "양자리"
    if (month == 4 and day >= 20) or (month == 5 and day <= 20):
        return "황소자리"
    if (month == 5 and day >= 21) or (month == 6 and day <= 20):
        return "쌍둥이자리"
    if (month == 6 and day >= 21) or (month == 7 and day <= 22):
        return "게자리"
    if (month == 7 and day >= 23) or (month == 8 and day <= 22):
        return "사자자리"
    if (month == 8 and day >= 23) or (month == 9 and day <= 22):
        return "처녀자리"
    if (month == 9 and day >= 23) or (month == 10 and day <= 22):
        return "천칭자리"
    if (month == 10 and day >= 23) or (month == 11 and day <= 21):
        return "전갈자리"
    if (month == 11 and day >= 22) or (month == 12 and day <= 21):
        return "사수자리"
    if (month == 12 and day >= 22) or (month == 1 and day <= 19):
        return "염소자리"
    if (month == 1 and day >= 20) or (month == 2 and day <= 18):
        return "물병자리"
    return "물고기자리"


def _parse_birthdate_from_text(text: str) -> datetime.date | None:
    """Try to parse a date from the user's text. Supports YYYY-MM-DD and Korean 'X월 Y일' or MM/DD formats.
    If the year is not present, returns a date with year 2000 (sufficient for zodiac calculation).
    """
    # Full date with year: 1990-01-01 or 1990/01/01 or 1990.01.01
    m = re.search(r"(\d{4})[./-](\d{1,2})[./-](\d{1,2})", text)
    if m:
        year, month, day = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            return datetime.date(year, month, day)
        except Exception:
            return None

    # Korean style: 7월 11일
    m = re.search(r"(\d{1,2})\s*월\s*(\d{1,2})\s*일", text)
    if m:
        month, day = int(m.group(1)), int(m.group(2))
        try:
            return datetime.date(2000, month, day)
        except Exception:
            return None

    # Short numeric: 7/11 or 07-11
    m = re.search(r"\b(\d{1,2})[./-](\d{1,2})\b", text)
    if m:
        month, day = int(m.group(1)), int(m.group(2))
        try:
            return datetime.date(2000, month, day)
        except Exception:
            return None

    return None


def _detect_requested_section(text: str) -> str | None:
    """Detect if the user asked for a specific horoscope section.
    Returns one of: '전반운','연애운','금전운','직장운','건강운' or None if no specific one asked.
    """
    sections = {
        "전반운": ["전반운", "종합운", "종합"],
        "연애운": ["연애운", "사랑운"],
        "금전운": ["금전운", "재물운"],
        "직장운": ["직장운", "일운", "커리어"],
        "건강운": ["건강운", "체력", "건강"],
    }
    for k, synonyms in sections.items():
        for s in synonyms:
            if s in text:
                return k
    return None

# Ask user for their OpenAI API key via `st.text_input`.
# Alternatively, you can store the API key in `./.streamlit/secrets.toml` and access it
# via `st.secrets`, see https://docs.streamlit.io/develop/concepts/connections/secrets-management
openai_api_key = st.text_input("OpenAI API Key", type="password")
if not openai_api_key:
    st.info("Please add your OpenAI API key to continue.", icon="🗝️")
else:

    # Create an OpenAI client.
    client = OpenAI(api_key=openai_api_key)

    # Sidebar: Model settings (collapsible)
    with st.sidebar.expander("Model Settings", expanded=True):
        available_models = [
            "gpt-3.5-turbo",
            "gpt-4",
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-3.5-turbo-0613",
            "custom",
        ]
        model = st.selectbox("Model", options=available_models, index=0)
        if model == "custom":
            model = st.text_input("Custom model name", value="gpt-3.5-turbo")

        # Default system prompt for general assistant (editable)
        default_system_prompt = (
            "당신은 친절하고 명확하게 대답하는 한국어 비서입니다. 사용자 질문에 친절하게 답해주세요."
        )
        system_prompt = st.text_area("System prompt", value=default_system_prompt)
        # A special system prompt used specifically when generating horoscope responses
        horoscope_system_prompt = (
            "당신은 전문 점성가입니다. 사용자가 제공한 생년월일/별자리에 대해 '오늘의 운세'를 제공하십시오. "
            "응답은 한국어로 간결하게 작성하고, 전반운, 연애운, 금전운, 직장운, 건강운을 각각 한두 문장으로 요약하십시오. "
            "마지막에 하루의 행동 제안(한 줄)을 덧붙여 주세요. 친절하고 긍정적인 어조를 유지하세요."
        )
        temperature = st.slider("Temperature", min_value=0.0, max_value=2.0, value=0.7, step=0.1)
        max_tokens = st.slider("Max tokens", min_value=16, max_value=4096, value=1024, step=1)
        if st.button("Reset conversation"):
            st.session_state.messages = []
        st.sidebar.markdown("---")
        st.sidebar.markdown("**사용 예시**: '오늘의 운세', '금전운 알려줘', '연애운 어때?' 등으로 질문하세요.")
    # messages persist across reruns.
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "awaiting_birthdate" not in st.session_state:
        st.session_state.awaiting_birthdate = False
    if "birthdate" not in st.session_state:
        st.session_state.birthdate = None
    if "requested_section" not in st.session_state:
        st.session_state.requested_section = None

    # Ensure the system prompt is present as the first message if provided
    # Replace an existing system message or insert a new one
    if system_prompt:
        if len(st.session_state.messages) == 0 or st.session_state.messages[0]["role"] != "system":
            st.session_state.messages.insert(0, {"role": "system", "content": system_prompt})
        else:
            st.session_state.messages[0]["content"] = system_prompt

    # Remove explicit birthdate input — keep chat-only interface
    # We'll prompt the user for birthdate when they ask for a horoscope.

    # Display the existing chat messages via `st.chat_message`.
    for message in st.session_state.messages:
        display_role = "assistant" if message["role"] == "system" else message["role"]
        with st.chat_message(display_role):
            st.markdown(message["content"])

    # Create a chat input field to allow the user to enter a message. This will display
    # automatically at the bottom of the page.
    if prompt := st.chat_input("궁금한 점을 입력하세요 (예: 오늘의 운세)"):

        # Store and display the current prompt.
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # If we're waiting for the user's birthdate, attempt to parse it and produce horoscope
        if st.session_state.awaiting_birthdate:
            bd = _parse_birthdate_from_text(prompt)
            if bd:
                st.session_state.birthdate = bd
                st.session_state.awaiting_birthdate = False
                # Compute zodiac and age
                today = datetime.date.today()
                try:
                    age = today.year - bd.year - ((today.month, today.day) < (bd.month, bd.day))
                except Exception:
                    age = None
                zodiac = _determine_zodiac(bd.month, bd.day)
                # Build horoscope request and call the model with specialty prompt
                # Honor requested_section if present: ask model to only respond with that field.
                only_section = st.session_state.requested_section
                if only_section:
                    section_instruction = f"다음 항목 중에서 **{only_section}**만 한두 문장으로 설명해주세요. 다른 항목은 언급하지 마세요."
                else:
                    section_instruction = "전반운, 연애운, 금전운, 직장운, 건강운을 각각 한두 문장으로 요약하고, 마지막에 하루의 행동 제안 한 줄을 추가하세요."

                horoscope_request = (
                    f"생년월일: {bd.isoformat()}" + (f"(만 {age}세), " if age is not None else ", ")
                    + f"별자리: {zodiac}. 오늘의 운세 알려줘. 응답은 한국어로, 전반운/연애운/금전운/직장운/건강운(각 한두 문장), 마지막에 행동 제안 한 줄 포함."
                )
                # tack on section instruction
                horoscope_request = horoscope_request + "\n" + section_instruction
                # Create a short message list with a horoscope system prompt
                stream = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": horoscope_system_prompt},
                        {"role": "user", "content": horoscope_request},
                    ],
                    temperature=float(temperature),
                    max_tokens=int(max_tokens),
                    stream=True,
                )
                with st.chat_message("assistant"):
                    response = st.write_stream(stream)
                st.session_state.messages.append({"role": "assistant", "content": f"🔮 {response}"})
                st.session_state.requested_section = None
            else:
                # If birthdate parsing failed, ask again
                with st.chat_message("assistant"):
                    st.markdown("😊 생년월일을 YYYY-MM-DD 형식으로 입력해주세요 (예: 1990-07-11).")
                st.session_state.messages.append({"role": "assistant", "content": "😊 생년월일을 YYYY-MM-DD 형식으로 입력해주세요 (예: 1990-07-11)."})
                st.session_state.awaiting_birthdate = True
        else:
            # If the user asked for a horoscope, ask for birthdate first
            # detect if they asked a specific section as well
            requested_section = _detect_requested_section(prompt)
            if "운세" in prompt or "오늘의 운세" in prompt or "운세 알려줘" in prompt or requested_section is not None:
                st.session_state.requested_section = requested_section
                with st.chat_message("assistant"):
                    st.markdown("😊 생년월일을 YYYY-MM-DD 형식으로 입력해주세요 (예: 1990-07-11).")
                st.session_state.messages.append({"role": "assistant", "content": "😊 생년월일을 YYYY-MM-DD 형식으로 입력해주세요 (예: 1990-07-11)."})
                st.session_state.awaiting_birthdate = True
            else:
                # Normal chat flow using the general system prompt
                stream = client.chat.completions.create(
                    model=model,
                    messages=[{"role": m["role"], "content": m["content"]} for m in st.session_state.messages],
                    temperature=float(temperature),
                    max_tokens=int(max_tokens),
                    stream=True,
                )
                with st.chat_message("assistant"):
                    response = st.write_stream(stream)
                st.session_state.messages.append({"role": "assistant", "content": f"🌸 {response}"})
        # response already created above depending on flow

    # Footer: show the active model & current settings
    st.sidebar.markdown("---")
    st.sidebar.write(f"**Active model:** {model}")
    st.sidebar.write(f"**Temperature:** {temperature}")
    st.sidebar.write(f"**Max tokens:** {max_tokens}")

    # No '운세 보기' button — we handle horoscope via the chat flow only.
