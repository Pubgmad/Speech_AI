from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import asyncio
import json
import logging
import uuid
from datetime import datetime
from io import BytesIO

from config.config import settings
from core.database import create_tables, get_db
from core.speech_processing import SpeechPipeline
from core.dialogue_manager import DialogueManager
from modules.task_modules import TaskOrchestrator
from api.websocket_manager import WebSocketManager

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Speech AI API",
    description="Conversational AI for customer service automation with React frontend",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount React frontend static files
try:
    app.mount("/static", StaticFiles(directory="frontend/build/static"), name="static")
except Exception:
    logger.info("Frontend build not found - development mode")

# Initialize core components
speech_pipeline = SpeechPipeline()
dialogue_manager = DialogueManager()
task_orchestrator = TaskOrchestrator()
websocket_manager = WebSocketManager()

# Request/Response Models
class TextMessage(BaseModel):
    session_id: str
    message: str
    business_type: Optional[str] = "general"

class AudioMessage(BaseModel):
    session_id: str
    business_type: Optional[str] = "general"

class ConversationResponse(BaseModel):
    session_id: str
    response: str
    audio_response: Optional[str] = None  # Base64 encoded audio
    context: Dict[str, Any]
    timestamp: datetime

class AppointmentRequest(BaseModel):
    customer_name: str
    customer_phone: str
    service_type: str
    appointment_date: str
    appointment_time: str
    business_type: Optional[str] = "general"

class FeedbackRequest(BaseModel):
    rating: int
    feedback_text: str
    category: str
    business_type: Optional[str] = "general"

class SystemStatus(BaseModel):
    status: str
    cuda_available: bool
    cuda_device: Optional[str]
    ollama_status: bool
    ollama_model: Optional[str]
    components: Dict[str, str]

# API Routes
@app.on_event("startup")
async def startup_event():
    create_tables()
    logger.info("Speech AI API started successfully")

@app.get("/")
async def root():
    """Serve React frontend"""
    try:
        return FileResponse("frontend/build/index.html")
    except Exception:
        return {
            "message": "Speech AI API is running",
            "version": "2.0.0",
            "status": "healthy",
            "note": "React frontend not built - run 'npm run build' in frontend directory"
        }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "components": {
            "speech_pipeline": "ready",
            "dialogue_manager": "ready",
            "task_orchestrator": "ready"
        }
    }

@app.get("/api/system/status")
async def get_system_status():
    """Get comprehensive system status for React frontend"""
    import torch
    import requests
    
    # Check CUDA availability
    cuda_available = torch.cuda.is_available()
    cuda_device = torch.cuda.get_device_name(0) if cuda_available else None
    
    # Check Ollama status
    ollama_status = False
    ollama_model = None
    try:
        response = requests.get("http://localhost:11434/api/version", timeout=3)
        if response.status_code == 200:
            model_response = requests.post("http://localhost:11434/api/show", 
                                         json={"name": "llama3.2:3b"}, timeout=3)
            if model_response.status_code == 200:
                ollama_status = True
                ollama_model = "llama3.2:3b"
    except:
        pass
    
    return SystemStatus(
        status="healthy" if ollama_status else "degraded",
        cuda_available=cuda_available,
        cuda_device=cuda_device,
        ollama_status=ollama_status,
        ollama_model=ollama_model,
        components={
            "speech_pipeline": "ready",
            "dialogue_manager": "ready", 
            "task_orchestrator": "ready",
            "websocket": "ready"
        }
    )

@app.post("/conversations/start")
async def start_conversation(business_type: str = "general"):
    try:
        session_id = str(uuid.uuid4())
        greeting = dialogue_manager.start_conversation(session_id, business_type)
        
        # Generate audio response
        audio_response = speech_pipeline.generate_audio_response(greeting)
        
        return ConversationResponse(
            session_id=session_id,
            response=greeting,
            audio_response=audio_response.hex() if audio_response else None,
            context={
                "session_id": session_id,
                "business_type": business_type,
                "state": "greeting"
            },
            timestamp=datetime.now()
        )
    except Exception as e:
        logger.error(f"Failed to start conversation: {e}")
        raise HTTPException(status_code=500, detail="Failed to start conversation")

@app.post("/conversations/message")
async def process_text_message(message: TextMessage):
    try:
        response, context = dialogue_manager.process_message(
            message.session_id, 
            message.message
        )
        
        # Generate audio response
        audio_response = speech_pipeline.generate_audio_response(response)
        
        # Execute tasks if needed
        if context.get("state") == "task_execution":
            await _execute_conversation_tasks(message.session_id, context)
        
        return ConversationResponse(
            session_id=message.session_id,
            response=response,
            audio_response=audio_response.hex() if audio_response else None,
            context=context,
            timestamp=datetime.now()
        )
    except Exception as e:
        logger.error(f"Failed to process message: {e}")
        raise HTTPException(status_code=500, detail="Failed to process message")

@app.post("/conversations/audio")
async def process_audio_message(
    session_id: str,
    business_type: str = "general",
    audio: UploadFile = File(...)
):
    try:
        # Read and process audio
        audio_data = await audio.read()
        text, confidence = speech_pipeline.process_audio_input(audio_data)
        
        if confidence < 0.3:
            return ConversationResponse(
                session_id=session_id,
                response="I'm sorry, I couldn't understand that clearly. Could you please repeat?",
                audio_response=None,
                context={"session_id": session_id, "error": "low_confidence"},
                timestamp=datetime.now()
            )
        
        # Process the transcribed text
        response, context = dialogue_manager.process_message(session_id, text)
        
        # Generate audio response
        audio_response = speech_pipeline.generate_audio_response(response)
        
        # Execute tasks if needed
        if context.get("state") == "task_execution":
            await _execute_conversation_tasks(session_id, context)
        
        return ConversationResponse(
            session_id=session_id,
            response=response,
            audio_response=audio_response.hex() if audio_response else None,
            context={**context, "transcribed_text": text, "confidence": confidence},
            timestamp=datetime.now()
        )
    except Exception as e:
        logger.error(f"Failed to process audio: {e}")
        raise HTTPException(status_code=500, detail="Failed to process audio")

@app.get("/conversations/{session_id}")
async def get_conversation(session_id: str):
    try:
        summary = dialogue_manager.get_conversation_summary(session_id)
        if not summary:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return summary
    except Exception as e:
        logger.error(f"Failed to get conversation: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve conversation")

@app.post("/appointments/book")
async def book_appointment(request: AppointmentRequest):
    try:
        result = task_orchestrator.appointment_booking.book_appointment(
            customer_name=request.customer_name,
            customer_phone=request.customer_phone,
            service_type=request.service_type,
            appointment_date=request.appointment_date,
            appointment_time=request.appointment_time,
            conversation_id=0,  # Direct API booking
            business_type=request.business_type
        )
        
        if result.success:
            return {"success": True, "message": result.message, "data": result.data}
        else:
            raise HTTPException(status_code=400, detail=result.message)
    except Exception as e:
        logger.error(f"Failed to book appointment: {e}")
        raise HTTPException(status_code=500, detail="Failed to book appointment")

@app.get("/appointments/available")
async def get_available_slots(date: str, business_type: str = "general"):
    try:
        slots = task_orchestrator.appointment_booking.get_available_slots(date, business_type)
        return {"date": date, "available_slots": slots}
    except Exception as e:
        logger.error(f"Failed to get available slots: {e}")
        raise HTTPException(status_code=500, detail="Failed to get available slots")

@app.post("/feedback")
async def submit_feedback(request: FeedbackRequest):
    try:
        result = task_orchestrator.feedback_collection.collect_feedback(
            rating=request.rating,
            feedback_text=request.feedback_text,
            category=request.category,
            conversation_id=0,  # Direct API feedback
            sentiment="neutral"  # Would be analyzed in real implementation
        )
        
        if result.success:
            return {"success": True, "message": result.message, "data": result.data}
        else:
            raise HTTPException(status_code=400, detail=result.message)
    except Exception as e:
        logger.error(f"Failed to submit feedback: {e}")
        raise HTTPException(status_code=500, detail="Failed to submit feedback")

@app.get("/analytics/feedback")
async def get_feedback_analytics(business_type: str = "general", days: int = 30):
    try:
        analytics = task_orchestrator.feedback_collection.analyze_sentiment_trend(
            business_type, days
        )
        return analytics
    except Exception as e:
        logger.error(f"Failed to get feedback analytics: {e}")
        raise HTTPException(status_code=500, detail="Failed to get analytics")

@app.get("/analytics/agent/{agent_id}")
async def get_agent_performance(agent_id: str, days: int = 30):
    try:
        report = task_orchestrator.call_evaluation.get_agent_performance_report(
            agent_id, days
        )
        return report
    except Exception as e:
        logger.error(f"Failed to get agent performance: {e}")
        raise HTTPException(status_code=500, detail="Failed to get agent performance")

# WebSocket endpoint for real-time conversation
@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await websocket_manager.connect(websocket, session_id)
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            if message_data["type"] == "text":
                response, context = dialogue_manager.process_message(
                    session_id, message_data["message"]
                )
                
                await websocket_manager.send_personal_message(
                    json.dumps({
                        "type": "text_response",
                        "response": response,
                        "context": context,
                        "timestamp": datetime.now().isoformat()
                    }),
                    session_id
                )
            
            elif message_data["type"] == "audio":
                # Handle audio data (base64 decoded)
                import base64
                audio_data = base64.b64decode(message_data["audio"])
                text, confidence = speech_pipeline.process_audio_input(audio_data)
                
                if confidence > 0.3:
                    response, context = dialogue_manager.process_message(session_id, text)
                    audio_response = speech_pipeline.generate_audio_response(response)
                    
                    await websocket_manager.send_personal_message(
                        json.dumps({
                            "type": "audio_response",
                            "response": response,
                            "audio": base64.b64encode(audio_response).decode() if audio_response else None,
                            "transcribed_text": text,
                            "confidence": confidence,
                            "context": context,
                            "timestamp": datetime.now().isoformat()
                        }),
                        session_id
                    )
    
    except WebSocketDisconnect:
        websocket_manager.disconnect(session_id)

# Helper functions
async def _execute_conversation_tasks(session_id: str, context: Dict[str, Any]):
    intent = context.get("intent")
    entities = context.get("entities", {})
    
    try:
        if intent == "appointment_booking" and entities.get("person_names") and entities.get("phone_numbers"):
            task_data = {
                "customer_name": entities["person_names"][0],
                "customer_phone": entities["phone_numbers"][0],
                "service_type": entities.get("services", ["general"])[0],
                "appointment_date": entities.get("dates", [datetime.now().strftime("%Y-%m-%d")])[0],
                "appointment_time": entities.get("times", ["10:00"])[0],
                "conversation_id": hash(session_id) % 1000000,  # Simple ID generation
                "business_type": "general"
            }
            
            result = task_orchestrator.execute_task("appointment_booking", task_data)
            logger.info(f"Task execution result: {result}")
    
    except Exception as e:
        logger.error(f"Task execution failed: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        workers=settings.API_WORKERS,
        log_level=settings.LOG_LEVEL.lower()
    )