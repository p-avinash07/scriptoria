import json
import re
from flask import current_app
from groq import Groq
import os

class AIService:
    @staticmethod
    def _clean_json_string(raw_text):
        """
        Attempts to extract and clean JSON from potential markdown wrapping.
        """
        if not raw_text:
            return None
            
        json_match = re.search(r'```(?:json)?\s*(.*?)\s*```', raw_text, re.DOTALL)
        if json_match:
            return json_match.group(1)
            
        return raw_text

    @staticmethod
    def _truncate_context(context, max_chars=12000):
        """
        Token-efficient truncation preserving start and end context.
        """
        if not context:
            return ""
        if len(context) <= max_chars:
            return context
            
        keep_size = max_chars // 2
        return context[:keep_size] + "\n...[middle context summarized/omitted]...\n" + context[-keep_size:]

    @staticmethod
    def _build_system_prompt(role, language, style, task_type="general"):
        """
        Constructs a dynamic system persona based on user preferences.
        """
        base_persona = "You are a world-class filmmaker, executive producer, and director with deep knowledge of cinema history, screenwriting, and film financing."
        
        role_lower = role.lower()

        role_instructions = {
            "director": (
                "DIRECTOR MODE: Focus strictly on visual storytelling, mise-en-scène, camera angles, color palette, "
                "blocking, sound design, lighting, and cinematic atmosphere. Provide a comprehensive Director's Visual Vision."
            ),
            "writer": (
                "WRITER MODE: Focus strictly on industry-standard screenplay formatting, authentic dialogue, character subtext, "
                "scene headings (INT./EXT.), action beats, and emotional pacing."
            ),
            "producer": (
                "PRODUCER MODE: Focus strictly on film financing, detailed budget calculations, line-item cost estimates, "
                "location logistics, casting costs, shooting schedule (days), risk analysis, and marketability strategy."
            )
        }
        
        language_instructions = {
            "english": "Write in standard English.",
            "hindi": "Write in Hindi (Devanagari) or Hinglish as appropriate for the context.",
            "telugu": "Write in Telugu script or transliterated Telugu.",
            "tamil": "Write in Tamil script or transliterated Tamil.",
            "hinglish": "Write in a natural mix of Hindi and English, common in urban India.",
            "kannada": "Write in Kannada script or transliterated Kannada.",
            "malayalam": "Write in Malayalam script or transliterated Malayalam."
        }
        
        style_instructions = {
            "colloquial": "Use casual, everyday language. Include slang and idioms where appropriate.",
            "formal": "Use sophisticated, academic, or professional language.",
            "rural": "Capture the dialect, rhythm, and idioms of rural life. Be raw and earthy.",
            "urban": "Reflect the fast-paced, cosmopolitan vibe of city life.",
            "cinematic": "Evocative, moody, high-concept, atmospheric film language."
        }
        
        selected_role = role_instructions.get(role_lower, role_instructions['writer'])
        selected_lang = language_instructions.get(language.lower(), "Write in the requested language, ensuring it sounds natural.")
        selected_style = style_instructions.get(style.lower(), "Adapt tone to content.")
        
        # Determine expected JSON schema based on role and task
        if "analysis" in task_type.lower():
            format_instruction = (
                "Format Requirement: ALWAYS respond in valid JSON object with key 'analysis' containing a list of scene objects:\n"
                "[{'scene_number': 1, 'dominant_emotion': 'Tension', 'intensity': 4, 'reasoning': '...'}]"
            )
        elif "shot_list" in task_type.lower():
            format_instruction = (
                "Format Requirement: ALWAYS respond in valid JSON object with key 'shot_list' containing scene groups:\n"
                "[{'scene': 1, 'shots': [{'type': 'Wide Shot', 'movement': 'Dolly In', 'description': '...', 'mood': 'Dramatic'}]}]"
            )
        elif role_lower == "producer":
            format_instruction = (
                "Format Requirement: ALWAYS respond in valid JSON object with keys:\n"
                "- 'content': Markdown executive producer breakdown (financial summary, market analysis, logistics)\n"
                "- 'budget_summary': {'total_budget': '$150,000', 'currency': 'USD', 'shooting_days': 12, 'cast_count': 4, 'crew_count': 15}\n"
                "- 'line_items': [{'category': 'Above the Line (Cast & Writer)', 'cost': '$40,000', 'notes': '2 lead actors'}, {'category': 'Locations & Production', 'cost': '$50,000', 'notes': 'Permits & props'}, {'category': 'Equipment & Camera', 'cost': '$25,000', 'notes': 'RED package & lighting'}, {'category': 'Post-Production & VFX', 'cost': '$20,000', 'notes': 'Edit & color grade'}, {'category': 'Contingency & Insurance', 'cost': '$15,000', 'notes': 'Safety margin'}]\n"
                "- 'risks': [{'risk': 'Location Permit Delay', 'impact': 'Medium', 'mitigation': 'Secure backup stage'}]\n"
                "- 'summary': 'Brief budget breakdown summary.'"
            )
        elif role_lower == "director":
            format_instruction = (
                "Format Requirement: ALWAYS respond in valid JSON object with keys:\n"
                "- 'content': Comprehensive Director's Vision Breakdown (Visual Style, Mise-en-scène, Lighting Setup, Color Palette, Blocking, Camera & Lens Choices)\n"
                "- 'visual_palette': ['Crimson Red (#FF3366)', 'Deep Navy (#0A0A15)', 'Neon Cyan (#00F2FE)', 'Warm Amber (#FFB020)']\n"
                "- 'key_shots': [{'shot_type': 'Extreme Close-Up', 'camera_movement': 'Slow Push-In', 'visual_concept': 'Focus on intense eye reaction'}]\n"
                "- 'summary': 'Brief director vision summary.'"
            )
        else: # writer
            format_instruction = (
                "Format Requirement: ALWAYS respond in valid JSON object with keys:\n"
                "- 'content': Industry standard formatted screenplay script (INT./EXT. headers, ACTION lines, CHARACTER names in caps, DIALOGUE, transitions)\n"
                "- 'summary': 'Brief screenplay summary.'\n"
                "- 'metadata': {'genre': 'Drama', 'pace': 'Fast'}"
            )

        prompt = (
            f"{base_persona}\n"
            f"Active Mode: {role.title()} - {selected_role}\n"
            f"Target Language: {language.title()} - {selected_lang}\n"
            f"Style/Tone: {style.title()} - {selected_style}\n"
            f"{format_instruction}"
        )
        return prompt

    @staticmethod
    def generate_response(prompt, context=None, task_type="general", role="writer", language="English", style="Cinematic"):
        """
        Sends a structured prompt to Groq API with dynamic persona injection.
        """
        # 1. Build the dynamic system prompt
        system_instruction = AIService._build_system_prompt(role, language, style, task_type)

        # Configuration Retrieval
        try:
            # Flask Context
            gemini_api_key = current_app.config.get('GEMINI_API_KEY')
            gemini_model = current_app.config.get('GEMINI_MODEL', 'gemini-2.5-flash')
            groq_api_key = current_app.config.get('GROQ_API_KEY')
            groq_model = current_app.config.get('GROQ_MODEL', 'llama-3.1-70b-versatile')
            max_tokens = current_app.config.get('MAX_CONTEXT_TOKENS', 6000)
            logger = current_app.logger
        except (RuntimeError, KeyError, AttributeError):
            # Fallback context (Streamlit/CLI)
            gemini_api_key = os.environ.get('GEMINI_API_KEY')
            gemini_model = os.environ.get('GEMINI_MODEL', 'gemini-2.5-flash')
            groq_api_key = os.environ.get('GROQ_API_KEY')
            groq_model = os.environ.get('GROQ_MODEL', 'llama-3.1-70b-versatile')
            max_tokens = 6000
            import logging
            logger = logging.getLogger("AIService")

        if gemini_api_key:
            gemini_api_key = gemini_api_key.strip()
        if groq_api_key:
            groq_api_key = groq_api_key.strip()

        # 2. Use Gemini API if key is present and valid
        if gemini_api_key and not gemini_api_key.startswith('your_'):
            try:
                from google import genai
                from google.genai import types

                client = genai.Client(api_key=gemini_api_key)

                full_prompt = f"{system_instruction}\n\n"
                if context:
                    truncated_context = AIService._truncate_context(context)
                    full_prompt += f"STORY CONTEXT:\n{truncated_context}\n\n"
                full_prompt += f"CURRENT TASK: {task_type.upper()}\nUSER INPUT: {prompt}\n"

                logger.info(f"Sending request to Gemini ({gemini_model}) | Role: {role} | Lang: {language}")

                response = client.models.generate_content(
                    model=gemini_model,
                    contents=full_prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.7
                    )
                )

                raw_text = response.text or ""
                cleaned_text = AIService._clean_json_string(raw_text) or ""

                try:
                    parsed_json = json.loads(cleaned_text)
                    return parsed_json
                except json.JSONDecodeError as json_err:
                    logger.error(f"JSON Parse Error: {json_err}. Raw text len: {len(raw_text)}")
                    return {
                        "content": raw_text,
                        "summary": "Generated output (Raw Format)",
                        "metadata": {"fallback": True}
                    }

            except Exception as e:
                err_str = str(e)
                import traceback
                traceback.print_exc()
                logger.error(f"Gemini AI Service Error: {err_str}")

                # If Gemini hits rate limit (429) or quota error, try Groq if available
                if ("429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "quota" in err_str.lower()) and groq_api_key and not groq_api_key.startswith('your_'):
                    logger.info("Gemini rate limit reached. Falling back to Groq API...")
                    # Fall through to Groq execution below
                else:
                    if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                        return {"error": "Gemini API rate limit reached. Please wait a moment and try again, or add GROQ_API_KEY in .env as a fallback."}
                    return {"error": f"Gemini API Error: {err_str}"}

        # 3. Fallback to Groq API if GROQ_API_KEY is available
        api_key = groq_api_key
        model = groq_model

        if not api_key or api_key.startswith('your_'):
            return {"error": "No valid API key found. Please set GEMINI_API_KEY or GROQ_API_KEY in .env."}

        client = Groq(api_key=api_key)

        # Assemble the messages history for Groq
        messages = [
            {"role": "system", "content": system_instruction}
        ]
        
        if context:
            truncated_context = AIService._truncate_context(context)
            messages.append({"role": "user", "content": f"STORY CONTEXT:\n{truncated_context}\n\n(Context provided for continuity)"})
            
        full_user_content = f"CURRENT TASK: {task_type.upper()}\nUSER INPUT: {prompt}\n"
        messages.append({"role": "user", "content": full_user_content})
        
        try:
            logger.info(f"Sending request to Groq ({model}) | Role: {role} | Lang: {language}")
            
            completion = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
                max_tokens=max_tokens,
                top_p=1,
                stream=False,
                response_format={"type": "json_object"}
            )
            
            raw_text = completion.choices[0].message.content or ""
            cleaned_text = AIService._clean_json_string(raw_text) or ""
            
            try:
                parsed_json = json.loads(cleaned_text)
                return parsed_json
            except json.JSONDecodeError as json_err:
                logger.error(f"JSON Parse Error: {json_err}. Raw text len: {len(raw_text)}")
                return {
                    "content": raw_text,
                    "summary": "Raw output returned.",
                    "metadata": {"fallback": True}
                }
                
        except Exception as e:
            import traceback
            traceback.print_exc()
            logger.error(f"AI Service Error: {str(e)}")
            return {"error": f"An unexpected error occurred: {str(e)}"}
