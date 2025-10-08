import json
import boto3
import os
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])

def lambda_handler(event, context):
    """
    Create a new quest
    """
    try:
        # Parse request body
        body = json.loads(event.get('body', '{}'))
        
        # Generate quest ID
        quest_id = f"QUEST#{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Create quest item
        quest_item = {
            'PK': quest_id,
            'SK': 'QUEST',
            'title': body.get('title', 'Memory Quest'),
            'description': body.get('description', 'A memory-based quest'),
            'clues': body.get('clues', []),
            'correct_answer': body.get('correct_answer', ''),
            'reward': body.get('reward', ''),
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
                'message': 'Quest created successfully'
            })
        }
        
    except Exception as e:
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
