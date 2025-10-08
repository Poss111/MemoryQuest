import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

// API Configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'https://j0poa1ou2g.execute-api.us-east-1.amazonaws.com/prod';

interface Quest {
  quest_id: string;
  title: string;
  description: string;
  clues: string[];
  correct_answer: string;
  reward: string;
}

interface CreateQuestResponse {
  quest_id: string;
  message: string;
}

interface ClueResponse {
  clue: string;
  clue_index: number;
  total_clues: number;
}

interface AnswerResponse {
  is_correct: boolean;
  message: string;
  answer_id: string;
}

interface RewardResponse {
  quest_id: string;
  title: string;
  reward: string;
  reward_type: string;
  completed_at?: string;
}

function App() {
  const [quest, setQuest] = useState<Quest | null>(null);
  const [currentClueIndex, setCurrentClueIndex] = useState(0);
  const [currentClue, setCurrentClue] = useState<string>('');
  const [answer, setAnswer] = useState('');
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [gameState, setGameState] = useState<'menu' | 'playing' | 'completed'>('menu');

  const createNewQuest = async () => {
    setIsLoading(true);
    try {
      const response = await axios.post<CreateQuestResponse>(`${API_BASE_URL}/quests`, {
        title: "Memory Quest Challenge",
        description: "Test your memory with this interactive quest!",
        clues: [
          "First clue: Look for patterns in the sequence",
          "Second clue: Think about what comes next",
          "Third clue: Consider the context and meaning"
        ],
        correct_answer: "memory",
        reward: "Congratulations! You've mastered the Memory Quest! 🎉",
        reward_type: "message"
      });

      if (response.data.quest_id) {
        setQuest({
          quest_id: response.data.quest_id,
          title: "Memory Quest Challenge",
          description: "Test your memory with this interactive quest!",
          clues: [
            "First clue: Look for patterns in the sequence",
            "Second clue: Think about what comes next", 
            "Third clue: Consider the context and meaning"
          ],
          correct_answer: "memory",
          reward: "Congratulations! You've mastered the Memory Quest! 🎉"
        });
        setCurrentClueIndex(0);
        setGameState('playing');
        getClue(response.data.quest_id, 0);
      }
    } catch (error) {
      setMessage('Error creating quest. Please try again.');
      console.error('Error creating quest:', error);
    }
    setIsLoading(false);
  };

  const getClue = async (questId: string, clueIndex: number) => {
    setIsLoading(true);
    try {
      const response = await axios.get<ClueResponse>(`${API_BASE_URL}/clue`, {
        params: {
          quest_id: questId,
          clue_index: clueIndex
        }
      });

      if (response.data.clue) {
        setCurrentClue(response.data.clue);
        setMessage('');
      } else {
        setMessage('No more clues available!');
      }
    } catch (error) {
      setMessage('Error getting clue. Please try again.');
      console.error('Error getting clue:', error);
    }
    setIsLoading(false);
  };

  const submitAnswer = async () => {
    if (!quest || !answer.trim()) return;

    setIsLoading(true);
    try {
      const response = await axios.post<AnswerResponse>(`${API_BASE_URL}/clue`, {
        quest_id: quest.quest_id,
        answer: answer.trim()
      });

      if (response.data.is_correct) {
        setMessage(response.data.message);
        setGameState('completed');
        getReward(quest.quest_id);
      } else {
        setMessage(response.data.message);
        setAnswer('');
      }
    } catch (error) {
      setMessage('Error submitting answer. Please try again.');
      console.error('Error submitting answer:', error);
    }
    setIsLoading(false);
  };

  const getReward = async (questId: string) => {
    try {
      const response = await axios.get<RewardResponse>(`${API_BASE_URL}/reward`, {
        params: { quest_id: questId }
      });
      
      if (response.data.reward) {
        setMessage(response.data.reward);
      }
    } catch (error) {
      console.error('Error getting reward:', error);
    }
  };

  const nextClue = () => {
    if (quest && currentClueIndex < quest.clues.length - 1) {
      const nextIndex = currentClueIndex + 1;
      setCurrentClueIndex(nextIndex);
      getClue(quest.quest_id, nextIndex);
    }
  };

  const resetGame = () => {
    setQuest(null);
    setCurrentClueIndex(0);
    setCurrentClue('');
    setAnswer('');
    setMessage('');
    setGameState('menu');
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🧩 Memory Quest</h1>
        <p>Test your memory and solve the puzzle!</p>
      </header>

      <main className="App-main">
        {gameState === 'menu' && (
          <div className="menu">
            <h2>Welcome to Memory Quest!</h2>
            <p>Click the button below to start a new quest and test your memory skills.</p>
            <button 
              onClick={createNewQuest} 
              disabled={isLoading}
              className="start-button"
            >
              {isLoading ? 'Creating Quest...' : 'Start New Quest'}
            </button>
          </div>
        )}

        {gameState === 'playing' && quest && (
          <div className="game">
            <div className="quest-info">
              <h2>{quest.title}</h2>
              <p>{quest.description}</p>
              <p>Clue {currentClueIndex + 1} of {quest.clues.length}</p>
            </div>

            <div className="clue-section">
              <h3>Current Clue:</h3>
              <div className="clue-box">
                {isLoading ? 'Loading clue...' : currentClue}
              </div>
            </div>

            <div className="clue-navigation">
              {currentClueIndex < quest.clues.length - 1 && (
                <button onClick={nextClue} disabled={isLoading}>
                  Next Clue
                </button>
              )}
            </div>

            <div className="answer-section">
              <h3>Your Answer:</h3>
              <input
                type="text"
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                placeholder="Enter your answer..."
                disabled={isLoading}
                onKeyPress={(e) => e.key === 'Enter' && submitAnswer()}
              />
              <button 
                onClick={submitAnswer} 
                disabled={isLoading || !answer.trim()}
              >
                {isLoading ? 'Submitting...' : 'Submit Answer'}
              </button>
            </div>

            <button onClick={resetGame} className="reset-button">
              Reset Game
            </button>
          </div>
        )}

        {gameState === 'completed' && (
          <div className="completed">
            <h2>🎉 Quest Completed!</h2>
            <div className="reward-box">
              {message}
            </div>
            <button onClick={resetGame} className="play-again-button">
              Play Again
            </button>
          </div>
        )}

        {message && (
          <div className={`message ${gameState === 'completed' ? 'success' : 'info'}`}>
            {message}
          </div>
        )}
      </main>

      <footer className="App-footer">
        <p>Memory Quest - Built with React & AWS</p>
      </footer>
    </div>
  );
}

export default App;