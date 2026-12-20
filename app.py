from flask import Flask, request, jsonify

app = Flask(__name__)

def criar_resposta(texto, encerrar=True, reprompt=None):
    resp = {
        "version": "1.0",
        "response": {
            "outputSpeech": {
                "type": "SSML",
                "ssml": f"<speak>{texto}</speak>"
            },
            "shouldEndSession": encerrar
        }
    }
    if reprompt:
        resp["response"]["reprompt"] = {
            "outputSpeech": {
                "type": "SSML",
                "ssml": f"<speak>{reprompt}</speak>"
            }
        }
    return jsonify(resp)

@app.route("/", methods=["POST"])
def alexa_webhook():
    data = request.get_json(silent=True) or {}
    req = data.get("request", {})
    req_type = req.get("type")

    # Quando você diz "Alexa, abrir luz noturna"
    if req_type == "LaunchRequest":
        fala = "Luz noturna ativada. Por quantos minutos ou segundos você quer deixar acesa?"
        return criar_resposta(fala, encerrar=False, reprompt=fala)

    # Quando você diz um comando
    if req_type == "IntentRequest":
        intent = req.get("intent", {})
        nome_intent = intent.get("name")
        slots = intent.get("slots", {})

        if nome_intent == "AcenderLuzIntent":
            texto_tempo = "30 segundos"

            seg_val = slots.get("segundos", {}).get("value")
            min_val = slots.get("minutos", {}).get("value")

            if seg_val:
                texto_tempo = f"{int(seg_val)} segundos"
            elif min_val:
                texto_tempo = f"{int(min_val)} minutos"

            # Apenas uma pausa de 10s para não estourar o limite do SSML da Amazon
            pausas = '<break time="10s"/>'
            fala = f"Ligando luz por {texto_tempo}.{pausas}Tempo encerrado."
            return criar_resposta(fala, encerrar=True)

        if nome_intent in ("AMAZON.StopIntent", "AMAZON.CancelIntent"):
            return criar_resposta("Luz noturna desligada.", encerrar=True)

    return criar_resposta("Não entendi. Tente dizer: acender por 30 segundos.", encerrar=False)

@app.route("/", methods=["GET"])
def status():
    return "Luz Noturna online!"

if __name__ == "__main__":
    app.run(port=5000)
