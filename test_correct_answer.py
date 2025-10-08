#!/usr/bin/env python3
"""
Test script to verify correct_answer functionality in create_quest lambda
"""

import requests
import json

API_BASE_URL = "https://j0poa1ou2g.execute-api.us-east-1.amazonaws.com/prod"

def test_correct_answer_functionality():
    """Test that correct_answer is properly stored and validated"""
    print("🧪 Testing correct_answer functionality...")
    
    # Test data with correct_answer
    quest_data = {
        "title": "Test Correct Answer Quest",
        "description": "Testing correct answer storage and validation",
        "clues": [
            "First clue: Think about what you're testing",
            "Second clue: Consider the functionality",
            "Third clue: What is the expected result?"
        ],
        "correct_answer": "testing123",
        "reward": "Great job! You tested the correct answer functionality!",
        "reward_type": "message"
    }
    
    try:
        # Step 1: Create quest with correct_answer
        print("📝 Creating quest with correct_answer...")
        create_response = requests.post(
            f"{API_BASE_URL}/quests",
            headers={"Content-Type": "application/json"},
            json=quest_data
        )
        
        print(f"Create Status: {create_response.status_code}")
        if create_response.status_code != 200:
            print(f"❌ Failed to create quest: {create_response.text}")
            return False
            
        quest_id = create_response.json().get('quest_id')
        print(f"✅ Quest created: {quest_id}")
        
        # Step 2: Test wrong answer
        print("\n❌ Testing wrong answer...")
        wrong_answer_response = requests.post(
            f"{API_BASE_URL}/clue",
            headers={"Content-Type": "application/json"},
            json={
                "quest_id": quest_id,
                "answer": "wrong_answer"
            }
        )
        
        print(f"Wrong Answer Status: {wrong_answer_response.status_code}")
        wrong_result = wrong_answer_response.json()
        print(f"Wrong Answer Result: {wrong_result}")
        
        if not wrong_result.get('is_correct', True):  # Should be False
            print("✅ Wrong answer correctly rejected")
        else:
            print("❌ Wrong answer incorrectly accepted")
            return False
        
        # Step 3: Test correct answer
        print("\n✅ Testing correct answer...")
        correct_answer_response = requests.post(
            f"{API_BASE_URL}/clue",
            headers={"Content-Type": "application/json"},
            json={
                "quest_id": quest_id,
                "answer": "testing123"
            }
        )
        
        print(f"Correct Answer Status: {correct_answer_response.status_code}")
        correct_result = correct_answer_response.json()
        print(f"Correct Answer Result: {correct_result}")
        
        if correct_result.get('is_correct', False):  # Should be True
            print("✅ Correct answer correctly accepted")
        else:
            print("❌ Correct answer incorrectly rejected")
            return False
        
        # Step 4: Test case insensitive matching
        print("\n🔤 Testing case insensitive matching...")
        case_response = requests.post(
            f"{API_BASE_URL}/clue",
            headers={"Content-Type": "application/json"},
            json={
                "quest_id": quest_id,
                "answer": "TESTING123"
            }
        )
        
        print(f"Case Test Status: {case_response.status_code}")
        case_result = case_response.json()
        print(f"Case Test Result: {case_result}")
        
        if case_result.get('is_correct', False):  # Should be True
            print("✅ Case insensitive matching works")
        else:
            print("❌ Case insensitive matching failed")
            return False
        
        print("\n🎉 All correct_answer tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    test_correct_answer_functionality()
