import httpx
import json
import re
from app.core.config import settings

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

async def classify_email_html(html_body: str) -> dict:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY no está configurada en el entorno")

    prompt = f"""
    Analiza el siguiente correo electrónico en formato HTML.
    Devuélveme SOLO un JSON válido con los campos:
    - is_phishing: true/false
    - score: número entre 0 y 100
    - recipients: arreglo de destinatarios (solo correo y nombre si lo logras extraer)
    - is_internal: si el destinatario es @mail.com marcalo como true en otro caso false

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

    raw_text = gemini_output.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")

    # 👇 Limpieza: quitar bloque ```json ... ```
    if raw_text.startswith("```"):
        raw_text = re.sub(r"^```json\s*|\s*```$", "", raw_text.strip(), flags=re.DOTALL)

    try:
        return json.loads(raw_text)
    except Exception:
        return {
            "is_phishing": False,
            "score": 0,
            "recipients": [],
            "is_internal": False,
            "reason": f"No se pudo parsear la respuesta: {raw_text[:200]}"
        }