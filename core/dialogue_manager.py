from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum
import json
import logging
from dataclasses import dataclass

from core.nlu import NLUPipeline
from config.config import BUSINESS_CONFIGS, settings

logger = logging.getLogger(__name__)

class ConversationState(Enum):
    GREETING = "greeting"
    INTENT_RECOGNITION = "intent_recognition"
    INFORMATION_GATHERING = "information_gathering"
    TASK_EXECUTION = "task_execution"
    CONFIRMATION = "confirmation"
    CLOSING = "closing"
    ERROR = "error"

@dataclass
class ConversationContext:
    session_id: str
    business_type: str
    state: ConversationState
    current_intent: str
    collected_entities: Dict[str, Any]
    conversation_history: List[Dict[str, Any]]
    user_profile: Dict[str, Any]
    task_progress: Dict[str, Any]
    created_at: datetime
    last_activity: datetime

class DialogueManager:
    def __init__(self):
        self.nlu = NLUPipeline()
        self.active_conversations: Dict[str, ConversationContext] = {}
        self.response_templates = self._load_response_templates()
        
    def _load_response_templates(self) -> Dict[str, Dict[str, List[str]]]:
        return {
            "greeting": {
                "lenskart": [
                    "Hello! Welcome to Lenskart. How can I help you with your eyecare needs today?",
                    "Hi there! I'm your Lenskart assistant. What can I do for you today?",
                    "Good day! How may I assist you with our eyecare services?"
                ],
                "clinic": [
                    "Hello! Welcome to our clinic. How can I help you today?",
                    "Hi! I'm here to assist you with your healthcare needs. What brings you in?",
                    "Good day! How may I help you with your medical concerns?"
                ],
                "auto_service": [
                    "Hello! Welcome to our auto service center. How can I help with your vehicle today?",
                    "Hi there! I'm here to assist with your automotive needs. What's going on with your car?",
                    "Good day! How can I help you with your vehicle service today?"
                ]
            },
            "appointment_booking": {
                "general": [
                    "I'd be happy to help you book an appointment. Could you please tell me your preferred date and time?",
                    "Let me help you schedule that. What date works best for you?",
                    "I can assist with booking. When would you like to come in?"
                ]
            },
            "information_gathering": {
                "name": "Could you please tell me your name?",
                "phone": "What's the best phone number to reach you?",
                "service": "What type of service are you looking for?",
                "date": "What date would work best for you?",
                "time": "What time would be convenient?",
                "symptoms": "Could you describe what symptoms you're experiencing?",
                "vehicle_issue": "Can you tell me what's wrong with your vehicle?"
            },
            "confirmation": {
                "appointment": [
                    "Let me confirm your appointment: {service} on {date} at {time}. Is this correct?",
                    "I have you scheduled for {service} on {date} at {time}. Does this work for you?",
                    "Perfect! Your {service} appointment is set for {date} at {time}. Shall I confirm this?"
                ]
            },
            "task_completion": {
                "appointment_booked": [
                    "Great! Your appointment has been booked successfully. You'll receive a confirmation shortly.",
                    "Perfect! Your appointment is confirmed. We'll see you on {date} at {time}.",
                    "All set! Your {service} appointment is booked for {date} at {time}."
                ],
                "feedback_collected": [
                    "Thank you for your feedback! We really appreciate you taking the time to share your experience.",
                    "Your feedback has been recorded. Thank you for helping us improve our service!",
                    "Thanks for your valuable feedback. We'll make sure to address your concerns."
                ]
            },
            "clarification": [
                "I'm sorry, I didn't quite understand that. Could you please rephrase?",
                "Could you clarify what you meant?",
                "I want to make sure I understand correctly. Could you tell me more?"
            ],
            "error": [
                "I apologize, but I'm having some technical difficulties. Let me try to help you in a different way.",
                "Sorry about that. Let me see what I can do for you.",
                "I'm experiencing some issues. Could you please repeat your request?"
            ],
            "closing": [
                "Is there anything else I can help you with today?",
                "Thank you for calling! Have a great day!",
                "Thanks for choosing our service. Take care!"
            ]
        }
    
    def start_conversation(self, session_id: str, business_type: str = "general") -> str:
        context = ConversationContext(
            session_id=session_id,
            business_type=business_type,
            state=ConversationState.GREETING,
            current_intent="",
            collected_entities={},
            conversation_history=[],
            user_profile={},
            task_progress={},
            created_at=datetime.now(),
            last_activity=datetime.now()
        )
        
        self.active_conversations[session_id] = context
        
        # Generate greeting
        return self._generate_response(context, "greeting")
    
    def process_message(self, session_id: str, message: str) -> Tuple[str, Dict[str, Any]]:
        if session_id not in self.active_conversations:
            # Start new conversation if session doesn't exist
            self.start_conversation(session_id)
        
        context = self.active_conversations[session_id]
        context.last_activity = datetime.now()
        
        # Process message with NLU
        nlu_result = self.nlu.process(message, context.business_type)
        
        # Add to conversation history
        context.conversation_history.append({
            "timestamp": datetime.now(),
            "sender": "user",
            "message": message,
            "nlu_result": nlu_result
        })
        
        # Update context with new information
        self._update_context(context, nlu_result)
        
        # Generate response based on current state and intent
        response = self._generate_response_for_state(context, nlu_result)
        
        # Add bot response to history
        context.conversation_history.append({
            "timestamp": datetime.now(),
            "sender": "bot",
            "message": response,
            "state": context.state.value
        })
        
        # Return response and context info
        return response, {
            "session_id": session_id,
            "state": context.state.value,
            "intent": context.current_intent,
            "entities": context.collected_entities,
            "sentiment": nlu_result.get("sentiment", {})
        }
    
    def _update_context(self, context: ConversationContext, nlu_result: Dict[str, Any]):
        # Update current intent if confidence is high enough
        intent_confidence = nlu_result.get("intent", {}).get("confidence", 0)
        if intent_confidence > 0.7:
            context.current_intent = nlu_result["intent"]["name"]
        
        # Merge entities into collected entities
        entities = nlu_result.get("entities", {})
        for entity_type, entity_values in entities.items():
            if entity_values:
                if entity_type not in context.collected_entities:
                    context.collected_entities[entity_type] = []
                context.collected_entities[entity_type].extend(entity_values)
        
        # Update conversation state based on intent and collected information
        self._update_conversation_state(context)
    
    def _update_conversation_state(self, context: ConversationContext):
        current_intent = context.current_intent
        collected_entities = context.collected_entities
        
        if context.state == ConversationState.GREETING:
            if current_intent and current_intent != "greeting":
                context.state = ConversationState.INTENT_RECOGNITION
        
        elif context.state == ConversationState.INTENT_RECOGNITION:
            if current_intent in ["appointment_booking", "feedback_collection", "service_booking"]:
                context.state = ConversationState.INFORMATION_GATHERING
        
        elif context.state == ConversationState.INFORMATION_GATHERING:
            # Check if we have enough information for the current intent
            if self._has_required_information(context):
                context.state = ConversationState.CONFIRMATION
        
        elif context.state == ConversationState.CONFIRMATION:
            # Move to task execution after confirmation
            context.state = ConversationState.TASK_EXECUTION
        
        elif context.state == ConversationState.TASK_EXECUTION:
            context.state = ConversationState.CLOSING
    
    def _has_required_information(self, context: ConversationContext) -> bool:
        intent = context.current_intent
        entities = context.collected_entities
        
        if intent == "appointment_booking":
            required = ["person_names", "phone_numbers"]
            return all(entities.get(req) for req in required)
        
        elif intent == "feedback_collection":
            # Feedback requires at least some content
            return len(context.conversation_history) > 2
        
        elif intent == "service_booking":
            required = ["person_names", "services"]
            return all(entities.get(req) for req in required)
        
        return True
    
    def _generate_response_for_state(self, context: ConversationContext, nlu_result: Dict[str, Any]) -> str:
        state = context.state
        intent = context.current_intent
        
        if state == ConversationState.GREETING:
            return self._generate_response(context, "greeting")
        
        elif state == ConversationState.INTENT_RECOGNITION:
            return self._handle_intent_recognition(context, nlu_result)
        
        elif state == ConversationState.INFORMATION_GATHERING:
            return self._handle_information_gathering(context)
        
        elif state == ConversationState.CONFIRMATION:
            return self._handle_confirmation(context)
        
        elif state == ConversationState.TASK_EXECUTION:
            return self._handle_task_execution(context)
        
        elif state == ConversationState.CLOSING:
            return self._generate_response(context, "closing")
        
        else:
            return self._generate_response(context, "error")
    
    def _handle_intent_recognition(self, context: ConversationContext, nlu_result: Dict[str, Any]) -> str:
        intent = context.current_intent
        
        if intent == "appointment_booking":
            return "I'd be happy to help you book an appointment. Could you please tell me your name and phone number?"
        
        elif intent == "feedback_collection":
            return "I'd love to hear your feedback! Please tell me about your experience with our service."
        
        elif intent == "service_booking":
            return "I can help you book a service. What type of service do you need, and what's your name?"
        
        elif intent == "complaint_handling":
            return "I'm sorry to hear you're having an issue. Please tell me what happened so I can help resolve it."
        
        else:
            return "I understand you need help. Could you tell me more specifically what you're looking for?"
    
    def _handle_information_gathering(self, context: ConversationContext) -> str:
        entities = context.collected_entities
        missing_info = []
        
        if context.current_intent == "appointment_booking":
            if not entities.get("person_names"):
                missing_info.append("name")
            if not entities.get("phone_numbers"):
                missing_info.append("phone")
            if not entities.get("dates") and not entities.get("times"):
                missing_info.append("date/time preference")
        
        if missing_info:
            if "name" in missing_info:
                return self.response_templates["information_gathering"]["name"]
            elif "phone" in missing_info:
                return self.response_templates["information_gathering"]["phone"]
            elif "date/time preference" in missing_info:
                return "When would you prefer to come in? You can tell me a specific date or just say 'tomorrow' or 'next week'."
        
        return "Thank you for that information. Let me confirm the details with you."
    
    def _handle_confirmation(self, context: ConversationContext) -> str:
        if context.current_intent == "appointment_booking":
            entities = context.collected_entities
            name = entities.get("person_names", [""])[0] if entities.get("person_names") else "there"
            phone = entities.get("phone_numbers", ["your provided number"])[0]
            date = entities.get("dates", ["your preferred date"])[0] if entities.get("dates") else "tomorrow"
            
            return f"Let me confirm: I have an appointment for {name} at {phone} on {date}. Should I book this for you?"
        
        return "Is all this information correct?"
    
    def _handle_task_execution(self, context: ConversationContext) -> str:
        # This would integrate with actual booking/task systems
        if context.current_intent == "appointment_booking":
            # Mark task as completed
            context.task_progress["appointment_booked"] = True
            return "Perfect! Your appointment has been booked successfully. You'll receive a confirmation shortly."
        
        elif context.current_intent == "feedback_collection":
            context.task_progress["feedback_collected"] = True
            return "Thank you for your feedback! We really appreciate you taking the time to share your experience."
        
        return "Your request has been processed successfully."
    
    def _generate_response(self, context: ConversationContext, template_key: str) -> str:
        templates = self.response_templates.get(template_key, {})
        
        if context.business_type in templates:
            business_templates = templates[context.business_type]
            return business_templates[0] if business_templates else "How can I help you?"
        
        # Fallback to general templates
        general_templates = templates.get("general", templates.get("default", ["How can I help you?"]))
        if isinstance(general_templates, list):
            return general_templates[0]
        else:
            return str(general_templates)
    
    def get_conversation_summary(self, session_id: str) -> Dict[str, Any]:
        if session_id not in self.active_conversations:
            return {}
        
        context = self.active_conversations[session_id]
        return {
            "session_id": session_id,
            "business_type": context.business_type,
            "state": context.state.value,
            "current_intent": context.current_intent,
            "collected_entities": context.collected_entities,
            "task_progress": context.task_progress,
            "conversation_length": len(context.conversation_history),
            "duration": (datetime.now() - context.created_at).total_seconds(),
            "last_activity": context.last_activity
        }
    
    def cleanup_inactive_conversations(self, timeout_minutes: int = 30):
        current_time = datetime.now()
        inactive_sessions = []
        
        for session_id, context in self.active_conversations.items():
            if (current_time - context.last_activity).total_seconds() > timeout_minutes * 60:
                inactive_sessions.append(session_id)
        
        for session_id in inactive_sessions:
            del self.active_conversations[session_id]
        
        logger.info(f"Cleaned up {len(inactive_sessions)} inactive conversations")