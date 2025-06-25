import React, { createContext, useContext, useState, useEffect } from 'react';
import api from '../services/api';

const OfflineAnswerContext = createContext();

/**
 * OfflineAnswerProvider - Context provider for handling offline answer storage and synchronization
 * This context manages answers that couldn't be saved to the server due to network issues
 */
export const OfflineAnswerProvider = ({ children }) => {
  const [pendingAnswers, setPendingAnswers] = useState([]);
  const [isSyncing, setIsSyncing] = useState(false);
  const [isOnline, setIsOnline] = useState(navigator.onLine);
  
  // Load pending answers from localStorage on component mount
  useEffect(() => {
    try {
      const storedAnswers = localStorage.getItem('pendingAnswerUpdates');
      if (storedAnswers) {
        setPendingAnswers(JSON.parse(storedAnswers));
      }
    } catch (error) {
      console.error('Error loading pending answers from localStorage:', error);
    }
    
    // Set up network status listeners
    const handleOnline = () => {
      console.log('Network connection restored');
      setIsOnline(true);
    };
    
    const handleOffline = () => {
      console.log('Network connection lost');
      setIsOnline(false);
    };
    
    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);
    
    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  }, []);
  
  // Sync pending answers when coming back online
  useEffect(() => {
    if (isOnline && pendingAnswers.length > 0 && !isSyncing) {
      syncPendingAnswers();
    }
  }, [isOnline, pendingAnswers]);
  
  // Save pending answers to localStorage whenever they change
  useEffect(() => {
    if (pendingAnswers.length > 0) {
      localStorage.setItem('pendingAnswerUpdates', JSON.stringify(pendingAnswers));
    } else {
      localStorage.removeItem('pendingAnswerUpdates');
    }
  }, [pendingAnswers]);
  
  /**
   * Adds an answer to the pending queue
   * @param {number} questionId - The ID of the question
   * @param {object} answerData - The answer data to save
   */
  const addPendingAnswer = (questionId, answerData) => {
    setPendingAnswers(prev => {
      // Replace any existing entry for the same question/sub-question
      const filtered = prev.filter(item => {
        // For sub-questions, we need to check both questionId and sub_question_index
        if (answerData.sub_question_index !== undefined) {
          return !(item.questionId === questionId && 
                   item.requestData.sub_question_index === answerData.sub_question_index);
        }
        return item.questionId !== questionId;
      });
      
      return [...filtered, {
        questionId,
        requestData: answerData,
        timestamp: new Date().getTime()
      }];
    });
    
    return { localOnly: true, data: { success: true, local_only: true } };
  };
  
  /**
   * Synchronizes all pending answers with the server
   */
  const syncPendingAnswers = async () => {
    if (pendingAnswers.length === 0 || !navigator.onLine || isSyncing) return;
    
    setIsSyncing(true);
    console.log(`Attempting to sync ${pendingAnswers.length} pending answers...`);
    
    // Sort by timestamp (oldest first)
    const sortedAnswers = [...pendingAnswers].sort((a, b) => a.timestamp - b.timestamp);
    const failedUpdates = [];
    
    for (const answer of sortedAnswers) {
      try {
        console.log(`Syncing answer for question ${answer.questionId}...`);
        // Use patch directly, not the wrapped function with retry logic
        await api.patch(`/api/assessment/answer/${answer.questionId}`, answer.requestData);
        console.log(`Successfully synced answer for question ${answer.questionId}`);
      } catch (error) {
        console.error(`Failed to sync answer for question ${answer.questionId}:`, error);
        failedUpdates.push(answer);
      }
    }
    
    // Update pending answers list with only the failed ones
    setPendingAnswers(failedUpdates);
    setIsSyncing(false);
    
    if (failedUpdates.length === 0) {
      console.log('All pending answers successfully synced!');
    } else {
      console.warn(`${failedUpdates.length} answers failed to sync and will be retried later.`);
    }
    
    return failedUpdates.length === 0;
  };
  
  /**
   * Clear all pending answers
   */
  const clearPendingAnswers = () => {
    setPendingAnswers([]);
    localStorage.removeItem('pendingAnswerUpdates');
  };
  
  // Context value
  const value = {
    pendingAnswers,
    isOnline,
    isSyncing,
    addPendingAnswer,
    syncPendingAnswers,
    clearPendingAnswers,
    hasPendingAnswers: pendingAnswers.length > 0
  };
  
  return (
    <OfflineAnswerContext.Provider value={value}>
      {children}
    </OfflineAnswerContext.Provider>
  );
};

// Custom hook for accessing the context
export const useOfflineAnswers = () => {
  const context = useContext(OfflineAnswerContext);
  if (context === undefined) {
    throw new Error('useOfflineAnswers must be used within an OfflineAnswerProvider');
  }
  return context;
};

export default OfflineAnswerContext; 