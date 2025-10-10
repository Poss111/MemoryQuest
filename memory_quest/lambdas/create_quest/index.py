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
                    "title": "2021 Quest",
                    "description": "What did we do in 2021??",
                    "clues": [
                        "First clue: He can wear a uniform and still act like he’s starring in his own comedy show.",
                        "Second clue: He’s the ‘little’ one who somehow towers in both height and energy.",
                        "Third clue: When he walks in, silence retires. When he laughs, so does your bad mood."
                    ],
                    "correct_answer": "Isiah",
                    "reward": "/pictures/rewards/Brother.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "cats_quest",
                    "title": "2021 Quest",
                    "description": "What did we do in 2021??",
                    "clues": [
                        "First clue: They arrived small and soft, pretending to be angels in fur.",
                        "Second clue: Masters of cuddles by day, agents of destruction by night.",
                        "Third clue: We loved them, bled for them, and finally set them free"
                    ],
                    "correct_answer": "Cats",
                    "reward": "/pictures/rewards/Cats.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "colorado_quest",
                    "title": "2022 Quest",
                    "description": "What did we do in 2022??",
                    "clues": [
                        "First clue: We always seem to need a jacket there.",
                        "Second clue: Friends wait there with warm drinks and colder mornings.",
                        "Third clue: The road winds higher, the air turns crisp, and the welcome feels like home away from home."
                    ],
                    "correct_answer": "Colorado",
                    "reward": "/pictures/rewards/Colorado.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "cool_quest",
                    "title": "Random Quest",
                    "description": "You will have to see :)",
                    "clues": [
                        "First clue: She doesn’t try to impress, the world just notices anyway. (Hint: It’s not about temperature, but presence.)",
                        "Second clue: Calm under pressure, confident without effort, the kind of energy that can’t be copied. (Hint: She’s the definition of effortless awesome.)",
                        "Third clue: When she walks in, the room shifts, not because it’s cold, but because everyone suddenly wants to be a little more like her. (Hint: It’s what you call someone who’s both chill and incredible.)"
                    ],
                    "correct_answer": "Cool",
                    "reward": "/pictures/rewards/Cool.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "eclipse_quest",
                    "title": "2024 Quest",
                    "description": "What did we do in 2024??",
                    "clues": [
                        "First clue: For a few quiet moments, day pretended to be night — and even the birds forgot their songs.",
                        "Second clue: We stood with friends, shadows stretching strangely, the world caught between light and dark.",
                        "Third clue: The sun hid behind its twin, and for a moment, everything went still."
                    ],
                    "correct_answer": "Eclipse",
                    "reward": "/pictures/rewards/Eclipse.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "escape_room_quest",
                    "title": "Random Quest",
                    "description": "You will have to see :) (Two Words)",
                    "clues": [
                        "First clue: Trapped by choice, surrounded by locks, and laughing our way toward freedom.",
                        "Second clue: Clues on the walls, time ticking down, teamwork tested in the best way.",
                        "Third clue: No key felt better than the one we earned together."
                    ],
                    "correct_answer": "Escape Room",
                    "reward": "/pictures/rewards/EscapeRoom.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "extended_family_quest",
                    "title": "2023 Quest",
                    "description": "What did we do in 2023?? (Two words)",
                    "clues": [
                        "First clue: When family grows beyond blood, when love extends to chosen hearts.",
                        "Second clue: More than relatives, they're the friends who became family through laughter and shared meals.",
                        "Third clue: The circle widens, the table grows longer, and home becomes wherever these hearts gather."
                    ],
                    "correct_answer": "Extended Family",
                    "reward": "/pictures/rewards/ExtendedFamily.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "family_love_quest",
                    "title": "2022 Quest",
                    "description": "What did we do in 2022?? (Two words)",
                    "clues": [
                        "First clue: The kind of love that doesn't need words, just presence and shared moments.",
                        "Second clue: When home isn't just a place, but the people who make every day brighter.",
                        "Third clue: More than blood, it's the bond that grows stronger with every laugh and every hug."
                    ],
                    "correct_answer": "Family Love",
                    "reward": "/pictures/rewards/FamilyLove.jpg",
                    "reward_type": "picture",
                    "difficulty": "hard",
                    "category": "anniversary"
                },
                {
                    "id": "fruit_pops_quest",
                    "title": "Random Quest",
                    "description": "You will have to see :) (Two words)",
                    "clues": [
                        "First clue: Sweet, frozen, and perfect for hot summer days.",
                        "Second clue: Nature's candy, frozen on sticks, bringing smiles to faces young and old.",
                        "Third clue: When summer heat hits, these frozen treats become our favorite way to cool down."
                    ],
                    "correct_answer": "Fruit Pops",
                    "reward": "/pictures/rewards/FruitPops.jpg",
                    "reward_type": "picture",
                    "difficulty": "easy",
                    "category": "anniversary"
                },
                {
                    "id": "haitian_card_quest",
                    "title": "2024 Quest",
                    "description": "What did we do in 2024?? (Two words)",
                    "clues": [
                        "First clue: Earned after miles of headlights, laughter, and sleepy car snacks on a road that refused to end.",
                        "Second clue: Family, farewells, and a lesson in what real mac and cheese shouldn’t taste like. (Hint: It looked homemade… but our taste buds knew better.)",
                        "Third clue: At the end of it all, you earned something priceless, not a document, but a right. (Hint: It’s your honorary proof of belonging.)"
                    ],
                    "correct_answer": "Haitian Card",
                    "reward": "/pictures/rewards/HaitianCard.jpg",
                    "reward_type": "picture",
                    "difficulty": "hard",
                    "category": "anniversary"
                },
                {
                    "id": "hawaii_quest",
                    "title": "2022 Quest",
                    "description": "What did we do in 2022??",
                    "clues": [
                        "First clue: Where the ocean flirted with the sand, and every sunset looked like it knew our names.",
                        "Second clue: We toasted one drink too many, rolled dice we maybe shouldn’t have, and still couldn’t stop laughing.",
                        "Third clue: Paradise, pricey pork, and the kind of bacon you talk about for years."
                    ],
                    "correct_answer": "Hawaii",
                    "reward": "/pictures/rewards/Hawaii2.jpg",
                    "reward_type": "picture",
                    "difficulty": "easy",
                    "category": "anniversary"
                },
                {
                    "id": "home_quest",
                    "title": "2023 Quest",
                    "description": "What did we do in 2023??",
                    "clues": [
                        "First clue: It wasn’t perfect, but it was ours walls filled with dreams louder than the neighbors.",
                        "Second clue: We unpacked more than boxes, we unpacked a chapter.",
                        "Third clue: Four walls, one roof, countless memories and somehow still the best place to end the day."
                    ],
                    "correct_answer": "Home",
                    "reward": "/pictures/rewards/Home.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "kimchi_quest",
                    "title": "2024 Quest",
                    "description": "What did we do in 2024??",
                    "clues": [
                        "First clue: Spicy, fermented, and full of flavor that grows on you.",
                        "Second clue: A Korean tradition that became our new favorite adventure in taste.",
                        "Third clue: When food becomes culture, when flavors tell stories of distant lands."
                    ],
                    "correct_answer": "Kimchi",
                    "reward": "/pictures/rewards/Kimichi.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "listening_quest",
                    "title": "Random Quest",
                    "description": "You will have to see :)",
                    "clues": [
                        "First clue: Silence isn’t empty, it’s the space where love learns to breathe.",
                        "Second clue: It’s the hardest skill to practice when your thoughts are loud.",
                        "Third clue: It’s what I’m learning, slowly and sincerely because your voice deserves more than my replies. (Hint: The word I struggle with, but keep trying to get right.)"
                    ],
                    "correct_answer": "Listening",
                    "reward": "/pictures/rewards/Listening.jpg",
                    "reward_type": "picture",
                    "difficulty": "medium",
                    "category": "anniversary"
                },
                {
                    "id": "new_life_quest",
                    "title": "2025 Quest",
                    "description": "What did we do in 2025??",
                    "clues": [
                        "First clue: He arrived tiny, loud, and instantly changed what the word family meant.",
                        "Second clue: Sleep became a myth, smiles became constant, and suddenly everyone had a new favorite person.",
                        "Third clue: From the moment we met him, it was clear he was truly ‘Nate-ural’ at bringing joy"
                    ],
                    "correct_answer": "Nathaniel",
                    "reward": "/pictures/rewards/NewLife.jpg",
                    "reward_type": "picture",
                    "difficulty": "easy",
                    "category": "anniversary"
                },
                {
                    "id": "paint_quest",
                    "title": "Random Quest",
                    "description": "You will have to see :)",
                    "clues": [
                        "First clue: Brush in hand, masterpiece in theory but laughter on every stroke.",
                        "Second clue: Color on canvas, not quite where it should be and somehow that made it perfect.",
                        "Third clue: Two artists, one questionable gallery and hearts brighter than the palette."
                    ],
                    "correct_answer": "Paint",
                    "reward": "/pictures/rewards/Paint.jpg",
                    "reward_type": "picture",
                    "difficulty": "easy",
                    "category": "anniversary"
                },
                {
                    "id": "puppy_quest",
                    "title": "2022 Quest",
                    "description": "What did we do in 2022??",
                    "clues": [
                        "First clue: If we move, she moves. If we sit, she sighs. Distance isn’t in her vocabulary.",
                        "Second clue: Gold in her coat, sunshine in her soul, and not a moment of peace when she’s around.",
                        "Third clue: She sails through the house like she owns the sea tail high, heart wide open."
                    ],
                    "correct_answer": "Nami",
                    "reward": "/pictures/rewards/Puppy.jpg",
                    "reward_type": "picture",
                    "difficulty": "easy",
                    "category": "anniversary"
                },
                {
                    "id": "tattoo_quest",
                    "title": "2024 Quest",
                    "description": "What did we do in 2024??",
                    "clues": [
                        "First clue: Etched in ink, a mark that time can’t fade our story written in tiny lines",
                        "Second clue: Two peas, one pod but we changed the rhyme just for us.",
                        "Third clue: It’s a memory on skin, a promise in code the one that says we’ll always be a poss."
                    ],
                    "correct_answer": "Tattoo",
                    "reward": "/pictures/rewards/Tattoo.jpg",
                    "reward_type": "picture",
                    "difficulty": "easy",
                    "category": "anniversary"
                },
                {
                    "id": "the_chin_quest",
                    "title": "Random Quest",
                    "description": "You will have to see :)",
                    "clues": [
                        "First clue: It’s always there when you think sometimes held by a hand in deep thought, or tickled by a smile.",
                        "Second clue: It’s what you raise when you’re confident, or what someone might lovingly boop after a teasing remark.",
                        "Third clue: Some say to keep this part up when things get tough or when posing for a cute photo together."
                    ],
                    "correct_answer": "Chin",
                    "reward": "/pictures/rewards/TheChin.jpg",
                    "reward_type": "picture",
                    "difficulty": "Hard",
                    "category": "anniversary"
                },
                {
                    "id": "wedding_quest",
                    "title": "2020 Quest",
                    "description": "What did we do in 2020??",
                    "clues": [
                        "First clue: It wasn’t the crowd we imagined, but it was the moment that mattered most.",
                        "Second clue: Family gathered near and far some through screens, some by our side but all with hearts full.",
                        "Third clue: It began our forever, even if the guest list was half and one day, we’ll say those words again, just for us."
                    ],
                    "correct_answer": "Wedding",
                    "reward": "/pictures/rewards/Wedding.jpg",
                    "reward_type": "picture",
                    "difficulty": "easy",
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
