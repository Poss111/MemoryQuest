import json
import boto3
import os
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])

def lambda_handler(event, context):
    """
    Submit an answer for a quest
    """
    try:
        # Parse request body
        body = json.loads(event.get('body', '{}'))
        
        quest_id = body.get('quest_id')
        answer = body.get('answer')
        
        if not quest_id or not answer:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': 'quest_id and answer are required'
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
        
        # Check if answer is correct (simple example - you can implement more complex logic)
        correct_answer = quest.get('correct_answer', '')
        is_correct = answer.lower().strip() == correct_answer.lower().strip()
        
        # Save answer attempt
        answer_id = f"ANSWER#{datetime.now().strftime('%Y%m%d%H%M%S')}"
        answer_item = {
            'PK': quest_id,
            'SK': answer_id,
            'answer': answer,
            'is_correct': is_correct,
            'submitted_at': datetime.now().isoformat()
        }
        
        table.put_item(Item=answer_item)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'is_correct': is_correct,
                'message': 'Correct!' if is_correct else 'Incorrect. Try again!',
                'answer_id': answer_id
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
