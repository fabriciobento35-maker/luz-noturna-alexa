from flask import Flask
from ask_sdk_core.skill_builder import SkillBuilder
from ask_sdk_core.dispatch_components import AbstractRequestHandler, AbstractExceptionHandler
from ask_sdk_core.utils import is_request_type, is_intent_name
from ask_sdk_webservice_support.webservice_handler import WebserviceSkillHandler

app = Flask(__name__)

class LaunchRequestHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_request_type("LaunchRequest")(handler_input)

    def handle(self, handler_input):
        fala = "Luz noturna ativada. Por quantos minutos ou segundos você quer deixar acesa?"
        return handler_input.response_builder.speak(fala).ask(fala).response

class AcenderLuzIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_intent_name("AcenderLuzIntent")(handler_input)

    def handle(self, handler_input):
        slots = handler_input.request_envelope.request.intent.slots
        total_segundos = 30
        texto_tempo = "30 segundos"

        if "segundos" in slots and slots["segundos"].value:
            seg = int(slots["segundos"].value)
            total_segundos = seg
            texto_tempo = f"{seg} segundos"
        elif "minutos" in slots and slots["minutos"].value:
            minu = int(slots["minutos"].value)
            total_segundos = minu * 60
            texto_tempo = f"{minu} minutos"

        if total_segundos > 600:
            total_segundos = 600
            texto_tempo = "10 minutos"

        blocos_10s = total_segundos // 10
        resto = total_segundos % 10
        pausas = '<break time="10s"/>' * blocos_10s
        if resto > 0:
            pausas += f'<break time="{resto}s"/>'

        fala = f"Ligando luz por {texto_tempo}.{pausas}Tempo encerrado."
        return handler_input.response_builder.speak(fala).set_should_end_session(True).response

class CancelOrStopIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return (is_intent_name("AMAZON.CancelIntent")(handler_input) or
                is_intent_name("AMAZON.StopIntent")(handler_input))

    def handle(self, handler_input):
        return handler_input.response_builder.speak("Luz noturna desligada.").set_should_end_session(True).response

class CatchAllExceptionHandler(AbstractExceptionHandler):
    def can_handle(self, handler_input, exception):
        return True

    def handle(self, handler_input, exception):
        return handler_input.response_builder.speak("Não entendi. Tente dizer: acender por 30 segundos.").ask("Tente dizer: acender por 30 segundos.").response

sb = SkillBuilder()
sb.add_request_handler(LaunchRequestHandler())
sb.add_request_handler(AcenderLuzIntentHandler())
sb.add_request_handler(CancelOrStopIntentHandler())
sb.add_exception_handler(CatchAllExceptionHandler())

handler = WebserviceSkillHandler(skill=sb.create(), verify_signature=False, verify_timestamp=False)

@app.route("/", methods=["POST"])
def invoke_skill():
    from flask import request
    return handler.verify_request_and_dispatch(request.headers, request.data.decode("utf-8"))

if __name__ == "__main__":
    app.run(port=5000)
