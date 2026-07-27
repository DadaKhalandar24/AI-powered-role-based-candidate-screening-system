import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import UploadForm from './components/UploadForm';
import SkillsPreview from './components/SkillsPreview';
import InterviewInterface from './components/InterviewInterface';
import SummaryReport from './components/SummaryReport';
import { FileText, Cpu, MessageSquare, Award } from 'lucide-react';

function App() {
  const [stage, setStage] = useState('upload'); // upload, preview, interview, summary
  const [sessionData, setSessionData] = useState(null);

  const handleStartUpload = (data) => {
    setSessionData(data);
    setStage('preview');
  };

  const handleProceedToInterview = () => {
    setStage('interview');
  };

  const handleFinishInterview = () => {
    setStage('summary');
  };

  const handleRestart = () => {
    setSessionData(null);
    setStage('upload');
  };

  const STAGES = [
    { key: 'upload', label: 'Resume Upload', icon: FileText },
    { key: 'preview', label: 'Skills Review', icon: Cpu },
    { key: 'interview', label: 'Live Interview', icon: MessageSquare },
    { key: 'summary', label: 'Evaluation Report', icon: Award }
  ];

  const getStageIndex = (currentKey) => {
    return STAGES.findIndex(s => s.key === currentKey);
  };

  const currentIdx = getStageIndex(stage);

  return (
    <div className="min-h-screen bg-background relative overflow-hidden flex flex-col items-center justify-between p-4 md:p-6 font-sans">
      {/* Background radial decorations */}
      <div className="absolute top-[-10%] left-[-10%] w-[50%] h-[50%] bg-primary/15 rounded-full blur-[140px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[50%] h-[50%] bg-secondary/15 rounded-full blur-[140px] pointer-events-none" />
      
      {/* App Header */}
      <header className="w-full max-w-4xl pt-2 pb-4 z-10 flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-primary to-secondary flex items-center justify-center text-white font-bold text-lg shadow-lg shadow-primary/30">
            AI
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight">
              AI<span className="gradient-text">Screen</span>
            </h1>
            <p className="text-[11px] text-textMuted font-medium">RAG-Powered Screening System</p>
          </div>
        </div>

        {/* Stepper Progress Bar */}
        <div className="flex items-center gap-2 bg-surface/80 p-2 rounded-xl border border-white/10 shadow-sm">
          {STAGES.map((s, idx) => {
            const Icon = s.icon;
            const isActive = idx === currentIdx;
            const isCompleted = idx < currentIdx;

            return (
              <div key={s.key} className="flex items-center gap-1.5">
                <div 
                  className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                    isActive 
                      ? 'bg-primary/20 text-primary border border-primary/30' 
                      : isCompleted 
                        ? 'bg-white/5 text-textMain' 
                        : 'text-textMuted opacity-50'
                  }`}
                >
                  <Icon size={14} className={isActive ? 'text-primary' : isCompleted ? 'text-accent' : ''} />
                  <span className="hidden sm:inline">{s.label}</span>
                </div>
                {idx < STAGES.length - 1 && (
                  <div className={`w-3 h-0.5 rounded-full ${idx < currentIdx ? 'bg-accent' : 'bg-white/10'}`} />
                )}
              </div>
            );
          })}
        </div>
      </header>

      {/* Main Content Area */}
      <main className="w-full max-w-4xl z-10 relative my-auto">
        <AnimatePresence mode="wait">
          {stage === 'upload' && (
            <motion.div
              key="upload"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.25 }}
            >
              <UploadForm onStart={handleStartUpload} />
            </motion.div>
          )}

          {stage === 'preview' && (
            <motion.div
              key="preview"
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 1.04 }}
              transition={{ duration: 0.25 }}
            >
              <SkillsPreview 
                sessionData={sessionData} 
                onProceed={handleProceedToInterview} 
              />
            </motion.div>
          )}

          {stage === 'interview' && (
            <motion.div
              key="interview"
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 1.04 }}
              transition={{ duration: 0.25 }}
              className="h-[78vh] w-full"
            >
              <InterviewInterface 
                sessionData={sessionData} 
                onFinish={handleFinishInterview} 
              />
            </motion.div>
          )}

          {stage === 'summary' && (
            <motion.div
              key="summary"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.25 }}
            >
              <SummaryReport 
                sessionId={sessionData?.session_id} 
                onRestart={handleRestart} 
              />
            </motion.div>
          )}
        </AnimatePresence>
      </main>

      {/* Footer */}
      <footer className="w-full py-4 text-center text-xs text-textMuted z-10 border-t border-white/5 mt-4">
        AI/ML Intern Assignment — Grounded Retrieval-Augmented Generation (RAG) Architecture
      </footer>
    </div>
  );
}

export default App;
