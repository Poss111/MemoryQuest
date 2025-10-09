# 💕 MemoryQuest Quest Configuration System 💕

This document describes the quest configuration system for the MemoryQuest anniversary app, designed as a special gift for Kerissa Poss on your 5th anniversary.

## 📁 File Structure

```
memory_quest/
├── quest_configurations.json    # JSON configuration file with all quests
├── lambdas/
│   └── create_quest/
│       └── index.py            # Updated lambda with random quest selection
└── populate_quest_configs.py   # Script to populate DynamoDB
```

## 🎯 Quest Configuration Format

Each quest in the JSON configuration follows this structure:

```json
{
  "id": "unique_quest_identifier",
  "title": "💕 Quest Title 💕",
  "description": "Quest description for Kerissa",
  "clues": [
    "💖 First clue with hint",
    "💕 Second clue with hint", 
    "💝 Third clue with hint"
  ],
  "correct_answer": "expected_answer",
  "reward": "Beautiful anniversary message for Kerissa",
  "reward_type": "message",
  "difficulty": "easy|medium|hard",
  "category": "anniversary|memories|riddles|treasure|hearts|sunshine|promises|moments"
}
```

## 🎮 Available Quests

The system includes 8 romantic quests, each with unique themes:

1. **💕 Our Love Story Quest** - Anniversary memories and promises
2. **🌹 Memory Lane Adventure** - Beautiful shared memories
3. **💝 Romantic Riddles Quest** - Love-themed riddles
4. **💎 Anniversary Treasure Hunt** - Finding the treasure of love
5. **💖 Heart to Heart Quest** - Connecting hearts and feelings
6. **☀️ Sunshine Love Quest** - Celebrating Kerissa's favorite color (yellow)
7. **💍 Forever Promise Quest** - Wedding vows and commitments
8. **✨ Golden Moments Quest** - Collecting precious memories

## 🚀 How It Works

### 1. Random Quest Selection
When Kerissa starts a new quest, the `create_quest` lambda:
- Loads all available quest configurations
- Randomly selects one quest
- Creates a unique quest instance in DynamoDB
- Returns the quest details to the frontend

### 2. DynamoDB Storage
Each quest is stored with:
- **PK**: `QUEST#{timestamp}` (unique quest instance)
- **SK**: `QUEST`
- **quest_config_id**: Reference to the original configuration
- All quest details (title, clues, answers, etc.)

### 3. Quest Configuration Storage
Quest configurations are stored separately:
- **PK**: `CONFIG#{quest_id}`
- **SK**: `CONFIG`
- Original quest configuration data

## 🛠️ Setup Instructions

### 1. Populate DynamoDB with Quest Configurations

```bash
# Set your DynamoDB table name
export TABLE_NAME="your-dynamodb-table-name"

# Run the population script
python populate_quest_configs.py
```

### 2. Deploy Lambda Functions

```bash
# Deploy the updated create_quest lambda
cdk deploy
```

### 3. Test the System

```bash
# Test quest creation
curl -X POST https://your-api-gateway-url/quests
```

## 🎨 Customization

### Adding New Quests

1. Edit `quest_configurations.json`
2. Add your new quest to the `quests` array
3. Update the metadata `total_quests` count
4. Run `populate_quest_configs.py` to update DynamoDB

### Modifying Existing Quests

1. Edit the quest in `quest_configurations.json`
2. Update the `last_updated` timestamp in metadata
3. Run `populate_quest_configs.py` to update DynamoDB

### Quest Categories

- **anniversary**: Special 5th anniversary themed quests
- **memories**: Quest about shared memories
- **riddles**: Love-themed riddles and puzzles
- **treasure**: Treasure hunt style quests
- **hearts**: Heart and emotion themed quests
- **sunshine**: Yellow/sunshine themed quests (Kerissa's favorite)
- **promises**: Wedding vows and commitment themed
- **moments**: Special moment collection quests

### Difficulty Levels

- **easy**: Simple clues with clear hints
- **medium**: Moderate difficulty with some thinking required
- **hard**: Challenging clues requiring deeper thought

## 💛 Special Features for Kerissa

- **Yellow Theme**: All quests incorporate Kerissa's favorite color
- **Personal Messages**: Each reward includes heartfelt anniversary messages
- **Romantic Content**: All clues and rewards celebrate your love story
- **5th Anniversary Focus**: Special emphasis on your 5 years together

## 🔧 Technical Details

### Lambda Function Updates

The `create_quest` lambda now:
- Loads quest configurations from embedded JSON
- Randomly selects a quest using Python's `random.choice()`
- Stores additional metadata (difficulty, category, config_id)
- Returns enhanced response with quest details

### DynamoDB Schema

```python
# Quest Instance (created when quest starts)
{
    'PK': 'QUEST#20241219123456',
    'SK': 'QUEST',
    'quest_config_id': 'love_story_quest',
    'title': '💕 Our Love Story Quest 💕',
    'description': '...',
    'clues': [...],
    'correct_answer': 'forever',
    'reward': '...',
    'difficulty': 'medium',
    'category': 'anniversary',
    'created_at': '2024-12-19T12:34:56',
    'status': 'ACTIVE'
}

# Quest Configuration (template)
{
    'PK': 'CONFIG#love_story_quest',
    'SK': 'CONFIG',
    'quest_id': 'love_story_quest',
    'title': '💕 Our Love Story Quest 💕',
    # ... all quest details
    'status': 'AVAILABLE'
}
```

## 🎉 Usage

1. **Kerissa opens the app** - sees beautiful yellow anniversary theme
2. **Clicks "Start Our Love Story Quest"** - triggers random quest selection
3. **Receives romantic clues** - each clue celebrates your relationship
4. **Solves the quest** - discovers beautiful anniversary message
5. **Can play again** - gets a different random quest each time!

## 💕 Happy 5th Anniversary!

This system creates a unique, personalized experience for Kerissa, combining technology with romance to celebrate your beautiful 5-year journey together. Each quest is crafted with love and designed to bring joy and happiness to your special day.

---

*Made with 💛 for Kerissa Poss on your 5th Anniversary*
