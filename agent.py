import anthropic, os, dotenv, requests

dotenv.load_dotenv()
claude_api_key = os.getenv("ANTHROPIC_API_KEY")
client = anthropic.Anthropic(api_key=claude_api_key)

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
    }
]

def agent(mesaj):
    response = sendClaude(mesaj)
    print(response)

    if response.stop_reason == "tool_use":
        tool_block = response.content[0]

        sonuc = hesap_makinesi(tool_block.input["ifade"])

        response2 = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=2000,
            tools=tools,
            messages=[
                {"role": "user", "content": mesaj},
                {"role": "assistant", "content": response.content},
                {"role": "user", "content": [{"type": "tool_result", "tool_use_id": tool_block.id, "content": sonuc}]}
            ]
        )
        return response2.content[0].text
    else:
        return response.content[0].text


def sendClaude(data):
    response = client.messages.create(model="claude-haiku-4-5-20251001", max_tokens=2000, tools=tools, messages=[{"role":"user", "content": data}] )
    return response

def hesap_makinesi(ifade):
    sonuc = eval(ifade)
    return str(sonuc)

print(agent("Bugün çok güzel bir hava var"))