import requests
from typing import Any, Text, Dict, List

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet


# 👉 Acción personalizada para guardar el reporte en el backend
class ActionSaveReport(Action):

    def name(self) -> Text:
        return "action_save_report"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:
        """
        Envía el reporte de riesgo al backend FastAPI.
        """

        # Extraer datos del chatbot
        risk_type = tracker.get_slot("risk_type")
        descripcion = tracker.latest_message.get("text")  # usamos el último mensaje del usuario

        # ⚠️ usuario_id lo controla el frontend (ahora fijo en 1)
        usuario_id = 1  

        # Endpoint del backend (ajusta si tu ruta cambia)
        url = "http://backend:8000/api/reportes"

        payload = {
            "usuario_id": usuario_id,
            "tipo": risk_type,
            "descripcion": descripcion,
            "latitud": None,   # El frontend se encargará de enviarlos
            "longitud": None,
            "foto": None
        }

        try:
            response = requests.post(url, json=payload)

            if response.status_code == 200 or response.status_code == 201:
                dispatcher.utter_message(
                    text=f"✅ Tu reporte de tipo **{risk_type}** ha sido guardado exitosamente."
                )
            else:
                dispatcher.utter_message(
                    text="⚠️ Hubo un problema al guardar tu reporte en el sistema."
                )

        except Exception as e:
            dispatcher.utter_message(
                text=f"❌ Error de conexión con el servidor: {e}"
            )

        # Retornamos el slot para mantener consistencia
        return [SlotSet("risk_type", risk_type)]
