#!/usr/bin/env python3
"""
Memory Quest API Test Script

This script tests all endpoints of the Memory Quest API:
- Create Quest
- Get Clue
- Submit Answer
- Get Reward
"""

import requests
import json
import time
from datetime import datetime

# API Configuration
API_BASE_URL = "https://j0poa1ou2g.execute-api.us-east-1.amazonaws.com/prod"
HEADERS = {
    "Content-Type": "application/json"
}

def test_create_quest():
    """Test creating a new quest"""
    print("🧩 Testing Create Quest...")
    
    quest_data = {
        "title": "Test Memory Quest",
        "description": "A test quest to verify API functionality",
        "clues": [
            "This is the first clue - look for patterns",
            "This is the second clue - think about sequences",
            "This is the third clue - consider the context"
        ],
        "correct_answer": "test123",
        "reward": "Congratulations! You've completed the test quest!",
        "reward_type": "message"
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/quests",
            headers=HEADERS,
            json=quest_data
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            quest_id = response.json().get('quest_id')
            print(f"✅ Quest created successfully! Quest ID: {quest_id}")
            return quest_id
        else:
            print(f"❌ Failed to create quest (Status: {response.status_code})")
            print(f"Error body: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error creating quest: {e}")
        return None

def test_get_clue(quest_id, clue_index=0):
    """Test getting a clue"""
    print(f"\n🔍 Testing Get Clue (index: {clue_index})...")
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/clue",
            params={
                "quest_id": quest_id,
                "clue_index": clue_index
            }
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('clue'):
                print(f"✅ Clue retrieved successfully: {data['clue']}")
                return data
            else:
                print(f"ℹ️ No more clues available")
                return data
        else:
            print(f"❌ Failed to get clue (Status: {response.status_code})")
            print(f"Error body: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error getting clue: {e}")
        return None

def test_submit_answer(quest_id, answer):
    """Test submitting an answer"""
    print(f"\n📝 Testing Submit Answer: '{answer}'...")
    
    answer_data = {
        "quest_id": quest_id,
        "answer": answer
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/clue",
            headers=HEADERS,
            json=answer_data
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('is_correct'):
                print(f"✅ Answer is correct!")
            else:
                print(f"❌ Answer is incorrect: {data.get('message')}")
            return data
        else:
            print(f"❌ Failed to submit answer (Status: {response.status_code})")
            print(f"Error body: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error submitting answer: {e}")
        return None

def test_get_reward(quest_id):
    """Test getting reward"""
    print(f"\n🎁 Testing Get Reward...")
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/reward",
            params={"quest_id": quest_id}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Reward retrieved successfully: {data.get('reward')}")
            return data
        else:
            print(f"❌ Failed to get reward (Status: {response.status_code})")
            print(f"Error body: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error getting reward: {e}")
        return None

def test_api_health():
    """Test API health by making a simple request"""
    print("🏥 Testing API Health...")
    
    try:
        # Try to get a clue without parameters to test API connectivity
        response = requests.get(f"{API_BASE_URL}/clue?quest_id=1")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code in [200, 400]:  # 400 is expected without quest_id
            print("✅ API is responding")
            if response.status_code == 400:
                print(f"Response body: {response.text}")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            print(f"Error body: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ API health check error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting Memory Quest API Tests")
    print("=" * 50)
    
    # Test API health first
    if not test_api_health():
        print("❌ API health check failed. Exiting.")
        return
    
    # Test 1: Create Quest
    quest_id = test_create_quest()
    if not quest_id:
        print("❌ Cannot continue without a quest ID")
        return
    
    # Test 2: Get Clues
    print("\n" + "=" * 50)
    print("Testing all clues...")
    
    for i in range(3):  # Test first 3 clues
        clue_data = test_get_clue(quest_id, i)
        if not clue_data or not clue_data.get('clue'):
            break
        time.sleep(1)  # Small delay between requests
    
    # Test 3: Submit Wrong Answer
    print("\n" + "=" * 50)
    print("Testing wrong answer...")
    test_submit_answer(quest_id, "wrong_answer")
    
    # Test 4: Submit Correct Answer
    print("\n" + "=" * 50)
    print("Testing correct answer...")
    test_submit_answer(quest_id, "test123")
    
    # Test 5: Get Reward
    print("\n" + "=" * 50)
    print("Testing reward retrieval...")
    test_get_reward(quest_id)
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")
    print(f"Quest ID used: {quest_id}")
    print(f"API Base URL: {API_BASE_URL}")

if __name__ == "__main__":
    main()
