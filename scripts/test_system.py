#!/usr/bin/env python3
"""
Test script for Speech AI system
"""
import asyncio
import json
import requests
import time
from datetime import datetime

API_BASE_URL = "http://localhost:8000"

def test_api_health():
    print("Testing API health...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        if response.status_code == 200:
            print("✓ API is healthy")
            return True
        else:
            print("✗ API health check failed")
            return False
    except Exception as e:
        print(f"✗ API connection failed: {e}")
        return False

def test_conversation_flow():
    print("\nTesting conversation flow...")
    
    # Start conversation
    response = requests.post(f"{API_BASE_URL}/conversations/start", 
                           params={"business_type": "lenskart"})
    
    if response.status_code != 200:
        print("✗ Failed to start conversation")
        return False
    
    data = response.json()
    session_id = data["session_id"]
    print(f"✓ Started conversation: {session_id}")
    
    # Send test messages
    test_messages = [
        "Hi, I want to book an appointment",
        "My name is John Doe",
        "My phone number is 123-456-7890",
        "I need an eye checkup",
        "Tomorrow morning would be good"
    ]
    
    for message in test_messages:
        payload = {
            "session_id": session_id,
            "message": message,
            "business_type": "lenskart"
        }
        
        response = requests.post(f"{API_BASE_URL}/conversations/message", 
                               json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Message processed: {message[:30]}...")
            print(f"  Response: {data['response'][:50]}...")
        else:
            print(f"✗ Failed to process message: {message}")
            return False
    
    return True

def test_appointment_booking():
    print("\nTesting direct appointment booking...")
    
    payload = {
        "customer_name": "Test User",
        "customer_phone": "555-0123",
        "service_type": "eye_checkup",
        "appointment_date": "2024-12-15",
        "appointment_time": "10:00",
        "business_type": "lenskart"
    }
    
    response = requests.post(f"{API_BASE_URL}/appointments/book", json=payload)
    
    if response.status_code == 200:
        print("✓ Appointment booking successful")
        return True
    else:
        print(f"✗ Appointment booking failed: {response.text}")
        return False

def test_feedback_submission():
    print("\nTesting feedback submission...")
    
    payload = {
        "rating": 4,
        "feedback_text": "Great service, friendly staff!",
        "category": "service_quality",
        "business_type": "lenskart"
    }
    
    response = requests.post(f"{API_BASE_URL}/feedback", json=payload)
    
    if response.status_code == 200:
        print("✓ Feedback submission successful")
        return True
    else:
        print(f"✗ Feedback submission failed: {response.text}")
        return False

def test_analytics():
    print("\nTesting analytics endpoints...")
    
    # Test feedback analytics
    response = requests.get(f"{API_BASE_URL}/analytics/feedback", 
                          params={"business_type": "lenskart", "days": 30})
    
    if response.status_code == 200:
        print("✓ Feedback analytics working")
    else:
        print("✗ Feedback analytics failed")
    
    # Test agent performance
    response = requests.get(f"{API_BASE_URL}/analytics/agent/ai_agent", 
                          params={"days": 30})
    
    if response.status_code == 200:
        print("✓ Agent performance analytics working")
        return True
    else:
        print("✗ Agent performance analytics failed")
        return False

def main():
    print("Speech AI System Test Suite")
    print("=" * 50)
    
    tests = [
        test_api_health,
        test_conversation_flow,
        test_appointment_booking,
        test_feedback_submission,
        test_analytics
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            failed += 1
        
        time.sleep(1)  # Brief pause between tests
    
    print("\n" + "=" * 50)
    print("Test Results:")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("🎉 All tests passed!")
    else:
        print("⚠️  Some tests failed. Check the output above.")

if __name__ == "__main__":
    main()