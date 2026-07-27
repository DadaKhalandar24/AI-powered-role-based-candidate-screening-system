import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Loader2, RefreshCw, Award, Target, MessageSquare, Download, CheckCircle, FileText, User, Sparkles } from 'lucide-react';
import { motion } from 'framer-motion';

export default function SummaryReport({ sessionId, onRestart }) {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isExporting, setIsExporting] = useState(false);

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const response = await axios.get(`http://localhost:8000/api/session/${sessionId}/summary`);
        setReport(response.data);
      } catch (err) {
        console.error(err);
        setError('Failed to generate summary report.');
      } finally {
        setLoading(false);
      }
    };

    if (sessionId) {
      fetchSummary();
    }
  }, [sessionId]);

  const handleExport = async () => {
    setIsExporting(true);
    try {
      const response = await axios.get(`http://localhost:8000/api/session/${sessionId}/export`);
      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(response.data, null, 2));
      const downloadAnchor = document.createElement('a');
      downloadAnchor.setAttribute("href", dataStr);
      downloadAnchor.setAttribute("download", `AIScreen_Interview_Report_Session_${sessionId}.json`);
      document.body.appendChild(downloadAnchor);
      downloadAnchor.click();
      downloadAnchor.remove();
    } catch (err) {
      console.error("Export failed", err);
    } finally {
      setIsExporting(false);
    }
  };

  if (loading) {
    return (
      <div className="glass-panel p-12 text-center flex flex-col items-center justify-center min-h-[350px]">
        <Loader2 className="animate-spin h-10 w-10 text-primary mb-4" />
        <h3 className="text-xl font-semibold">Synthesizing Evaluation Report...</h3>
        <p className="text-textMuted text-sm mt-2">Analyzing response patterns, grounding correctness, and domain competency</p>
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="glass-panel p-12 text-center">
        <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 mb-6 text-sm">
          {error || 'No report data found.'}
        </div>
        <button onClick={onRestart} className="btn-secondary">Return to Start</button>
      </div>
    );
  }

  // Calculate overall average score
  const validScores = report.interactions.map(i => i.score).filter(s => s !== null && s !== undefined);
  const avgScore = validScores.length > 0
    ? validScores.reduce((acc, curr) => acc + curr, 0) / validScores.length
    : 0;

  const getScoreColor = (score) => {
    if (score >= 7.5) return { bg: 'bg-emerald-500/15', text: 'text-emerald-400', border: 'border-emerald-500/30' };
    if (score >= 5.0) return { bg: 'bg-blue-500/15', text: 'text-blue-400', border: 'border-blue-500/30' };
    return { bg: 'bg-amber-500/15', text: 'text-amber-400', border: 'border-amber-500/30' };
  };

  const scoreTheme = getScoreColor(avgScore);

  return (
    <div className="glass-panel overflow-hidden flex flex-col max-h-[85vh] border border-white/10 shadow-2xl">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-primary/20 via-surface to-secondary/20 p-6 md:p-8 border-b border-white/10">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-xs px-2.5 py-0.5 rounded-md bg-white/10 text-textMuted font-mono">
                {report.candidate_name || 'Candidate'}
              </span>
              <span className="text-xs text-textMuted">•</span>
              <span className="text-xs text-accent font-medium">{report.role}</span>
            </div>
            <h2 className="text-2xl md:text-3xl font-bold tracking-tight">Interview Performance Assessment</h2>
          </div>

          {/* Score Badge & Export */}
          <div className="flex items-center gap-3 shrink-0">
            <div className={`flex items-center gap-2.5 px-4 py-2.5 rounded-xl border ${scoreTheme.bg} ${scoreTheme.border}`}>
              <Award className={scoreTheme.text} size={22} />
              <div>
                <div className="text-[10px] text-textMuted uppercase font-semibold">Overall Rating</div>
                <div className={`text-xl font-bold ${scoreTheme.text}`}>
                  {avgScore.toFixed(1)} <span className="text-xs font-normal text-textMuted">/ 10</span>
                </div>
              </div>
            </div>

            <button
              onClick={handleExport}
              disabled={isExporting}
              className="p-3 bg-surface hover:bg-white/10 border border-white/10 rounded-xl text-textMain transition-colors flex items-center gap-2 text-xs font-medium"
              title="Export Report JSON"
            >
              {isExporting ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} />}
              <span className="hidden sm:inline">Export</span>
            </button>
          </div>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="p-6 md:p-8 overflow-y-auto flex-1 space-y-8">
        {/* Executive Summary */}
        <section>
          <h3 className="text-base font-semibold mb-3 flex items-center gap-2 text-textMain">
            <Target className="text-primary" size={18} />
            AI Executive Hiring Recommendation
          </h3>
          <div className="p-5 bg-surface/90 rounded-2xl border border-white/10 shadow-sm">
            <p className="text-textMain/90 text-sm leading-relaxed whitespace-pre-wrap">
              {report.summary}
            </p>
          </div>
        </section>

        {/* Detailed Q&A Breakdown */}
        <section>
          <h3 className="text-base font-semibold mb-4 flex items-center gap-2 text-textMain">
            <MessageSquare className="text-secondary" size={18} />
            Evaluated Questions & Responses ({report.interactions.length})
          </h3>

          <div className="space-y-4">
            {report.interactions.map((interaction, idx) => {
              const itemScoreColor = getScoreColor(interaction.score || 0);

              return (
                <motion.div 
                  key={idx}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: idx * 0.05 }}
                  className="p-5 bg-black/30 rounded-2xl border border-white/10 space-y-3 hover:border-white/20 transition-colors"
                >
                  {/* Question Header */}
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-mono font-semibold px-2 py-0.5 rounded bg-white/10 text-primary">
                        Q{idx + 1}
                      </span>
                      {interaction.topic && (
                        <span className="text-xs px-2 py-0.5 rounded bg-white/5 border border-white/10 text-textMuted font-medium flex items-center gap-1">
                          <Sparkles size={11} className="text-accent" /> {interaction.topic}
                        </span>
                      )}
                    </div>
                    {interaction.difficulty && (
                      <span className="text-[11px] text-textMuted uppercase tracking-wider font-semibold">
                        Difficulty: {interaction.difficulty}
                      </span>
                    )}
                  </div>

                  <p className="font-medium text-sm text-textMain">{interaction.question}</p>

                  {/* Answer */}
                  <div className="pl-3 border-l-2 border-primary/30 py-1 bg-white/[0.02] rounded-r-lg">
                    <span className="text-[10px] font-bold text-textMuted uppercase tracking-wider block mb-0.5">Candidate Response</span>
                    <p className="text-xs text-textMain/80 italic leading-relaxed">
                      "{interaction.answer || 'No response recorded'}"
                    </p>
                  </div>

                  {/* Feedback & Score */}
                  <div className="p-3 bg-surface rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-3 border border-white/5">
                    <p className="text-xs text-textMain/90 flex-1">
                      <span className="font-semibold text-accent mr-1.5">Evaluation:</span>
                      {interaction.feedback || 'Evaluated based on standard domain criteria.'}
                    </p>
                    
                    <div className={`shrink-0 px-3 py-1 rounded-lg text-xs font-bold border ${itemScoreColor.bg} ${itemScoreColor.text} ${itemScoreColor.border}`}>
                      Score: {interaction.score !== null ? `${interaction.score}/10` : 'N/A'}
                    </div>
                  </div>
                </motion.div>
              );
            })}
          </div>
        </section>
      </div>

      {/* Footer Action */}
      <div className="p-4 border-t border-white/10 bg-black/30 flex justify-center">
        <button 
          onClick={onRestart}
          className="btn-primary flex items-center gap-2 text-sm py-2.5 px-6"
        >
          <RefreshCw size={16} />
          Conduct Another Interview
        </button>
      </div>
    </div>
  );
}
