
import streamlit as st
import sys
import tempfile
from pathlib import Path

# ---------------- PROJECT PATH ----------------

BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

st.set_page_config(
    page_title="AgriAgent AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

.stApp { background: #f4f7ef; }

[data-testid="stSidebar"] { background: #123d2b; }
[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stSidebar"] hr { border-color: #56745d; }

.main-heading {
    font-size: 35px;
    font-weight: 800;
    color: #17432d;
}

.sub-heading { color: #788778; font-size: 14px; }

.hero {
    background: linear-gradient(110deg, #123d2b, #347c4c);
    padding: 35px;
    border-radius: 20px;
    color: white;
    margin: 15px 0;
}

.hero h1 {
    color: white;
    font-size: 36px;
    font-weight: 800;
}

.hero p { color: #e4f1e4; line-height: 1.8; }

.section-title {
    color: #17432d;
    font-size: 24px;
    font-weight: 700;
    margin-top: 25px;
}

.agent-card {
    background: white;
    border-radius: 17px;
    padding: 20px;
    border: 1px solid #e2eadd;
    margin-bottom: 15px;
    min-height: 135px;
    box-shadow: 0 4px 15px rgba(0,0,0,.04);
}

.agent-card h3 { color: #205337; font-size: 18px; }
.agent-card p { color: #778477; font-size: 13px; }

.stButton button, .stFormSubmitButton button {
    background: #287448;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
}

.stButton button:hover, .stFormSubmitButton button:hover {
    background: #17432d;
    color: white;
}

[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #e2eadd;
}

.footer {
    text-align: center;
    color: #839082;
    padding: 25px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

defaults = {
    "chat_history": [],
    "last_results": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------------- HELPERS ----------------

def show_result(title, result):
    st.success(title)

    if isinstance(result, (dict, list)):
        st.json(result)
    else:
        st.write(result)


def show_weather_result(result):

    if isinstance(result, dict):

        if "error" in result:
            st.error(f"Weather API Error: {result['error']}")
            return

        st.subheader("Weather Report")

        st.write("City:", result.get("city", "Unknown"))

        st.metric(
            "Temperature",
            f"{result.get('temperature')} °C"
        )

        st.metric(
            "Humidity",
            f"{result.get('humidity')} %"
        )

        st.write(
            "Weather:",
            result.get("description", "Unavailable")
        )

    else:
        st.write(result)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("# 🌱 AgriAgent")
    st.caption("INTELLIGENT AGRICULTURE")
    st.markdown("---")

    page = st.radio(
        "MAIN MENU",
        [
            "Dashboard",
            "Crop Recommendation",
            "Disease Detection",
            "Fertilizer Recommendation",
            "Weather Forecast",
            "AI Assistant"
        ],
        key="main_page"
    )

    st.markdown("---")
    st.markdown("🌾 Smart Farming")
    st.caption("Growing a better tomorrow.")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.markdown(
        '<div class="main-heading">Welcome to AgriAgent 🌿</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="sub-heading">Your intelligent companion for modern agriculture.</p>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1.1, 1])

    with left:

        st.markdown("""
        <div class="hero">
            <h1>Grow Smarter.<br>Farm Better.</h1>
            <p>
            Discover smarter farming with Artificial Intelligence.
            Analyze soil, identify plant diseases and make
            informed agricultural decisions.
            </p>
            <h4>🌱 Smart Agriculture | Better Future</h4>
        </div>
        """, unsafe_allow_html=True)

    with right:

        st.image(
            "https://images.unsplash.com/photo-1500382017468-9049fed747ef",
            use_container_width=True
        )

    st.markdown(
        '<div class="section-title">Explore Our AI Agents</div>',
        unsafe_allow_html=True
    )

    agents = [
        ("🌱", "Crop Recommendation",
         "Discover suitable crops based on soil and climate."),
        ("🍃", "Disease Detection",
         "Identify plant diseases using leaf photographs."),
        ("🧪", "Fertilizer Recommendation",
         "Get fertilizer suggestions based on soil nutrients."),
        ("🌦️", "Weather Forecast",
         "Check weather information for your location."),
        ("🤖", "AI Assistant",
         "Get answers to your agriculture questions.")
    ]

    for i in range(0, len(agents), 2):

        cols = st.columns(2)

        for j, col in enumerate(cols):

            if i + j < len(agents):

                icon, title, description = agents[i + j]

                with col:

                    st.markdown(f"""
                    <div class="agent-card">
                        <h3>{icon} {title}</h3>
                        <p>{description}</p>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="footer">
        🌱 AgriAgent AI | Intelligent Agriculture Platform
    </div>
    """, unsafe_allow_html=True)


# ---------------- CROP RECOMMENDATION ----------------

elif page == "Crop Recommendation":

    st.markdown(
        '<div class="main-heading">🌱 Crop Recommendation</div>',
        unsafe_allow_html=True
    )

    st.write("Enter your soil and environmental information.")

    try:

        from agents.crop_agent import recommend_crop

        with st.form("crop_form"):

            st.subheader("Soil Nutrients")

            c1, c2, c3 = st.columns(3)

            N = c1.number_input("Nitrogen (N)", min_value=0.0)
            P = c2.number_input("Phosphorus (P)", min_value=0.0)
            K = c3.number_input("Potassium (K)", min_value=0.0)

            st.subheader("Environmental Conditions")

            c1, c2 = st.columns(2)

            temperature = c1.number_input("Temperature", value=25.0)
            humidity = c2.number_input("Humidity", value=70.0)

            c1, c2 = st.columns(2)

            ph = c1.number_input(
                "Soil pH", value=6.5,
                min_value=0.0, max_value=14.0
            )

            rainfall = c2.number_input(
                "Rainfall", value=100.0,
                min_value=0.0
            )

            submit = st.form_submit_button("🌱 Recommend Crop")

        if submit:

            with st.spinner("Analyzing soil conditions..."):

                result = recommend_crop(
                    N, P, K,
                    temperature, humidity,
                    ph, rainfall
                )

            if isinstance(result, (tuple, list)) and len(result) == 2:

                crop, explanation = result

                st.success(f"Recommended Crop: {crop}")

                st.subheader("🤖 AI Explanation")
                st.write(explanation)

            else:
                show_result("Crop recommendation generated!", result)

    except Exception as e:

        st.error(f"Crop Agent Error: {e}")


# ---------------- DISEASE DETECTION ----------------

elif page == "Disease Detection":

    st.markdown(
        '<div class="main-heading">🍃 Plant Disease Detection</div>',
        unsafe_allow_html=True
    )

    st.write("Upload a plant leaf photograph to detect possible diseases.")

    try:

        from agents.disease_agent import detect_disease

        uploaded = st.file_uploader(
            "Upload Leaf Image",
            type=["jpg", "jpeg", "png"],
            key="disease_image"
        )

        if uploaded:

            st.image(
                uploaded,
                caption="Your Uploaded Leaf",
                use_container_width=True
            )

            if st.button("🔍 Detect Disease", key="detect_button"):

                temp_path = None

                try:

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=Path(uploaded.name).suffix
                    ) as temp:

                        temp.write(uploaded.getvalue())
                        temp_path = Path(temp.name)

                    with st.spinner("Analyzing leaf image..."):

                        result = detect_disease(temp_path)

                    if isinstance(result, (tuple, list)) and len(result) == 3:

                        disease, confidence, explanation = result

                        st.success(f"Predicted Disease: {disease}")

                        st.metric(
                            "Detection Confidence",
                            f"{float(confidence):.2%}"
                        )

                        st.subheader("AI Explanation")
                        st.write(explanation)

                    else:

                        show_result("Disease analysis completed!", result)

                except Exception as e:

                    st.error(f"Disease Detection Error: {e}")

                finally:

                    if temp_path and temp_path.exists():
                        temp_path.unlink()

    except Exception as e:

        st.error(f"Disease Agent Error: {e}")


# ---------------- FERTILIZER ----------------

elif page == "Fertilizer Recommendation":

    st.markdown(
        '<div class="main-heading">🧪 Fertilizer Recommendation</div>',
        unsafe_allow_html=True
    )

    st.write("Get fertilizer recommendations for your crop.")

    try:

        from agents.fertilizer_agent import recommend_fertilizer

        with st.form("fertilizer_form"):

            crop = st.text_input(
                "Crop Name",
                placeholder="Example: Rice"
            )

            c1, c2, c3 = st.columns(3)

            N = c1.number_input("Nitrogen", min_value=0.0)
            P = c2.number_input("Phosphorus", min_value=0.0)
            K = c3.number_input("Potassium", min_value=0.0)

            ph = st.number_input(
                "Soil pH",
                min_value=0.0,
                max_value=14.0,
                value=6.5
            )

            submit = st.form_submit_button("🧪 Get Recommendation")

        if submit:

            if not crop.strip():

                st.warning("Enter a crop name.")

            else:

                with st.spinner("Preparing recommendation..."):

                    result = recommend_fertilizer(
                        crop.strip(), N, P, K, ph
                    )

                show_result("Recommendation Generated!", result)

    except Exception as e:

        st.error(f"Fertilizer Agent Error: {e}")


# ---------------- WEATHER ----------------

elif page == "Weather Forecast":

    st.markdown(
        '<div class="main-heading">🌦️ Weather Forecast</div>',
        unsafe_allow_html=True
    )

    st.write("Enter your city to get the weather report.")

    try:

        from agents.weather_agent import get_weather

        with st.form("weather_form"):

            city = st.text_input(
                "City Name",
                placeholder="Example: Bengaluru"
            )

            submit = st.form_submit_button("🌤️ Get Weather")

        if submit:

            if not city.strip():

                st.warning("Please enter your city.")

            else:

                with st.spinner("Getting weather information..."):

                    result = get_weather(city.strip())

                show_weather_result(result)

    except Exception as e:

        st.error(f"Weather Agent Error: {e}")


# ---------------- AI ASSISTANT ----------------

elif page == "AI Assistant":

    st.markdown(
        '<div class="main-heading">🤖 AgriAgent Multi-Agent Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="hero">
        <h1>One Question. Multiple AI Agents.</h1>
        <p>
        Get intelligent agricultural solutions through collaboration
        between Crop, Disease, Fertilizer and Weather Agents.
        </p>
        <h4>🌱 Powered by Groq AI | Llama 3.3</h4>
    </div>
    """, unsafe_allow_html=True)

    st.write(
        "Enter your farming question and provide the available information."
    )

    try:

        from coordinator.ai_coordinator import collaborate_agents

    except Exception as e:

        st.error(f"Coordinator Import Error: {e}")
        st.stop()

    # DISPLAY CHAT HISTORY

    for msg in st.session_state.chat_history:

        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    col1, col2 = st.columns([4, 1])

    with col2:

        if st.button("🗑️ Clear Chat", use_container_width=True):

            st.session_state.chat_history = []
            st.rerun()

    st.markdown("---")

    with st.form("multi_agent_form"):

        st.subheader("💬 Ask Your Farming Question")

        question = st.text_area(
            "Your Question",
            placeholder="Example: My tomato plants have yellow leaves. Which fertilizer should I use?",
            height=100
        )

        st.markdown("---")

        st.subheader("🌱 1. Soil and Climate Information")

        c1, c2, c3 = st.columns(3)

        N = c1.number_input("Nitrogen (N)", min_value=0.0, key="multi_N")
        P = c2.number_input("Phosphorus (P)", min_value=0.0, key="multi_P")
        K = c3.number_input("Potassium (K)", min_value=0.0, key="multi_K")

        c1, c2 = st.columns(2)

        temperature = c1.number_input(
            "Temperature (°C)", value=25.0, key="multi_temp"
        )

        humidity = c2.number_input(
            "Humidity (%)", value=70.0, key="multi_humidity"
        )

        c1, c2 = st.columns(2)

        ph = c1.number_input(
            "Soil pH",
            min_value=0.0,
            max_value=14.0,
            value=6.5,
            key="multi_ph"
        )

        rainfall = c2.number_input(
            "Rainfall (mm)",
            min_value=0.0,
            value=100.0,
            key="multi_rainfall"
        )

        st.markdown("---")

        st.subheader("🧪 2. Fertilizer Information")

        crop = st.text_input(
            "Crop Name",
            placeholder="Example: Tomato",
            key="multi_crop"
        )

        st.markdown("---")

        st.subheader("🌦️ 3. Weather Information")

        city = st.text_input(
            "Your City",
            placeholder="Example: Bengaluru",
            key="multi_city"
        )

        st.markdown("---")

        st.subheader("🍃 4. Disease Detection")

        uploaded = st.file_uploader(
            "Upload Plant Leaf Image (Optional)",
            type=["jpg", "jpeg", "png"],
            key="multi_leaf"
        )

        if uploaded:

            st.image(
                uploaded,
                caption="Uploaded Plant Leaf",
                use_container_width=True
            )

        submit = st.form_submit_button(
            "🚀 Start Multi-Agent Collaboration",
            use_container_width=True
        )

    if submit:

        if not question.strip():

            st.warning("Please enter your farming question.")

        else:

            details = {
                "N": N,
                "P": P,
                "K": K,
                "temperature": temperature,
                "humidity": humidity,
                "ph": ph,
                "rainfall": rainfall,
                "crop": crop.strip(),
                "city": city.strip()
            }

            temp_path = None

            try:

                if uploaded:

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=Path(uploaded.name).suffix
                    ) as temp:

                        temp.write(uploaded.getvalue())
                        temp_path = Path(temp.name)

                    details["image_path"] = temp_path

                previous_history = list(
                    st.session_state.chat_history
                )

                with st.spinner(
                    "🤖 AI Coordinator is activating specialist agents..."
                ):

                    result = collaborate_agents(
                        question,
                        details,
                        previous_history
                    )

                answer = str(result)

                st.session_state.chat_history.append({
                    "role": "user",
                    "content": question
                })

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

                st.session_state.last_results = {
                    "question": question,
                    "answer": answer
                }

                st.success("Multi-Agent Collaboration Completed!")

                st.rerun()

            except Exception as e:

                st.error(f"Multi-Agent Execution Error: {e}")

            finally:

                if temp_path and temp_path.exists():
                    temp_path.unlink()


# ---------------- FOOTER ----------------

st.markdown("---")

st.markdown(
    '<div class="footer">'
    'AgriAgent AI 🌱 | Powered by Artificial Intelligence'
    '</div>',
    unsafe_allow_html=True
)
