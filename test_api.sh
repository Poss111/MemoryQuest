#!/bin/bash

# Memory Quest API Test Script (Bash version)
# This script tests the Memory Quest API using curl commands

API_BASE_URL="https://j0poa1ou2g.execute-api.us-east-1.amazonaws.com/prod"

echo "🚀 Starting Memory Quest API Tests (Bash)"
echo "=========================================="

# Test 1: Create Quest
echo "🧩 Testing Create Quest..."
QUEST_RESPONSE=$(curl -s -X POST "$API_BASE_URL/quests" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Bash Test Quest",
    "description": "A test quest created via bash script",
    "clues": [
      "First clue: Look for the pattern",
      "Second clue: Think about sequences",
      "Third clue: Consider the context"
    ],
    "correct_answer": "bash123",
    "reward": "Great job! You completed the bash test quest!",
    "reward_type": "message"
  }')

echo "Response: $QUEST_RESPONSE"

# Extract quest_id from response
QUEST_ID=$(echo $QUEST_RESPONSE | grep -o '"quest_id":"[^"]*"' | cut -d'"' -f4)

if [ -z "$QUEST_ID" ]; then
  echo "❌ Failed to create quest or extract quest_id"
  exit 1
fi

echo "✅ Quest created successfully! Quest ID: $QUEST_ID"

# Test 2: Get First Clue
echo ""
echo "🔍 Testing Get Clue (index: 0)..."
CLUE_RESPONSE=$(curl -s "$API_BASE_URL/clue?quest_id=$QUEST_ID&clue_index=0")
echo "Response: $CLUE_RESPONSE"

# Test 3: Submit Wrong Answer
echo ""
echo "📝 Testing Submit Wrong Answer..."
WRONG_ANSWER_RESPONSE=$(curl -s -X POST "$API_BASE_URL/clue" \
  -H "Content-Type: application/json" \
  -d "{
    \"quest_id\": \"$QUEST_ID\",
    \"answer\": \"wrong_answer\"
  }")
echo "Response: $WRONG_ANSWER_RESPONSE"

# Test 4: Submit Correct Answer
echo ""
echo "📝 Testing Submit Correct Answer..."
CORRECT_ANSWER_RESPONSE=$(curl -s -X POST "$API_BASE_URL/clue" \
  -H "Content-Type: application/json" \
  -d "{
    \"quest_id\": \"$QUEST_ID\",
    \"answer\": \"bash123\"
  }")
echo "Response: $CORRECT_ANSWER_RESPONSE"

# Test 5: Get Reward
echo ""
echo "🎁 Testing Get Reward..."
REWARD_RESPONSE=$(curl -s "$API_BASE_URL/reward?quest_id=$QUEST_ID")
echo "Response: $REWARD_RESPONSE"

echo ""
echo "=========================================="
echo "🎉 All tests completed!"
echo "Quest ID used: $QUEST_ID"
echo "API Base URL: $API_BASE_URL"
