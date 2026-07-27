import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Send, Loader2, Bot, User, Sparkles, BookOpen, BarChart2 } from 'lucide-react';
import { motion } from 'framer-motion';

export default function InterviewInterface({ sessionData, onFinish }) {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentQuestionId, setCurrentQuestionId] = useState(null);
  const [currentTopic, setCurrentTopic] = useState('');
  const [currentDifficulty, setCurrentDifficulty] = useState('Medium');
  const [questionCount, setQuestionCount] = useState(0);
  const MAX_QUESTIONS = 5;
  
  const messagesEndRef = useRef(null);
  const hasFetchedRef = useRef(false);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  useEffect(() => {
    if (!hasFetchedRef.current) {
      hasFetchedRef.current = true;
      fetchNextQuestion();
    }
    // eslint-disable-next-line
  }, []);

  const fetchNextQuestion = async () => {
    setIsLoading(true);
    try {
      const response = await axios.post('http://localhost:8000/api/interview/next-question', {
        session_id: sessionData.session_id
      });
      
      const { question_id, question, topic, difficulty } = response.data;

      setCurrentQuestionId(question_id);
      setCurrentTopic(topic || "Technical Concept");
      setCurrentDifficulty(difficulty || "Medium");

      setMessages(prev => [...prev, {
        role: 'system',
        content: question,
        topic: topic,
        difficulty: difficulty,
        id: question_id
      }]);
      setQuestionCount(prev => prev + 1);
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, {
        role: 'system',
        content: "I encountered a momentary delay reaching the AI engine. Please try resubmitting or refreshing.",
        isError: true
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSend = async () => {
    if (!inputValue.trim() || isLoading) return;

    const answerText = inputValue;
    setInputValue('');
    
    // Add candidate response to chat history
    setMessages(prev => [...prev, {
      role: 'user',
      content: answerText
    }]);

    setIsLoading(true);

    try {
      await axios.post('http://localhost:8000/api/interview/answer', {
        session_id: sessionData.session_id,
        question_id: currentQuestionId,
        answer: answerText
      });

      if (questionCount >= MAX_QUESTIONS) {
        onFinish();
      } else {
        await fetchNextQuestion();
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, {
        role: 'system',
        content: "Error recording answer. Retrying next question.",
        isError: true
      }]);
      setIsLoading(false);
    }
  };

  const getDifficultyBadge = (diff) => {
    switch (diff?.toLowerCase()) {
      case 'easy':
        return 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30';
      case 'hard':
        return 'bg-amber-500/15 text-amber-400 border-amber-500/30';
      default:
        return 'bg-blue-500/15 text-blue-400 border-blue-500/30';
    }
  };

  return (
    <div className="glass-panel h-full flex flex-col overflow-hidden relative border border-white/10">
      {/* Top Header */}
      <div className="px-6 py-4 border-b border-white/10 flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-black/30">
        <div>
          <div className="flex items-center gap-2">
            <h3 className="font-semibold text-base text-textMain">{sessionData?.role} Interview</h3>
            <span className="text-xs px-2 py-0.5 rounded-md bg-white/10 text-textMuted font-mono">
              {sessionData?.name || 'Candidate'}
            </span>
          </div>
          <div className="flex items-center gap-3 text-xs text-textMuted mt-1">
            <span className="flex items-center gap-1">
              <BookOpen size={13} className="text-primary" /> RAG Knowledge Base Active
            </span>
            <span>•</span>
            <span className="flex items-center gap-1">
              <BarChart2 size={13} className="text-accent" /> Dynamic Difficulty
            </span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {/* Question Progress Pill */}
          <div className="flex items-center gap-2 bg-surface px-3 py-1.5 rounded-lg border border-white/10 text-xs">
            <span className="text-textMuted">Progress:</span>
            <span className="font-bold text-primary">{questionCount} / {MAX_QUESTIONS}</span>
          </div>

          <button 
            onClick={onFinish}
            className="text-xs px-3 py-1.5 rounded-lg bg-red-500/10 text-red-400 hover:bg-red-500/20 border border-red-500/20 transition-colors"
          >
            End Early
          </button>
        </div>
      </div>

      {/* Progress Bar Line */}
      <div className="w-full bg-white/5 h-1">
        <div 
          className="bg-gradient-to-r from-primary to-accent h-1 transition-all duration-500 ease-out" 
          style={{ width: `${(questionCount / MAX_QUESTIONS) * 100}%` }}
        />
      </div>

      {/* Chat Messages Body */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((msg, idx) => (
          <motion.div 
            key={idx}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.25 }}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div className={`flex gap-3 max-w-[85%] ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
              <div className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 shadow-md ${
                msg.role === 'user' 
                  ? 'bg-primary/20 text-primary border border-primary/30' 
                  : 'bg-secondary/20 text-secondary border border-secondary/30'
              }`}>
                {msg.role === 'user' ? <User size={16} /> : <Bot size={16} />}
              </div>
              
              <div className="space-y-2">
                {/* Topic and Difficulty Header for AI Questions */}
                {msg.role === 'system' && !msg.isError && msg.topic && (
                  <div className="flex items-center gap-2 text-[11px]">
                    <span className="px-2 py-0.5 rounded-md bg-white/5 border border-white/10 text-textMuted font-medium flex items-center gap-1">
                      <Sparkles size={11} className="text-accent" /> Topic: {msg.topic}
                    </span>
                    {msg.difficulty && (
                      <span className={`px-2 py-0.5 rounded-md border font-semibold ${getDifficultyBadge(msg.difficulty)}`}>
                        {msg.difficulty}
                      </span>
                    )}
                  </div>
                )}

                {/* Message Bubble */}
                <div className={`p-4 rounded-2xl ${
                  msg.role === 'user' 
                    ? 'bg-gradient-to-br from-primary/20 to-secondary/20 border border-primary/30 rounded-tr-xs text-textMain shadow-lg shadow-primary/5' 
                    : msg.isError 
                      ? 'bg-red-500/10 border border-red-500/20 rounded-tl-xs text-red-200 flex flex-col gap-2'
                      : 'bg-surface/90 border border-white/10 rounded-tl-xs text-textMain shadow-md'
                }`}>
                  <p className="whitespace-pre-wrap text-sm leading-relaxed">{msg.content}</p>
                  {msg.isError && (
                    <button
                      onClick={() => {
                        setMessages(prev => prev.filter((_, i) => i !== idx));
                        fetchNextQuestion();
                      }}
                      className="self-start px-3 py-1 text-xs rounded-lg bg-red-500/20 hover:bg-red-500/30 text-red-300 border border-red-500/30 transition-colors flex items-center gap-1 mt-1 font-medium cursor-pointer"
                    >
                      <Sparkles size={12} /> Retry Question Generation
                    </button>
                  )}
                </div>
              </div>
            </div>
          </motion.div>
        ))}
        
        {/* Loading Indicator */}
        {isLoading && (
          <motion.div 
            initial={{ opacity: 0 }} animate={{ opacity: 1 }}
            className="flex justify-start"
          >
            <div className="flex gap-3 max-w-[80%]">
              <div className="w-8 h-8 rounded-xl bg-secondary/20 text-secondary border border-secondary/30 flex items-center justify-center">
                <Loader2 size={16} className="animate-spin" />
              </div>
              <div className="p-4 rounded-2xl bg-surface/90 border border-white/10 rounded-tl-xs flex items-center gap-3">
                <div className="flex gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-primary animate-bounce" style={{ animationDelay: '0ms' }} />
                  <span className="w-2 h-2 rounded-full bg-secondary animate-bounce" style={{ animationDelay: '150ms' }} />
                  <span className="w-2 h-2 rounded-full bg-accent animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
                <span className="text-xs text-textMuted font-medium">
                  {questionCount === 0 ? "Analyzing resume & retrieving knowledge..." : "Constructing next question..."}
                </span>
              </div>
            </div>
          </motion.div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Bottom Text Area */}
      <div className="p-4 border-t border-white/10 bg-black/30">
        <div className="relative flex items-center">
          <textarea
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            placeholder={isLoading ? "AI is reasoning..." : "Type your technical answer here..."}
            disabled={isLoading}
            className="input-field pr-12 min-h-[64px] max-h-[140px] resize-none text-sm leading-relaxed"
            rows="2"
          />
          <button
            onClick={handleSend}
            disabled={isLoading || !inputValue.trim()}
            className="absolute right-3 p-2.5 rounded-xl bg-gradient-to-r from-primary to-secondary text-white hover:opacity-90 disabled:opacity-40 disabled:cursor-not-allowed transition-all shadow-md shadow-primary/20"
          >
            <Send size={16} />
          </button>
        </div>
        <div className="flex justify-between items-center text-[10px] text-textMuted mt-2 px-1">
          <span>Press Enter to send, Shift+Enter for new line</span>
          <span>Evaluated continuously via LLM</span>
        </div>
      </div>
    </div>
  );
}
