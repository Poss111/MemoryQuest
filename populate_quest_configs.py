#!/usr/bin/env python3
"""
DynamoDB Quest Configuration Populator
This script populates DynamoDB with quest configurations for the MemoryQuest anniversary app.
"""

import json
import boto3
import os
from datetime import datetime
from botocore.exceptions import ClientError

def load_quest_configurations():
    """Load quest configurations from JSON file"""
    try:
        with open('quest_configurations.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("Error: quest_configurations.json not found")
        return None
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        return None

def populate_quest_configurations(table_name, region='us-east-1'):
    """Populate DynamoDB with quest configurations"""
    
    # Initialize DynamoDB
    dynamodb = boto3.resource('dynamodb', region_name=region)
    table = dynamodb.Table(table_name)
    
    # Load quest configurations
    quest_configs = load_quest_configurations()
    if not quest_configs:
        return False
    
    print(f"Populating DynamoDB table '{table_name}' with quest configurations...")
    
    try:
        # Add metadata
        metadata_item = {
            'PK': 'CONFIG#METADATA',
            'SK': 'METADATA',
            'version': quest_configs['metadata']['version'],
            'created_for': quest_configs['metadata']['created_for'],
            'total_quests': quest_configs['metadata']['total_quests'],
            'categories': quest_configs['metadata']['categories'],
            'difficulties': quest_configs['metadata']['difficulties'],
            'last_updated': quest_configs['metadata']['last_updated'],
            'populated_at': datetime.now().isoformat()
        }
        
        table.put_item(Item=metadata_item)
        print("✓ Metadata added successfully")
        
        # Add each quest configuration
        for quest in quest_configs['quests']:
            quest_item = {
                'PK': f"CONFIG#{quest['id']}",
                'SK': 'CONFIG',
                'quest_id': quest['id'],
                'title': quest['title'],
                'description': quest['description'],
                'clues': quest['clues'],
                'correct_answer': quest['correct_answer'],
                'reward': quest['reward'],
                'reward_type': quest['reward_type'],
                'difficulty': quest['difficulty'],
                'category': quest['category'],
                'created_at': datetime.now().isoformat(),
                'status': 'AVAILABLE'
            }
            
            table.put_item(Item=quest_item)
            print(f"✓ Quest configuration '{quest['id']}' added successfully")
            print(f"   Reward type: {quest['reward_type']}")
            if quest['reward_type'] == 'picture':
                print(f"   Picture path: {quest['reward']}")
        
        print(f"\n🎉 Successfully populated {len(quest_configs['quests'])} quest configurations!")
        print(f"📊 Categories: {', '.join(quest_configs['metadata']['categories'])}")
        print(f"🎯 Difficulties: {', '.join(quest_configs['metadata']['difficulties'])}")
        
        return True
        
    except ClientError as e:
        print(f"❌ Error populating DynamoDB: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def list_quest_configurations(table_name, region='us-east-1'):
    """List all quest configurations in DynamoDB"""
    
    dynamodb = boto3.resource('dynamodb', region_name=region)
    table = dynamodb.Table(table_name)
    
    try:
        # Query for all quest configurations
        response = table.query(
            KeyConditionExpression='PK = :pk',
            ExpressionAttributeValues={
                ':pk': 'CONFIG#'
            }
        )
        
        print(f"\n📋 Quest Configurations in DynamoDB table '{table_name}':")
        print("=" * 60)
        
        for item in response['Items']:
            if item['SK'] == 'CONFIG':
                print(f"\n🎯 Quest ID: {item['quest_id']}")
                print(f"   Title: {item['title']}")
                print(f"   Category: {item['category']}")
                print(f"   Difficulty: {item['difficulty']}")
                print(f"   Clues: {len(item['clues'])}")
                print(f"   Answer: {item['correct_answer']}")
        
        print(f"\n📊 Total configurations: {len([item for item in response['Items'] if item['SK'] == 'CONFIG'])}")
        
    except ClientError as e:
        print(f"❌ Error listing configurations: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def main():
    """Main function"""
    print("💕 MemoryQuest DynamoDB Quest Configuration Populator 💕")
    print("=" * 60)
    
    # Get table name from environment or prompt user
    table_name = os.environ.get('TABLE_NAME')
    if not table_name:
        table_name = input("Enter DynamoDB table name: ").strip()
    
    if not table_name:
        print("❌ Table name is required")
        return
    
    region = os.environ.get('AWS_REGION', 'us-east-1')
    
    print(f"Table: {table_name}")
    print(f"Region: {region}")
    print()
    
    # Populate quest configurations
    success = populate_quest_configurations(table_name, region)
    
    if success:
        # List configurations to verify
        list_quest_configurations(table_name, region)
        
        print("\n🎉 Quest configuration population completed successfully!")
        print("\n💡 Next steps:")
        print("   1. Deploy your Lambda functions")
        print("   2. Test the create_quest endpoint")
        print("   3. Enjoy your anniversary quest with Kerissa! 💛")
    else:
        print("\n❌ Quest configuration population failed!")

if __name__ == "__main__":
    main()
