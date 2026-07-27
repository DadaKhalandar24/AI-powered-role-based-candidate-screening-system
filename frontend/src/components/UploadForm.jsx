import React, { useState } from 'react';
import axios from 'axios';
import { Upload, File, Loader2 } from 'lucide-react';

export default function UploadForm({ onStart }) {
  const [file, setFile] = useState(null);
  const [role, setRole] = useState('AI/ML Engineer');
  const [name, setName] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please upload a resume (PDF or TXT).');
      return;
    }
    
    setLoading(true);
    setError('');
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('role', role);
    formData.append('name', name || 'Candidate');

    try {
      // Assuming backend is running on 8000
      const response = await axios.post('http://localhost:8000/api/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      onStart(response.data);
    } catch (err) {
      setError('Failed to upload resume and start session. Make sure backend is running.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass-panel p-8 md:p-12">
      <div className="text-center mb-8">
        <h2 className="text-3xl font-bold mb-3">Begin Your Interview</h2>
        <p className="text-textMuted">Upload your resume and select your target role to generate a personalized technical assessment.</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block text-sm font-medium mb-2 text-textMuted">Full Name (Optional)</label>
          <input 
            type="text" 
            className="input-field"
            placeholder="John Doe"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2 text-textMuted">Target Role</label>
          <select 
            className="input-field appearance-none"
            value={role}
            onChange={(e) => setRole(e.target.value)}
          >
            <option value="AI/ML Engineer">AI/ML Engineer</option>
            <option value="Backend Engineer">Backend Engineer</option>
            <option value="Data Scientist">Data Scientist</option>
            <option value="Full Stack Developer">Full Stack Developer</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium mb-2 text-textMuted">Resume (PDF/TXT)</label>
          <div className="mt-1 flex justify-center px-6 pt-5 pb-6 border-2 border-white/10 border-dashed rounded-xl hover:border-primary/50 transition-colors bg-black/20">
            <div className="space-y-1 text-center">
              {file ? (
                <div className="flex flex-col items-center">
                  <File className="mx-auto h-12 w-12 text-primary" />
                  <p className="mt-2 text-sm text-textMain">{file.name}</p>
                  <button 
                    type="button" 
                    onClick={() => setFile(null)}
                    className="text-xs text-accent mt-1 hover:underline"
                  >
                    Remove
                  </button>
                </div>
              ) : (
                <>
                  <Upload className="mx-auto h-12 w-12 text-textMuted" />
                  <div className="flex text-sm text-textMuted mt-4">
                    <label htmlFor="file-upload" className="relative cursor-pointer bg-surface rounded-md font-medium text-primary hover:text-accent focus-within:outline-none focus-within:ring-2 focus-within:ring-offset-2 focus-within:ring-primary px-3 py-1">
                      <span>Upload a file</span>
                      <input id="file-upload" name="file-upload" type="file" className="sr-only" accept=".pdf,.txt" onChange={handleFileChange} />
                    </label>
                    <p className="pl-1 py-1">or drag and drop</p>
                  </div>
                  <p className="text-xs text-textMuted">PDF or TXT up to 10MB</p>
                </>
              )}
            </div>
          </div>
        </div>

        {error && (
          <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 text-sm">
            {error}
          </div>
        )}

        <button 
          type="submit" 
          disabled={loading || !file}
          className="btn-primary w-full flex justify-center items-center gap-2 mt-4"
        >
          {loading ? (
            <>
              <Loader2 className="animate-spin h-5 w-5" />
              Initializing AI Engine...
            </>
          ) : (
            'Start Interview'
          )}
        </button>
      </form>
    </div>
  );
}
