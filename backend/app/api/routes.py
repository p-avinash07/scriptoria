from flask import Blueprint, request, jsonify, session, current_app, send_file
from backend.app.services.ai_service import AIService
from backend.app.services.export_service import ExportService

api_bp = Blueprint('api', __name__, url_prefix='/api')

def _handle_api_error(result):
    if 'error' not in result:
        return None
    err_msg = str(result.get('error', '')).lower()
    if "rate limit" in err_msg or "429" in err_msg or "resource_exhausted" in err_msg or "quota" in err_msg:
        return jsonify(result), 429
    if "connect" in err_msg or "timed out" in err_msg:
        return jsonify(result), 503
    return jsonify(result), 400

@api_bp.route('/generate', methods=['POST'])
def generate_story():
    data = request.get_json()
    
    if not data or 'prompt' not in data:
        return jsonify({"error": "Missing prompt"}), 400
        
    prompt = data['prompt']
    task_type = data.get('taskType', 'general')
    role = data.get('role', 'writer')          # Default role if not provided
    language = data.get('language', 'English') # Default language
    style = data.get('style', 'cinematic')     # Default style
    
    # Session handling - retrieve context
    context = session.get('story_context', '')
    
    # Call AI Service with expanded parameters
    result = AIService.generate_response(prompt, context=context, 
                                         task_type=task_type, 
                                         role=role, 
                                         language=language, 
                                         style=style)
    
    err_response = _handle_api_error(result)
    if err_response:
        return err_response
        
    # Update session context
    if 'content' in result:
        new_content = result.get('content', '')
        new_entry = f"\n[Task: {task_type} | Role: {role} | Lang: {language}]\nUser: {prompt}\nAI: {new_content}"
        
        updated_context = context + new_entry
        if len(updated_context) > 12000:
            updated_context = updated_context[-12000:]
            
        session['story_context'] = updated_context
        
    return jsonify(result)

@api_bp.route('/generate_screenplay', methods=['POST'])
def generate_screenplay():
    data = request.get_json()
    
    if not data or 'story' not in data:
        return jsonify({"error": "Missing 'story' field in request body"}), 400
        
    story = data['story']
    role = data.get('mode', 'writer').lower()
    language = data.get('language', 'English')
    style = data.get('style', 'cinematic')
    
    context = session.get('story_context', '')
    
    if role == 'producer':
        task_prompt = f"Create a comprehensive Film Production & Financial Budget Breakdown for this story concept:\n\n{story}"
        task_type = "producer_budget_breakdown"
    elif role == 'director':
        task_prompt = f"Create a comprehensive Director's Visual Vision, Color Palette, and Camera Strategy for this story concept:\n\n{story}"
        task_type = "director_visual_vision"
    else: # writer
        task_prompt = f"Convert this story beat/scene outline into a properly formatted screenplay script:\n\n{story}"
        task_type = "screenplay_script"

    result = AIService.generate_response(
        prompt=task_prompt,
        context=context,
        task_type=task_type,
        role=role,
        language=language,
        style=style
    )
    
    err_response = _handle_api_error(result)
    if err_response:
        return err_response
        
    # Save session data
    session['last_role'] = role
    if 'content' in result:
        session['last_screenplay'] = result['content']
    if 'budget_summary' in result:
        session['last_budget_summary'] = result['budget_summary']
        session['last_line_items'] = result.get('line_items', [])
        session['last_risks'] = result.get('risks', [])
    if 'visual_palette' in result:
        session['last_visual_palette'] = result['visual_palette']
        session['last_key_shots'] = result.get('key_shots', [])

    if 'summary' in result:
        summary = result.get('summary', 'Output generated.')
        new_entry = f"\n[Task: {task_type} | Mode: {role}]\nInput: {story[:50]}...\nSummary: {summary}"
        
        updated_context = context + new_entry
        if len(updated_context) > 12000:
            updated_context = updated_context[-12000:]
            
        session['story_context'] = updated_context
        
    return jsonify(result)

@api_bp.route('/analyze_screenplay', methods=['POST'])
def analyze_screenplay():
    data = request.get_json()
    
    if not data or 'screenplay' not in data:
        return jsonify({"error": "Missing 'screenplay' field"}), 400
        
    screenplay_text = data['screenplay']
    
    # Prompt for structured analysis
    # We do NOT include session context here - analysis should be objective based on the text provided
    prompt_instruction = (
        "Analyze the following screenplay scene by scene.\n"
        "Generate an Emotional Arc Timeline with the following structure for each scene:\n"
        "- Scene Number\n"
        "- Dominant Emotion (e.g., Fear, Joy, Tension)\n"
        "- Intensity (1-5 scale)\n"
        "- Brief reasoning\n\n"
        "Return the output as a JSON object with a key 'analysis' containing a list of objects.\n\n"
        f"SCREENPLAY:\n{screenplay_text[:10000]}" # Safety truncate
    )
    
    result = AIService.generate_response(
        prompt=prompt_instruction,
        task_type="screenplay_analysis",
        role="director", 
        language="English", # Analysis is technical, keep English
        style="Analytical"
    )
    
    err_response = _handle_api_error(result)
    if err_response:
        return err_response
    
    if 'analysis' in result:
        session['last_analysis'] = result['analysis']

    return jsonify(result)

@api_bp.route('/generate_shotlist', methods=['POST'])
def generate_shotlist():
    data = request.get_json()
    
    if not data or 'screenplay' not in data:
        return jsonify({"error": "Missing 'screenplay' field"}), 400
        
    screenplay_text = data['screenplay']
    
    prompt_instruction = (
        "Create a professional film Shot List based on the following screenplay.\n"
        "Group the output by SCENE.\n"
        "For each scene, provide a list of shots with:\n"
        "- Shot Type (e.g., ECU, MCU, Wide, Over-the-Shoulder)\n"
        "- Camera Movement/Angle (e.g., Dolly In, Low Angle, Handheld)\n"
        "- Description/Focus (what is in the shot)\n"
        "- Mood/Rationale (why this shot?)\n\n"
        "Use real film production terminology.\n"
        "Return the output as a JSON object with a key 'shot_list' containing the scenes and their shots.\n\n"
        f"SCREENPLAY:\n{screenplay_text[:8000]}"
    )
    
    result = AIService.generate_response(
        prompt=prompt_instruction,
        task_type="shot_list_generation",
        role="director",
        language="English",
        style="Technical"
    )
    
    err_response = _handle_api_error(result)
    if err_response:
        return err_response
    
    if 'shot_list' in result:
        session['last_shotlist'] = result['shot_list']
        
    return jsonify(result)

@api_bp.route('/producer_breakdown', methods=['POST'])
def generate_producer_breakdown():
    data = request.get_json()
    if not data or 'screenplay' not in data:
        return jsonify({"error": "Missing 'screenplay' field"}), 400

    screenplay_text = data['screenplay']
    prompt_instruction = (
        "Generate a comprehensive Producer Financial & Budget Breakdown for this screenplay/story concept.\n"
        "Include estimated total budget, shooting days, cast size, crew size, itemized expense categories (Above-The-Line, Production/Locations, Equipment, Post-Production/VFX, Contingency), and risk analysis.\n\n"
        f"SCREENPLAY CONTENT:\n{screenplay_text[:8000]}"
    )

    result = AIService.generate_response(
        prompt=prompt_instruction,
        task_type="producer_budget_breakdown",
        role="producer",
        language="English",
        style="Formal"
    )

    err_response = _handle_api_error(result)
    if err_response:
        return err_response

    if 'budget_summary' in result:
        session['last_budget_summary'] = result['budget_summary']
        session['last_line_items'] = result.get('line_items', [])
        session['last_risks'] = result.get('risks', [])

    return jsonify(result)

@api_bp.route('/reset', methods=['POST'])
def reset_session():
    session.clear() 
    return jsonify({"message": "Session reset successfully"})

@api_bp.route('/session', methods=['GET', 'POST'])
def session_state():
    if request.method == 'POST':
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        if 'preferences' in data:
            session['preferences'] = data['preferences']
            
        if 'creator_name' in data:
            session['creator_name'] = data['creator_name']
            
        return jsonify({"message": "Session updated"})
    
    return jsonify({
        "prior_context": bool(session.get('story_context')),
        "preferences": session.get('preferences', {}),
        "creator_name": session.get('creator_name', ''),
        "role": session.get('last_role', 'writer'),
        "generated_content": {
            "screenplay": session.get('last_screenplay', ''),
            "analysis": session.get('last_analysis', None),
            "shotlist": session.get('last_shotlist', None),
            "budget_summary": session.get('last_budget_summary', None),
            "line_items": session.get('last_line_items', None),
            "risks": session.get('last_risks', None),
            "visual_palette": session.get('last_visual_palette', None),
            "key_shots": session.get('last_key_shots', None)
        }
    })

@api_bp.route('/status', methods=['GET'])
def status():
    """Check backend and Ollama status"""
    session_active = 'story_context' in session
    return jsonify({
        "status": "online", 
        "session_active": session_active,
    "ollama_configured": bool(current_app.config.get('GROQ_API_KEY')),
        "model": current_app.config.get('GROQ_MODEL')
    })

@api_bp.route('/export', methods=['POST'])
def export_screenplay():
    data = request.get_json()
    
    if not data or 'content' not in data:
        return jsonify({"error": "Missing 'content' field"}), 400
        
    content = data['content']
    export_format = data.get('format', 'pdf').lower()
    
    try:
        if export_format == 'pdf':
            buffer = ExportService.generate_pdf(content)
            mimetype = 'application/pdf'
            filename = 'screenplay.pdf'
        elif export_format == 'docx':
            buffer = ExportService.generate_docx(content)
            mimetype = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            filename = 'screenplay.docx'
        else:
            buffer = ExportService.generate_text(content)
            mimetype = 'text/plain'
            filename = 'screenplay.txt'
            
        return send_file(
            buffer,
            as_attachment=True,
            download_name=filename,
            mimetype=mimetype
        )
    except Exception as e:
        current_app.logger.error(f"Export failed: {str(e)}")
        return jsonify({"error": "Failed to generate export"}), 500
