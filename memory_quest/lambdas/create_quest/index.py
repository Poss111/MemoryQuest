import json
import boto3
import os
import random
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])

def load_quest_configurations():
    """Load quest configurations from the JSON file"""
    try:
        # In a Lambda environment, we'll include the quest configs directly
        # For production, you might want to load from S3 or Parameter Store
        quest_configs = {
            "quests": [
                    {
                        "id": "belle_quest",
                        "title": "2024 Quest",
                        "description": "What did we do in 2024??",
                        "clues": [
                            "First clue: She arrived when our hearts and home felt ready for something big.",
                            "Second clue: Her name belongs to beauty, but she’s more likely to drool than dance.",
                            "Third clue: When she moves, the ground notices. When she leans, we all lean with her."
                        ],
                        "correct_answer": "Belle",
                        "reward": "/pictures/rewards/Belle.jpg",
                        "reward_type": "picture",
                        "difficulty": "easy",
                        "category": "anniversary"
                    },
                    {
                        "id": "big_family_quest",
                        "title": "2022 Quest",
                        "description": "What did we do in 2022?? (Two words)",
                        "clues": [
                            "First clue: It started with two hearts and grew into something that can barely fit in a photo.",
                            "Second clue: There’s never a quiet dinner, just stories overlapping and laughter that fills every corner.",
                            "Third clue: More cousins than we can count."
                        ],
                        "correct_answer": "Big Family",
                        "reward": "/pictures/rewards/BigFamily.jpg",
                        "reward_type": "picture",
                        "difficulty": "medium",
                        "category": "anniversary"
                    },
                    {
                        "id": "brother_quest",
                        "title": "2022 Quest",
                        "description": "What did we do in 2022??",
                        "clues": [
                            "First clue: He can wear a uniform and still act like he’s starring in his own comedy show.",
                            "Second clue: He’s the ‘little’ one who somehow towers in both height and energy.",
                            "Third clue: When he walks in, silence retires. When he laughs, so does your bad mood."
                        ],
                        "correct_answer": "Isaiah",
                        "reward": "/pictures/rewards/Brother.jpg",
                        "reward_type": "picture",
                        "difficulty": "medium",
                        "category": "anniversary"
                    }
            ]
        }
        return quest_configs
    except Exception as e:
        print(f"Error loading quest configurations: {e}")
        return None

def lambda_handler(event, context):
    """
    Create a new quest by randomly selecting from predefined configurations
    """
    try:
        # Load quest configurations
        quest_configs = load_quest_configurations()
        
        if not quest_configs or not quest_configs.get('quests'):
            return {
                'statusCode': 500,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': 'Failed to load quest configurations'
                })
            }
        
        # Randomly select a quest configuration
        available_quests = quest_configs['quests']
        selected_quest = random.choice(available_quests)
        
        # Generate unique quest ID
        quest_id = f"QUEST#{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Create quest item for DynamoDB
        quest_item = {
            'PK': quest_id,
            'SK': 'QUEST',
            'quest_config_id': selected_quest['id'],
            'title': selected_quest['title'],
            'description': selected_quest['description'],
            'clues': selected_quest['clues'],
            'correct_answer': selected_quest['correct_answer'],
            'reward': selected_quest['reward'],
            'reward_type': selected_quest['reward_type'],
            'difficulty': selected_quest['difficulty'],
            'category': selected_quest['category'],
            'created_at': datetime.now().isoformat(),
            'status': 'ACTIVE'
        }
        
        # Save to DynamoDB
        table.put_item(Item=quest_item)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'quest_id': quest_id,
                'quest_config_id': selected_quest['id'],
                'title': selected_quest['title'],
                'description': selected_quest['description'],
                'difficulty': selected_quest['difficulty'],
                'category': selected_quest['category'],
                'message': 'Quest created successfully'
            })
        }
        
    except Exception as e:
        print(f"Error creating quest: {e}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': str(e)
            })
        }
