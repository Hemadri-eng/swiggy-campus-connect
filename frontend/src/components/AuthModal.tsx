import React, { useState } from 'react';
import { X, GraduationCap, Shield } from 'lucide-react';
import { useApp } from '../context/AppContext';

export const AuthModal: React.FC = () => {
  const { authModalOpen, setAuthModalOpen, login, register } = useApp();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [course, setCourse] = useState('B.Tech Computer Engineering');
  const [year, setYear] = useState('3rd Year');
  const [diet, setDiet] = useState('veg');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (!authModalOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      if (mode === 'login') {
        await login(email, password);
      } else {
        await register({ email, password, full_name: fullName, course, year, dietary_preference: diet });
      }
    } catch (err: any) {
      setError(err?.message || 'Authentication failed.');
    } finally {
      setSubmitting(false);
    }
  };

  const quickFill = (role: 'student' | 'admin') => {
    setMode('login');
    if (role === 'student') {
      setEmail('aarav@nmims.edu.in');
      setPassword('Campus@123');
    } else {
      setEmail('admin@campusconnect.local');
      setPassword('Admin@123');
    }
  };

  return (
    <div className="fixed inset-0 z-[80] flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm">
      <div className="relative w-full max-w-md rounded-3xl bg-white p-6 shadow-floating">
        <button
          onClick={() => setAuthModalOpen(false)}
          className="absolute right-4 top-4 rounded-full p-2 text-muted hover:bg-cream"
          aria-label="Close modal"
        >
          <X className="w-5 h-5" />
        </button>

        <div className="mb-5">
          <div className="inline-flex items-center gap-2 rounded-full bg-brand-50 px-3 py-1 text-xs font-semibold text-brand-700">
            <GraduationCap className="w-3.5 h-3.5" /> NMIMS MPSTME, Indore · Prototype
          </div>
          <h2 className="mt-3 text-2xl font-extrabold text-charcoal">
            {mode === 'login' ? 'Welcome back' : 'Join Campus Connect'}
          </h2>
          <p className="mt-1 text-sm text-muted">
            {mode === 'login'
              ? 'Sign in to save spots, RSVP to events, and post in campus clubs.'
              : 'Create your student profile to unlock group planning & community feeds.'}
          </p>
        </div>

        <div className="mb-4 grid grid-cols-2 rounded-2xl bg-cream p-1">
          <button
            type="button"
            onClick={() => setMode('login')}
            className={`rounded-xl py-2 text-xs font-bold transition ${
              mode === 'login' ? 'bg-white text-charcoal shadow-sm' : 'text-muted'
            }`}
          >
            Sign In
          </button>
          <button
            type="button"
            onClick={() => setMode('register')}
            className={`rounded-xl py-2 text-xs font-bold transition ${
              mode === 'register' ? 'bg-white text-charcoal shadow-sm' : 'text-muted'
            }`}
          >
            Register
          </button>
        </div>

        {error && (
          <div className="mb-3 rounded-xl bg-red-50 px-3.5 py-2.5 text-xs font-medium text-red-700 border border-red-200">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3">
          {mode === 'register' && (
            <div>
              <label className="text-xs font-semibold text-charcoal">Full Name</label>
              <input
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="e.g. Ananya Patel"
                className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none focus:border-brand-500"
              />
            </div>
          )}

          <div>
            <label className="text-xs font-semibold text-charcoal">Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="name@nmims.edu.in"
              className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none focus:border-brand-500"
            />
          </div>

          <div>
            <label className="text-xs font-semibold text-charcoal">Password</label>
            <input
              type="password"
              required
              minLength={6}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none focus:border-brand-500"
            />
          </div>

          {mode === 'register' && (
            <div className="grid grid-cols-2 gap-2.5">
              <div>
                <label className="text-xs font-semibold text-charcoal">Course</label>
                <input
                  type="text"
                  value={course}
                  onChange={(e) => setCourse(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2 text-xs outline-none focus:border-brand-500"
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-charcoal">Year & Diet</label>
                <div className="mt-1 flex gap-1.5">
                  <select
                    value={year}
                    onChange={(e) => setYear(e.target.value)}
                    className="w-1/2 rounded-xl border border-black/10 px-2 py-2 text-xs outline-none"
                  >
                    <option>1st Year</option>
                    <option>2nd Year</option>
                    <option>3rd Year</option>
                    <option>4th Year</option>
                  </select>
                  <select
                    value={diet}
                    onChange={(e) => setDiet(e.target.value)}
                    className="w-1/2 rounded-xl border border-black/10 px-2 py-2 text-xs outline-none"
                  >
                    <option value="veg">Veg</option>
                    <option value="any">Any</option>
                  </select>
                </div>
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={submitting}
            className="mt-2 w-full rounded-2xl bg-brand-500 py-3 text-sm font-bold text-white shadow-sm transition hover:bg-brand-600 disabled:opacity-60"
          >
            {submitting ? 'Please wait...' : mode === 'login' ? 'Sign In' : 'Create Student Account'}
          </button>
        </form>

        <div className="mt-5 border-t border-black/5 pt-4">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-muted mb-2">
            Quick Demo Accounts
          </p>
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => quickFill('student')}
              className="flex items-center justify-center gap-1.5 rounded-xl border border-black/10 bg-ivory px-3 py-2 text-xs font-semibold text-charcoal hover:bg-cream"
            >
              <GraduationCap className="w-3.5 h-3.5 text-brand-500" /> Student Demo
            </button>
            <button
              type="button"
              onClick={() => quickFill('admin')}
              className="flex items-center justify-center gap-1.5 rounded-xl border border-black/10 bg-ivory px-3 py-2 text-xs font-semibold text-charcoal hover:bg-cream"
            >
              <Shield className="w-3.5 h-3.5 text-charcoal" /> Admin Demo
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
