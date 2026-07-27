import React from 'react';
import { Cpu, CheckCircle2, Sparkles, ArrowRight, ShieldCheck, FileText } from 'lucide-react';
import { motion } from 'framer-motion';

export default function SkillsPreview({ sessionData, onProceed }) {
  if (!sessionData) return null;

  const skillsList = sessionData.skills
    ? sessionData.skills.split(',').map(s => s.trim()).filter(Boolean)
    : ["General Software Engineering", "Problem Solving"];

  return (
    <div className="glass-panel p-8 md:p-12 relative overflow-hidden">
      {/* Subtle background glow */}
      <div className="absolute -top-24 -right-24 w-72 h-72 bg-primary/10 rounded-full blur-3xl pointer-events-none" />

      <div className="text-center max-w-xl mx-auto mb-8">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-primary/10 border border-primary/20 text-primary text-xs font-semibold uppercase tracking-wider mb-4">
          <Sparkles size={14} /> Resume Intelligence Extracted
        </div>
        <h2 className="text-3xl font-bold tracking-tight">Candidate Profile Ready</h2>
        <p className="text-textMuted mt-2 text-sm">
          We parsed your resume and mapped your skillset against our target role knowledge base.
        </p>
      </div>

      {/* Candidate Card */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
        <div className="bg-black/30 p-5 rounded-xl border border-white/10 flex items-center gap-4">
          <div className="p-3 bg-primary/20 text-primary rounded-lg shrink-0">
            <FileText size={22} />
          </div>
          <div>
            <p className="text-xs text-textMuted font-medium uppercase tracking-wider">Candidate</p>
            <p className="text-base font-semibold text-textMain">{sessionData.name || 'Candidate'}</p>
          </div>
        </div>

        <div className="bg-black/30 p-5 rounded-xl border border-white/10 flex items-center gap-4">
          <div className="p-3 bg-secondary/20 text-secondary rounded-lg shrink-0">
            <Cpu size={22} />
          </div>
          <div>
            <p className="text-xs text-textMuted font-medium uppercase tracking-wider">Target Assessment Role</p>
            <p className="text-base font-semibold text-textMain">{sessionData.role}</p>
          </div>
        </div>
      </div>

      {/* Skills Extracted */}
      <div className="bg-surface/90 p-6 rounded-xl border border-white/10 mb-8">
        <h3 className="text-sm font-semibold text-textMuted uppercase tracking-wider mb-4 flex items-center gap-2">
          <CheckCircle2 size={16} className="text-accent" /> Extracted Technical Competencies ({skillsList.length})
        </h3>
        <div className="flex flex-wrap gap-2.5">
          {skillsList.map((skill, idx) => (
            <motion.span
              key={idx}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: idx * 0.05 }}
              className="px-3.5 py-1.5 rounded-lg bg-black/40 border border-white/10 text-xs font-medium text-textMain flex items-center gap-1.5 hover:border-primary/40 transition-colors"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-accent" />
              {skill}
            </motion.span>
          ))}
        </div>
      </div>

      {/* RAG Knowledge Base Status */}
      <div className="p-4 rounded-xl bg-accent/10 border border-accent/20 flex items-center gap-3 mb-8">
        <ShieldCheck size={20} className="text-accent shrink-0" />
        <p className="text-xs text-textMain/90">
          <span className="font-semibold text-accent">RAG Knowledge Base Connected:</span> Questions will be dynamically constructed from textbook references matched to your profile.
        </p>
      </div>

      {/* CTA Button */}
      <button
        onClick={onProceed}
        className="btn-primary w-full flex items-center justify-center gap-2 group text-base py-3.5 shadow-xl shadow-primary/20"
      >
        <span>Begin Interactive Assessment</span>
        <ArrowRight size={18} className="group-hover:translate-x-1 transition-transform" />
      </button>
    </div>
  );
}
