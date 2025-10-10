import json
import boto3
import os

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])

def lambda_handler(event, context):
    """
    Get a clue for a quest
    """
    try:
        # Get quest_id from query parameters
        quest_id = event.get('queryStringParameters', {}).get('quest_id')
        
        if not quest_id:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': 'quest_id parameter is required'
                })
            }
        
        # Get quest from DynamoDB
        response = table.get_item(
            Key={
                'PK': quest_id,
                'SK': 'QUEST'
            }
        )
        
        if 'Item' not in response:
            return {
                'statusCode': 404,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': 'Quest not found'
                })
            }
        
        quest = response['Item']
        clues = quest.get('clues', [])
        
        # Get current clue index from query parameters
        clue_index = int(event.get('queryStringParameters', {}).get('clue_index', 0))
        
        # If requesting first clue (index 0), return all clues for better performance
        if clue_index == 0:
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'clue': clues[0] if clues else None,
                    'clue_index': 0,
                    'total_clues': len(clues),
                    'all_clues': clues,
                    'description': quest.get('description', ''),
                    'title': quest.get('title', ''),
                    'correct_answer': quest.get('correct_answer', ''),
                    'reward': quest.get('reward', ''),
                    'reward_type': quest.get('reward_type', 'message')
                })
            }
        
        if clue_index >= len(clues):
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'message': 'No more clues available',
                    'clue': None,
                    'clue_index': clue_index,
                    'total_clues': len(clues)
                })
            }
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'clue': clues[clue_index],
                'clue_index': clue_index,
                'total_clues': len(clues),
                'description': quest.get('description', ''),
                'title': quest.get('title', '')
            })
        }
        
    except Exception as e:
        print(f"Error getting clue: {e}")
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
