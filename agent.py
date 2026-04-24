import anthropic, os, dotenv, requests, streamlit as st

dotenv.load_dotenv()
claude_api_key = os.getenv("ANTHROPIC_API_KEY")
weather_api_key = os.getenv("OPENWEATHER_API_KEY")

client = anthropic.Anthropic(api_key=claude_api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

tools = [
    {
        "name": "hesap_makinesi",
        "description": "Matematiksel işlemler yapar. Toplama, çıkarma, çarpma, bölme.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ifade": {
                    "type": "string",
                    "description": "Hesaplanacak matematiksel ifade. Örnek: '500 * 31.5'"
                }
            },
        "required": ["ifade"]
        }
    },
    {
        "name": "hava_durumu",
        "description": "Hava durumu hakkında bilgi verir, güneşli bulutlu vs.",
        "input_schema": {
            "type": "object",
            "properties": {
                "sehir": {
                    "type": "string",
                    "description": "Hava durumu kontrol edilecek il ingilizcesi. Örnek: 'london'"
                }
            },
        "required": ["sehir"]
        }
    }
]

def agent(mesaj):
    st.session_state.messages.append({"role": "user", "content": mesaj})
    response = sendClaude()

    if response.stop_reason == "tool_use":
        tool_block = response.content[0]

        if tool_block.name == "hesap_makinesi":
            sonuc = hesap_makinesi(tool_block.input["ifade"])
        elif tool_block.name == "hava_durumu":
            sonuc = hava_durumu(tool_block.input["sehir"])

        response2 = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=2000,
            tools=tools,
            messages=st.session_state.messages + [
                {"role": "assistant", "content": response.content},
                {"role": "user", "content": [{"type": "tool_result", "tool_use_id": tool_block.id, "content": sonuc}]}
            ]
        )
        st.session_state.messages.append({"role": "assistant", "content": response2.content[0].text})
        return response2.content[0].text
    else:
        st.session_state.messages.append({"role": "assistant", "content": response.content[0].text})
        return response.content[0].text

def sendClaude():
    response = client.messages.create(model="claude-haiku-4-5-20251001", max_tokens=2000, tools=tools, messages=st.session_state.messages )
    return response

def hesap_makinesi(ifade):
    sonuc = eval(ifade)
    return str(sonuc)

def hava_durumu(sehir):
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={sehir}&appid={weather_api_key}&units=metric"
        response = requests.get(url)
        data = response.json()
        return str(data)
    except Exception as e:
        st.write(e)

userInput = st.text_input("Selam", placeholder="Ne sormak istiyorsanız sorun!")
sendButton = st.button("Gönder")

if userInput and sendButton:
    with st.spinner("Bekleniyor..."):
        cevap = agent(userInput)
    st.write(f"Agent : {cevap} \n")