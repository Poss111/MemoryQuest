import json
import boto3
import os
from datetime import datetime
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])

def convert_decimals(obj):
    """Convert Decimal objects to int/float for JSON serialization"""
    if isinstance(obj, Decimal):
        return int(obj) if obj % 1 == 0 else float(obj)
    elif isinstance(obj, dict):
        return {k: convert_decimals(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_decimals(item) for item in obj]
    return obj

def lambda_handler(event, context):
    """
    Retrieve completed quests for the user
    """
    try:
        # Query for all completed quests
        response = table.scan(
            FilterExpression='SK = :sk',
            ExpressionAttributeValues={
                ':sk': 'COMPLETED'
            }
        )
        
        completed_quests = []
        
        for item in response['Items']:
            completed_quest = {
                'quest_id': item['PK'],
                'quest_config_id': item.get('quest_config_id', ''),
                'title': item.get('title', ''),
                'description': item.get('description', ''),
                'clues': item.get('clues', []),
                'correct_answer': item.get('correct_answer', ''),
                'reward': item.get('reward', ''),
                'reward_type': item.get('reward_type', 'message'),
                'difficulty': item.get('difficulty', 'medium'),
                'category': item.get('category', 'general'),
                'total_attempts': item.get('total_attempts', 0),
                'guesses': item.get('guesses', []),
                'completed_at': item.get('completed_at', ''),
                'status': item.get('status', 'COMPLETED')
            }
            # Convert Decimal objects to regular numbers
            completed_quest = convert_decimals(completed_quest)
            completed_quests.append(completed_quest)
        
        # Sort by completion date (most recent first)
        completed_quests.sort(key=lambda x: x['completed_at'], reverse=True)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'completed_quests': completed_quests,
                'total_count': len(completed_quests)
            })
        }
        
    except Exception as e:
        print(f"Error retrieving completed quests: {e}")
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
