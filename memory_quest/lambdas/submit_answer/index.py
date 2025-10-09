import json
import boto3
import os
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])

def lambda_handler(event, context):
    """
    Submit an answer for a quest and track attempts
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
        
        # Check if answer is correct
        correct_answer = quest.get('correct_answer', '')
        is_correct = answer.lower().strip() == correct_answer.lower().strip()
        
        # Generate answer attempt ID
        answer_id = f"ANSWER#{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        # Save answer attempt
        answer_item = {
            'PK': quest_id,
            'SK': answer_id,
            'answer': answer,
            'is_correct': is_correct,
            'submitted_at': datetime.now().isoformat(),
            'attempt_number': 1  # We'll calculate this properly
        }
        
        # Get existing attempts for this quest to calculate attempt number
        attempts_response = table.query(
            KeyConditionExpression='PK = :pk AND begins_with(SK, :sk_prefix)',
            ExpressionAttributeValues={
                ':pk': quest_id,
                ':sk_prefix': 'ANSWER#'
            }
        )
        
        attempt_number = len(attempts_response['Items']) + 1
        answer_item['attempt_number'] = attempt_number
        
        table.put_item(Item=answer_item)
        
        # If correct, save completed quest
        if is_correct:
            # Get all attempts for this quest
            all_attempts = table.query(
                KeyConditionExpression='PK = :pk AND begins_with(SK, :sk_prefix)',
                ExpressionAttributeValues={
                    ':pk': quest_id,
                    ':sk_prefix': 'ANSWER#'
                }
            )
            
            # Extract guesses from attempts
            guesses = [attempt['answer'] for attempt in all_attempts['Items']]
            
            # Save completed quest
            completed_quest_item = {
                'PK': quest_id,
                'SK': 'COMPLETED',
                'quest_config_id': quest.get('quest_config_id', ''),
                'title': quest.get('title', ''),
                'description': quest.get('description', ''),
                'clues': quest.get('clues', []),
                'correct_answer': quest.get('correct_answer', ''),
                'reward': quest.get('reward', ''),
                'reward_type': quest.get('reward_type', 'message'),
                'difficulty': quest.get('difficulty', 'medium'),
                'category': quest.get('category', 'general'),
                'total_attempts': attempt_number,
                'guesses': guesses,
                'completed_at': datetime.now().isoformat(),
                'status': 'COMPLETED'
            }
            
            table.put_item(Item=completed_quest_item)
            
            # Update quest status
            table.update_item(
                Key={
                    'PK': quest_id,
                    'SK': 'QUEST'
                },
                UpdateExpression='SET #status = :status, completed_at = :completed_at',
                ExpressionAttributeNames={
                    '#status': 'status'
                },
                ExpressionAttributeValues={
                    ':status': 'COMPLETED',
                    ':completed_at': datetime.now().isoformat()
                }
            )
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'is_correct': is_correct,
                'message': 'Correct!' if is_correct else 'Incorrect. Try again!',
                'answer_id': answer_id,
                'attempt_number': attempt_number,
                'total_attempts': attempt_number if is_correct else None
            })
        }
        
    except Exception as e:
        print(f"Error submitting answer: {e}")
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
