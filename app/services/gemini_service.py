import httpx
import json
import re
from app.core.config import settings

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

async def classify_email_html(html_body: str) -> dict:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY no está configurada en el entorno")
    
    print(html_body)
    
    prompt = f"""
    Analiza el siguiente correo electrónico en formato HTML.
    Devuélveme SOLO un JSON válido con estos campos:
    - is_phishing: true o false
    - score: número entre 0 y 100
    - recipients: arreglo de destinatarios; cada destinatario debe ser un objeto con
    {{ "email": "correo@dominio", "name": "Nombre opcional", "is_internal": true|false }}
    Marca is_internal true si el dominio es @mail.local
    - sender_email: dirección de correo del remitente (string) o null si no se detecta
    - subject: asunto del correo (string) o sin asunto si no se detecta
    - message_id: Message-ID extraído de headers si está disponible (string) o null
    - reason: explicación breve de la clasificación (string)

    HTML:
    {html_body}
    """

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            GEMINI_URL,
            params={"key": settings.gemini_api_key},
            json=payload,
            timeout=60
        )
    response.raise_for_status()
    gemini_output = response.json()

    raw_text = (
        gemini_output
        .get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [{}])[0]
        .get("text", "")
    ) or ""

    # Quitar bloques de código ```json ... ``` o ``` ... ```
    raw_text = raw_text.strip()
    if raw_text.startswith("```"):
        raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL).strip()

    # Intentar parsear JSON; si falla, devolver estructura por defecto con motivo
    try:
        parsed = json.loads(raw_text)
    except Exception:
        return {
            "is_phishing": False,
            "score": 0,
            "recipients": [],
            "sender_email": None,
            "subject": None,
            "message_id": None,
            "reason": f"No se pudo parsear la respuesta: {raw_text[:400]}"
        }

    # Normalizar campos mínimos y tipos
    result = {
        "is_phishing": bool(parsed.get("is_phishing", False)),
        "score": int(parsed.get("score", 0)) if parsed.get("score") is not None else 0,
        "recipients": parsed.get("recipients", []) if isinstance(parsed.get("recipients", []), list) else [],
        "sender_email": parsed.get("sender_email") if parsed.get("sender_email") else None,
        "subject": parsed.get("subject") if parsed.get("subject") else None,
        "message_id": parsed.get("message_id") if parsed.get("message_id") else None,
        "reason": parsed.get("reason") or parsed.get("explanation") or ""
    }

    return result