import spacy
import re
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from sentence_transformers import SentenceTransformer
from textblob import TextBlob
import json
import logging
from config.config import settings, BUSINESS_CONFIGS

logger = logging.getLogger(__name__)

class IntentClassifier:
    def __init__(self):
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.intent_templates = self._load_intent_templates()
        self.business_intents = {}
        self._prepare_business_intents()
    
    def _load_intent_templates(self) -> Dict[str, List[str]]:
        return {
            "appointment_booking": [
                "I want to book an appointment",
                "Can I schedule a visit",
                "I need to make an appointment",
                "Book me a slot",
                "Schedule appointment",
                "I want to come in",
                "Can you arrange a meeting"
            ],
            "feedback_collection": [
                "I want to give feedback",
                "I have a complaint",
                "I'm not satisfied",
                "Great service",
                "Poor experience",
                "Rate my experience",
                "Leave a review"
            ],
            "product_inquiry": [
                "Tell me about products",
                "What services do you offer",
                "Product information",
                "What do you have",
                "Show me options",
                "Available products"
            ],
            "complaint_handling": [
                "I have a problem",
                "Something went wrong",
                "I'm facing an issue",
                "This is not working",
                "I'm unhappy with",
                "Need to complain"
            ],
            "symptom_assessment": [
                "I'm feeling unwell",
                "I have symptoms",
                "Something hurts",
                "I'm experiencing pain",
                "Health problem",
                "Medical issue"
            ],
            "service_booking": [
                "Need car service",
                "Vehicle maintenance",
                "Car repair needed",
                "Service my vehicle",
                "Auto service booking"
            ],
            "greeting": [
                "Hello",
                "Hi there",
                "Good morning",
                "Hey",
                "Greetings"
            ],
            "goodbye": [
                "Goodbye",
                "Thank you",
                "Bye",
                "See you later",
                "End call"
            ]
        }
    
    def _prepare_business_intents(self):
        for business_type, config in BUSINESS_CONFIGS.items():
            business_intents = []
            for intent in config["intents"]:
                if intent in self.intent_templates:
                    business_intents.extend(self.intent_templates[intent])
            self.business_intents[business_type] = self.model.encode(business_intents)
    
    def classify_intent(self, text: str, business_type: str = "general") -> Tuple[str, float]:
        try:
            text_embedding = self.model.encode([text])
            
            # Use business-specific intents if available
            if business_type in self.business_intents:
                intent_embeddings = self.business_intents[business_type]
                available_intents = BUSINESS_CONFIGS[business_type]["intents"]
            else:
                # Use all intents
                all_templates = []
                all_intent_names = []
                for intent, templates in self.intent_templates.items():
                    all_templates.extend(templates)
                    all_intent_names.extend([intent] * len(templates))
                
                intent_embeddings = self.model.encode(all_templates)
                available_intents = list(set(all_intent_names))
            
            # Calculate similarity
            similarities = self.model.similarity(text_embedding, intent_embeddings)[0]
            best_match_idx = similarities.argmax()
            confidence = float(similarities[best_match_idx])
            
            # Map back to intent
            if business_type in self.business_intents:
                templates_per_intent = len(self.intent_templates[available_intents[0]])
                intent_idx = best_match_idx // templates_per_intent
                predicted_intent = available_intents[min(intent_idx, len(available_intents) - 1)]
            else:
                predicted_intent = all_intent_names[best_match_idx]
            
            return predicted_intent, confidence
        except Exception as e:
            logger.error(f"Intent classification failed: {e}")
            return "unknown", 0.0

class EntityExtractor:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy English model not found. Using basic extraction.")
            self.nlp = None
    
    def extract_entities(self, text: str) -> Dict[str, Any]:
        entities = {
            "person_names": [],
            "phone_numbers": [],
            "emails": [],
            "dates": [],
            "times": [],
            "locations": [],
            "organizations": [],
            "services": []
        }
        
        try:
            # Phone number extraction
            phone_pattern = r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b'
            entities["phone_numbers"] = re.findall(phone_pattern, text)
            
            # Email extraction
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            entities["emails"] = re.findall(email_pattern, text)
            
            # Date and time extraction
            entities["dates"] = self._extract_dates(text)
            entities["times"] = self._extract_times(text)
            
            # Use spaCy for named entities if available
            if self.nlp:
                doc = self.nlp(text)
                for ent in doc.ents:
                    if ent.label_ == "PERSON":
                        entities["person_names"].append(ent.text)
                    elif ent.label_ in ["GPE", "LOC"]:
                        entities["locations"].append(ent.text)
                    elif ent.label_ == "ORG":
                        entities["organizations"].append(ent.text)
            
            # Service extraction (business-specific)
            entities["services"] = self._extract_services(text)
            
        except Exception as e:
            logger.error(f"Entity extraction failed: {e}")
        
        return entities
    
    def _extract_dates(self, text: str) -> List[str]:
        date_patterns = [
            r'\b(?:today|tomorrow|yesterday)\b',
            r'\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            r'\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}\b'
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)
        
        return dates
    
    def _extract_times(self, text: str) -> List[str]:
        time_patterns = [
            r'\b\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)\b',
            r'\b\d{1,2}\s*(?:AM|PM|am|pm)\b',
            r'\b(?:morning|afternoon|evening|night)\b'
        ]
        
        times = []
        for pattern in time_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            times.extend(matches)
        
        return times
    
    def _extract_services(self, text: str) -> List[str]:
        service_keywords = {
            "eye_checkup", "frame_selection", "lens_fitting", "repair_service",
            "consultation", "diagnosis", "treatment", "follow_up",
            "oil_change", "brake_service", "engine_diagnosis", "tire_service"
        }
        
        found_services = []
        text_lower = text.lower()
        for service in service_keywords:
            if service.replace("_", " ") in text_lower:
                found_services.append(service)
        
        return found_services

class SentimentAnalyzer:
    def __init__(self):
        pass
    
    def analyze_sentiment(self, text: str) -> Tuple[str, float]:
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                sentiment = "positive"
            elif polarity < -0.1:
                sentiment = "negative"
            else:
                sentiment = "neutral"
            
            confidence = abs(polarity)
            return sentiment, confidence
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return "neutral", 0.0

class NLUPipeline:
    def __init__(self):
        self.intent_classifier = IntentClassifier()
        self.entity_extractor = EntityExtractor()
        self.sentiment_analyzer = SentimentAnalyzer()
    
    def process(self, text: str, business_type: str = "general") -> Dict[str, Any]:
        try:
            # Clean and preprocess text
            cleaned_text = self._clean_text(text)
            
            # Run all NLU components
            intent, intent_confidence = self.intent_classifier.classify_intent(cleaned_text, business_type)
            entities = self.entity_extractor.extract_entities(cleaned_text)
            sentiment, sentiment_confidence = self.sentiment_analyzer.analyze_sentiment(cleaned_text)
            
            return {
                "text": text,
                "cleaned_text": cleaned_text,
                "intent": {
                    "name": intent,
                    "confidence": intent_confidence
                },
                "entities": entities,
                "sentiment": {
                    "label": sentiment,
                    "confidence": sentiment_confidence
                },
                "business_type": business_type
            }
        except Exception as e:
            logger.error(f"NLU processing failed: {e}")
            return {
                "text": text,
                "intent": {"name": "unknown", "confidence": 0.0},
                "entities": {},
                "sentiment": {"label": "neutral", "confidence": 0.0},
                "business_type": business_type
            }
    
    def _clean_text(self, text: str) -> str:
        # Remove extra whitespace, normalize case, etc.
        text = re.sub(r'\s+', ' ', text).strip()
        return text