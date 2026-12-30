import streamlit as st
from PIL import Image
import json
from google import genai

st.set_page_config(page_title="Кошачья мимика", page_icon="😼")
st.title("😼 Анализ состояния кошки по мимике")
st.write("Сделайте фото или загрузите снимок мордочки кошки крупным планом.")

# Введите ваш API-ключ в боковой панели
api_key = st.sidebar.text_input("Gemini API Key", type="password")

img_file = st.camera_input("Сфотографировать кошку") or st.file_uploader(
    "Или загрузите фото", type=["jpg", "jpeg", "png"]
)

PROMPT = """
Проанализируй мимику кошки на этом фото по шкале Feline Grimace Scale (FGS) и её общему языку тела.
Верни ответ СТРОГО в формате JSON со следующими полями:
{
  "mood": "краткий вердикт (например: Расслаблена / Насторожена / Стресс / Возможная боль)",
  "ears": "описание положения ушей (0 - вперед, 1 - разведены, 2 - прижаты)",
  "eyes": "описание глаз (открыты / расслаблены / прищурены)",
  "whiskers": "положение усов (расслаблены / вытянуты вперед / прижаты)",
  "muzzle": "напряжение морды",
  "summary": "пояснение для владельца в 1-2 предложениях"
}
Если кошки на фото нет, верни {"error": "Кошка не найдена"}.
"""

if img_file is not None:
    image = Image.open(img_file)
    st.image(image, caption="Загруженное фото", use_container_width=True)

    if st.button("Проанализировать мимику"):
        if not api_key:
            st.warning("Пожалуйста, укажите API-ключ в меню слева.")
        else:
            with st.spinner("Изучаю уши, глаза и усы..."):
                try:
                    client = genai.Client(api_key=api_key)
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[image, PROMPT],
                    )
                    # Убираем возможную обёртку ```json ... ```
                    raw_text = response.text.strip().removeprefix("```json").removesuffix("```").strip()
                    data = json.loads(raw_text)

                    if "error" in data:
                        st.error(data["error"])
                    else:
                        st.subheader(f"Состояние: {data['mood']}")
                        st.info(data['summary'])
                        
                        col1, col2 = st.columns(2)
                        col1.markdown(f"**Уши:** {data['ears']}")
                        col1.markdown(f"**Глаза:** {data['eyes']}")
                        col2.markdown(f"**Усы:** {data['whiskers']}")
                        col2.markdown(f"**Морда:** {data['muzzle']}")
                except Exception as e:
                    st.error(f"Ошибка анализа: {e}")
