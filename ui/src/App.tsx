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
  reward_type?: string;
  difficulty?: string;
  category?: string;
}

interface CreateQuestResponse {
  quest_id: string;
  quest_config_id: string;
  title: string;
  description: string;
  difficulty: string;
  category: string;
  message: string;
}

interface ClueResponse {
  clue: string;
  clue_index: number;
  total_clues: number;
  description: string;
  title: string;
  all_clues?: string[];
  correct_answer?: string;
  reward?: string;
  reward_type?: string;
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

interface CompletedQuest {
  quest_id: string;
  title: string;
  description: string;
  clues: string[];
  correct_answer: string;
  reward: string;
  reward_type: string;
  completed_at: string;
  difficulty: string;
  category: string;
  total_attempts: number;
  guesses: string[];
}

interface CompletedQuestsResponse {
  completed_quests: CompletedQuest[];
  total_count: number;
}

function App() {
  const [quest, setQuest] = useState<Quest | null>(null);
  const [currentClueIndex, setCurrentClueIndex] = useState(0);
  const [currentClue, setCurrentClue] = useState<string>('');
  const [answer, setAnswer] = useState('');
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [gameState, setGameState] = useState<'menu' | 'playing' | 'completed'>('menu');
  const [activeTab, setActiveTab] = useState<'quest' | 'history'>('quest');
  const [completedQuests, setCompletedQuests] = useState<CompletedQuest[]>([]);
  const [cluesLoaded, setCluesLoaded] = useState(false);

  // Load completed quests from DynamoDB
  const loadCompletedQuests = async () => {
    try {
      const response = await axios.get<CompletedQuestsResponse>(`${API_BASE_URL}/completed-quests`);
      if (response.data.completed_quests) {
        setCompletedQuests(response.data.completed_quests);
      }
    } catch (error) {
      console.error('Error loading completed quests:', error);
    }
  };

  // Load completed quests when switching to history tab
  React.useEffect(() => {
    if (activeTab === 'history') {
      loadCompletedQuests();
    }
  }, [activeTab]);

  const createNewQuest = async () => {
    setIsLoading(true);
    try {
      // Call the create_quest Lambda which randomly selects a quest
      const response = await axios.post<CreateQuestResponse>(`${API_BASE_URL}/quests`);

      if (response.data.quest_id) {
        // Set quest with data returned from the Lambda
        setQuest({
          quest_id: response.data.quest_id,
          title: response.data.title,
          description: response.data.description,
          clues: [], // Will be populated when we get the first clue
          correct_answer: "", // Will be populated when we get the first clue
          reward: "", // Will be populated when we get the first clue
          difficulty: response.data.difficulty,
          category: response.data.category
        });
        setCurrentClueIndex(0);
        setGameState('playing');
        setCluesLoaded(false);
        getClue(response.data.quest_id, 0);
      }
    } catch (error) {
      setMessage('Error creating quest. Please try again.');
      console.error('Error creating quest:', error);
    }
    setIsLoading(false);
  };

  const getClue = async (questId: string, clueIndex: number = 0) => {
    setIsLoading(true);
    try {
      const response = await axios.get<ClueResponse>(`${API_BASE_URL}/clue`, {
        params: {
          quest_id: questId,
          clue_index: clueIndex
        }
      });

      if (response.data.all_clues) {
        setCurrentClue(response.data.all_clues[0]);
        setCurrentClueIndex(0); // Start at index 0, not length
        setMessage('');
        
        // Update quest with data from API response - don't rely on existing quest state
        setQuest(prevQuest => ({
          ...prevQuest!,
          description: response.data.description || prevQuest!.description,
          title: response.data.title || prevQuest!.title,
          clues: response.data.all_clues || prevQuest!.clues,
          correct_answer: response.data.correct_answer || prevQuest!.correct_answer,
          reward: response.data.reward || prevQuest!.reward,
          reward_type: response.data.reward_type || prevQuest!.reward_type
        }));
        
        // Mark clues as loaded if we received all clues
        if (response.data.all_clues && response.data.all_clues.length > 0) {
          setCluesLoaded(true);
        }
      } else {
        setMessage('No clues available!');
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
        
        // Reload completed quests from DynamoDB
        loadCompletedQuests();
        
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
      
      // If we have all clues locally, cycle through them without API calls
      if (quest.clues && quest.clues.length > 0) {
        setCurrentClueIndex(nextIndex);
        setCurrentClue(quest.clues[nextIndex]);
      } else {
        // Fallback to API call if we don't have all clues
        getClue(quest.quest_id, nextIndex);
      }
    }
  };

  const prevClue = () => {
    if (quest && currentClueIndex > 0) {
      const prevIndex = currentClueIndex - 1;
      
      // If we have all clues locally, cycle through them without API calls
      if (quest.clues && quest.clues.length > 0) {
        setCurrentClueIndex(prevIndex);
        setCurrentClue(quest.clues[prevIndex]);
      } else {
        // Fallback to API call if we don't have all clues
        getClue(quest.quest_id, prevIndex);
      }
    }
  };

  const resetGame = () => {
    setQuest(null);
    setCurrentClueIndex(0);
    setCurrentClue('');
    setAnswer('');
    setMessage('');
    setGameState('menu');
    setCluesLoaded(false);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>💕 Happy 5th Anniversary Kerissa! 💕</h1>
        <p>A romantic memory quest celebrating our beautiful journey together</p>
      </header>

      <main className="App-main">
        {/* Tab Navigation */}
        <div className="tab-navigation">
          <button 
            className={`tab-button ${activeTab === 'quest' ? 'active' : ''}`}
            onClick={() => setActiveTab('quest')}
          >
            💕 Play Quest 💕
          </button>
          <button 
            className={`tab-button ${activeTab === 'history' ? 'active' : ''}`}
            onClick={() => setActiveTab('history')}
          >
            📚 Quest History 📚
          </button>
        </div>

        {/* Quest Tab Content */}
        {activeTab === 'quest' && (
          <>
            {gameState === 'menu' && (
          <div className="menu">
            <h2>💖 Welcome to Our Love Story Quest! 💖</h2>
            <p>My dearest Kerissa, this is a special gift for our 5th anniversary. Let's take a romantic journey through our beautiful memories together. Click below to begin our love story adventure!</p>
            <button 
              onClick={createNewQuest} 
              disabled={isLoading}
              className="start-button"
            >
              {isLoading ? 'Creating Our Love Quest...' : '💕 Start Our Love Story Quest 💕'}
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
              <h3>💝 Your Love Clue:</h3>
              <div className="clue-box">
                {isLoading ? 'Loading your romantic clue...' : currentClue}
              </div>
            </div>

            <div className="clue-navigation">
              {cluesLoaded && currentClueIndex > 0 && (
                <button onClick={prevClue} disabled={isLoading}>
                  💕 Previous Love Clue 💕
                </button>
              )}
              {cluesLoaded && currentClueIndex < quest.clues.length - 1 && (
                <button onClick={nextClue} disabled={isLoading}>
                  💕 Next Love Clue 💕
                </button>
              )}
            </div>

            <div className="answer-section">
              <h3>💖 Your Romantic Answer:</h3>
              <input
                type="text"
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                placeholder="What's your answer, my love?"
                disabled={isLoading}
                onKeyPress={(e) => e.key === 'Enter' && submitAnswer()}
              />
              <button 
                onClick={submitAnswer} 
                disabled={isLoading || !answer.trim()}
              >
                {isLoading ? 'Sending Love...' : '💕 Submit My Answer 💕'}
              </button>
            </div>

            <button onClick={resetGame} className="reset-button">
              💕 Start Over 💕
            </button>
          </div>
        )}

        {gameState === 'completed' && (
          <div className="completed">
            <h2>💕 Quest Completed! 💕</h2>
            <div className="reward-box">
              {message && message.startsWith('/pictures/') ? (
                <img 
                  src={message} 
                  className="reward-image"
                  alt="Quest Reward"
                  style={{ maxWidth: '100%', height: 'auto', borderRadius: '15px' }}
                />
              ) : (
                <div className="reward-text">{message}</div>
              )}
            </div>
            <button onClick={resetGame} className="play-again-button">
              💖 Play Our Love Story Again 💖
            </button>
          </div>
        )}
          </>
        )}

        {/* History Tab Content */}
        {activeTab === 'history' && (
          <div className="quest-history">
            <h2>📚 Your Quest History 📚</h2>
            {completedQuests.length === 0 ? (
              <div className="no-history">
                <p>No quests completed yet! Complete your first quest to see it here.</p>
              </div>
            ) : (
              <div className="history-list">
                {completedQuests.map((completedQuest, index) => (
                  <div key={completedQuest.quest_id} className="history-item">
                    <div className="history-header">
                      <h3>{completedQuest.title}</h3>
                      <div className="history-meta">
                        <span className={`difficulty-badge ${completedQuest.difficulty}`}>
                          {completedQuest.difficulty}
                        </span>
                        <span className="category-badge">
                          {completedQuest.category}
                        </span>
                        <span className="completion-date">
                          {new Date(completedQuest.completed_at).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                    
                    <div className="history-content">
                      <div className="history-section">
                        <h4>💝 Description</h4>
                        <p>{completedQuest.description}</p>
                      </div>
                      
                      <div className="history-section">
                        <h4>🔍 Clues</h4>
                        <ul className="clues-list">
                          {completedQuest.clues.map((clue, clueIndex) => (
                            <li key={clueIndex} className="clue-item">
                              <span className="clue-number">{clueIndex + 1}</span>
                              <span className="clue-text">{clue}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                      
                      <div className="history-section">
                        <h4>✅ Answer</h4>
                        <div className="answer-display">
                          <strong>{completedQuest.correct_answer}</strong>
                        </div>
                      </div>
                      
                      <div className="history-section">
                        <h4>📊 Attempts & Guesses</h4>
                        <div className="attempts-display">
                          <div className="attempts-summary">
                            <span className="attempts-count">
                              {completedQuest.total_attempts} attempt{completedQuest.total_attempts !== 1 ? 's' : ''}
                            </span>
                          </div>
                          <div className="guesses-list">
                            {completedQuest.guesses.map((guess, guessIndex) => (
                              <div key={guessIndex} className={`guess-item ${guessIndex === completedQuest.guesses.length - 1 ? 'correct' : 'incorrect'}`}>
                                <span className="guess-number">{guessIndex + 1}</span>
                                <span className="guess-text">{guess}</span>
                                <span className="guess-status">
                                  {guessIndex === completedQuest.guesses.length - 1 ? '✓' : '✗'}
                                </span>
                              </div>
                            ))}
                          </div>
                        </div>
                      </div>
                      
                      <div className="history-section">
                        <h4>🎁 Reward</h4>
                        <div className="reward-display">
                          {completedQuest.reward && completedQuest.reward.startsWith('/pictures/') ? (
                            <img 
                              src={completedQuest.reward} 
                              className="history-reward-image"
                              alt={`Reward for ${completedQuest.title}`}
                              style={{ maxWidth: '100%', height: 'auto', borderRadius: '8px' }}
                            />
                          ) : (
                            <div className="reward-text">{completedQuest.reward}</div>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {message && (
          <div className={`message ${gameState === 'completed' ? 'success' : 'info'}`}>
            {message}
          </div>
        )}
      </main>

      <footer className="App-footer">
        <p>💕 Made with love for Kerissa on our 5th Anniversary 💕</p>
      </footer>
    </div>
  );
}

export default App;