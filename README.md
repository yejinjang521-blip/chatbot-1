
# 오늘의 운세

심플한, 귀여운 Streamlit 챗봇입니다. 채팅에서 '오늘의 운세'를 물어보면 챗봇이 생년월일을 요청하고, 생년월일을 알려주면 운세를 알려줍니다.
특정 항목만 묻고 싶다면 '금전운 알려줘'처럼 질문하면 해당 항목만 응답합니다. 단순히 '운세'라고 물으면 종합운세 및 모든 항목을 응답합니다.

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://chatbot-template.streamlit.app/)

### How to run it on your own machine

1. Install the requirements

   ```
   $ pip install -r requirements.txt
   ```

2. Run the app

   ```
   $ streamlit run streamlit_app.py

### Features

- **Model Settings**: Use the sidebar to pick from multiple models or enter a custom model name.
- **System Prompt**: Configure the assistant's system prompt in the sidebar.
- **Temperature**: Adjust randomness using the Temperature slider.
- **Max Tokens**: Limit the maximum tokens per response using the slider.
- **Reset Conversation**: Clear the chat history using the Reset Conversation button in the sidebar.
 - **Horoscope Mode**: Ask '오늘의 운세' in the chat; the assistant will then ask for your birthdate and return a horoscope.
   ```
