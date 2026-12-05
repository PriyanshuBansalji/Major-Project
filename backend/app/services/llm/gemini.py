import json
import logging
from typing import Dict, Any, List, Optional
import httpx
from app.core.config import settings

logger = logging.getLogger("netsentinel.llm")


class GeminiService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model = settings.GEMINI_MODEL or "gemini-2.5-flash"

    def is_configured(self) -> bool:
        return bool(self.api_key and len(self.api_key.strip()) > 5)

    async def investigate_alert(self, alert_data: Dict[str, Any], rag_references: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Synthesize alert evidence, RAG context, and LLM explanation.
        """
        # Build structured context
        rag_text = "\n---\n".join([
            f"Source: {r.get('title')}\nExcerpt: {r.get('content')}"
            for r in rag_references[:3]
        ]) if rag_references else "No relevant knowledge-base documents retrieved."

        telemetry_summary = {
            "title": alert_data.get("title"),
            "severity": alert_data.get("severity"),
            "category": alert_data.get("category"),
            "source": f"{alert_data.get('src_ip')}:{alert_data.get('src_port')}",
            "destination": f"{alert_data.get('dest_ip')}:{alert_data.get('dest_port')}",
            "protocol": alert_data.get("protocol"),
            "signature_evidence": alert_data.get("signature_evidence"),
            "rule_evidence": alert_data.get("rule_evidence"),
            "ml_evidence": alert_data.get("ml_evidence"),
        }

        # If Gemini key is not configured, return deterministic local expert synthesis
        if not self.is_configured():
            return self._generate_fallback_investigation(telemetry_summary, rag_references)

        prompt = f"""You are a security analyst reviewing a network alert. Analyze the evidence below and provide a clear investigation report.

ALERT DETAILS:
{json.dumps(telemetry_summary, indent=2)}

RELEVANT SECURITY KNOWLEDGE:
{rag_text}

Write your analysis as a JSON object with these fields:
1. "summary": What happened in simple terms (2-3 sentences)
2. "evidence_breakdown": Key observations from the data
3. "detection_rationale": Why this was flagged
4. "benign_hypotheses": Could this be normal/harmless activity?
5. "verification_steps": What to check to confirm or rule out the threat
6. "defensive_actions": What to do if it is confirmed malicious
7. "uncertainty_and_limitations": What we don't know or can't confirm

Keep the language clear and practical. Respond ONLY with valid JSON."""

        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.2,
                    "maxOutputTokens": 1024,
                    "responseMimeType": "application/json"
                }
            }

            async with httpx.AsyncClient(timeout=25.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        raw_text = candidates[0]["content"]["parts"][0]["text"]
                        try:
                            parsed = json.loads(raw_text)
                            return parsed
                        except Exception:
                            return {
                                "summary": raw_text[:300],
                                "evidence_breakdown": "Extracted via LLM raw response.",
                                "detection_rationale": "Event matched detection signatures and anomaly parameters.",
                                "benign_hypotheses": "Potential authorized system scan or admin task.",
                                "verification_steps": "Inspect local firewall and host process list.",
                                "defensive_actions": "Isolate host if abnormal activity persists.",
                                "uncertainty_and_limitations": "LLM response format varied."
                            }
                logger.warning(f"Gemini API returned status {resp.status_code}: {resp.text}")
        except Exception as e:
            logger.error(f"Error calling Gemini API: {str(e)}")

        return self._generate_fallback_investigation(telemetry_summary, rag_references, error_note="Gemini API request failed or timed out. Local analyst synthesis provided.")

    def _generate_fallback_investigation(self, telemetry: Dict[str, Any], rag_references: List[Dict[str, Any]], error_note: Optional[str] = None) -> Dict[str, Any]:
        title = telemetry.get("title", "Security Alert")
        category = telemetry.get("category", "General Security")
        src = telemetry.get("source", "Unknown")
        dst = telemetry.get("destination", "Unknown")
        sev = telemetry.get("severity", "medium").upper()

        summary = f"[{sev} SEVERITY] Observed {category} activity ('{title}') originating from source {src} towards destination {dst}."
        if error_note:
            summary += f" ({error_note})"
        elif not self.is_configured():
            summary += " (Notice: GEMINI_API_KEY is not configured. Local deterministic expert analysis shown.)"

        evidence = f"Source {src} generated connection patterns matching category '{category}'. "
        if telemetry.get("rule_evidence"):
            evidence += f"Matched custom rule threshold: {telemetry['rule_evidence']}. "
        if telemetry.get("ml_evidence"):
            evidence += f"ML Random Forest scored attack probability: {telemetry['ml_evidence']}. "

        return {
            "summary": summary,
            "evidence_breakdown": evidence,
            "detection_rationale": f"The activity triggered detection criteria based on network signatures and observed packet/byte rates aligning with {category}.",
            "benign_hypotheses": "Could represent an authorized internal vulnerability scan, automated health check, or network administration utility.",
            "verification_steps": f"1. Query host telemetry on {src.split(':')[0]} for active processes.\n2. Correlate with firewall access logs on destination port {dst.split(':')[-1]}.\n3. Verify if change management or authorized penetration testing was scheduled.",
            "defensive_actions": "1. Temporarily place host in monitored egress group.\n2. Review endpoint authentication logs for failed login bursts.\n3. Verify patch levels for services listening on the destination port.",
            "uncertainty_and_limitations": "Full packet payload was not inspected to preserve privacy. Analysis is grounded strictly on connection metadata and flow features."
        }

    async def chat_analysis(self, query: str, alert_context: Optional[Dict[str, Any]], rag_references: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Chat assistant grounded in available telemetry and RAG.
        """
        if not self.is_configured():
            # Honest response when Gemini key is not configured
            rag_titles = [r.get("title") for r in rag_references] if rag_references else []
            rag_summary = f"Retrieved knowledge context: {', '.join(rag_titles)}" if rag_titles else "No specific documents matched."
            return {
                "answer": f"**NetSentinel AI Assistant (Local Mode)**\n\nI processed your inquiry: *\"{query}\"*\n\n{rag_summary}\n\n*Notice*: The Google Gemini API key (`GEMINI_API_KEY`) is not configured in `.env`. I am answering using deterministic local cybersecurity knowledge. To enable full generative conversational reasoning, please add your Gemini API key in Settings or `.env`.",
                "references": rag_references,
                "telemetry_grounding": alert_context or {},
                "uncertainty_note": "Local mode active: Answers are synthesized from indexed documentation and available alert telemetry."
            }

        rag_text = "\n---\n".join([
            f"Title: {r.get('title')}\nContent: {r.get('content')}"
            for r in rag_references[:4]
        ])

        prompt = f"""You are a helpful security analyst assistant for a network monitoring tool.
Answer the user's question based only on the security data and knowledge base documents provided below.
If you don't have enough information, say so clearly instead of guessing.

ALERT CONTEXT:
{json.dumps(alert_context, indent=2) if alert_context else "No specific alert selected."}

KNOWLEDGE BASE:
{rag_text if rag_text else "None available."}

USER QUESTION:
{query}

How to respond:
- Use plain, clear language — no unnecessary jargon
- Use bullet points for lists and steps
- Bold important terms with **term**
- Keep it concise but complete
- If something is uncertain, say "I'm not sure" rather than inventing details
- Format your response in Markdown"""

        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 800}
            }
            async with httpx.AsyncClient(timeout=25.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    answer = data["candidates"][0]["content"]["parts"][0]["text"]
                    return {
                        "answer": answer,
                        "references": rag_references,
                        "telemetry_grounding": alert_context or {},
                        "uncertainty_note": "Response generated using Gemini LLM grounded with available telemetry and RAG."
                    }
        except Exception as e:
            logger.error(f"Gemini chat error: {str(e)}")

        return {
            "answer": f"Encountered an issue communicating with the Gemini API. Grounded query: {query}",
            "references": rag_references,
            "telemetry_grounding": alert_context or {},
            "uncertainty_note": "LLM API connection error."
        }

