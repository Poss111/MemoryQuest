import json
import boto3
import os

dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')
table = dynamodb.Table(os.environ['TABLE_NAME'])
bucket_name = os.environ['BUCKET_NAME']

def lambda_handler(event, context):
    """
    Get reward for completing a quest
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
        
        # Check if quest is completed (you can implement more complex completion logic)
        # For now, we'll just return the reward information
        
        reward_info = {
            'quest_id': quest_id,
            'title': quest.get('title', 'Memory Quest'),
            'reward': quest.get('reward', 'Congratulations! You completed the quest!'),
            'reward_type': quest.get('reward_type', 'message'),
            'completed_at': quest.get('completed_at', None)
        }
        
        # If there's a reward file in S3, generate a presigned URL
        reward_file = quest.get('reward_file')
        if reward_file:
            try:
                presigned_url = s3.generate_presigned_url(
                    'get_object',
                    Params={'Bucket': bucket_name, 'Key': reward_file},
                    ExpiresIn=3600  # 1 hour
                )
                reward_info['reward_file_url'] = presigned_url
            except Exception as e:
                print(f"Error generating presigned URL: {e}")
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(reward_info)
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
