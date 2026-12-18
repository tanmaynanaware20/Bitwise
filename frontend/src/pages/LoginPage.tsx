import React, { useState } from 'react';
import { useNavigate, Link, Navigate } from 'react-router-dom';
import { Card } from '../components/ui/Card';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';
import { useAuth } from '../context/AuthContext';
import { AuthShowcaseLayout } from '../components/auth/AuthShowcaseLayout';
import { BiteWiseLogo } from '../components/ui/BiteWiseLogo';
import { AlertCircle, Loader2, UserPlus } from 'lucide-react';

export const LoginPage: React.FC = () => {
  const navigate = useNavigate();
  const { login, isAuthenticated, isLoading, error, clearError } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) return;
    clearError();

    const success = await login(email, password);
    if (success) {
      navigate('/');
    }
  };

  return (
    <AuthShowcaseLayout>
      <Card className="w-full p-7 sm:p-8 shadow-2xl shadow-[#FF9466]/10 dark:shadow-black/40 flex flex-col gap-6 bg-white/85 dark:bg-slate-900/80 backdrop-blur-xl border-[#FF9466]/30 dark:border-slate-700/80">
        <div className="flex flex-col items-center text-center gap-2">
          <BiteWiseLogo size="lg" className="mb-1" />
          <h2 className="text-2xl sm:text-3xl font-black text-slate-900 dark:text-white">
            Welcome back
          </h2>
          <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 max-w-sm">
            Sign in to your BiteWise nutrition workspace.
          </p>
        </div>

        {/* Tab Navigation between Sign In and Sign Up */}
        <div className="grid grid-cols-2 gap-2 bg-slate-100 dark:bg-slate-900 p-1.5 rounded-2xl border border-slate-200 dark:border-slate-800">
          <button
            type="button"
            className="py-2.5 px-3 rounded-xl text-xs font-extrabold bg-white dark:bg-slate-800 text-slate-900 dark:text-white shadow-2xs text-center"
          >
            Sign In
          </button>
          <Link
            to="/signup"
            className="py-2.5 px-3 rounded-xl text-xs font-bold text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white text-center flex items-center justify-center gap-1"
          >
            <UserPlus className="w-3.5 h-3.5" />
            Create Account
          </Link>
        </div>

        {error && (
          <div className="bg-rose-500/10 border border-rose-500/30 text-rose-600 dark:text-rose-400 p-3 rounded-xl text-xs flex items-center gap-2 font-bold">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <Input
            label="Email Address"
            type="email"
            placeholder="name@example.com"
            value={email}
            onChange={(e) => {
              setEmail(e.target.value);
              if (error) clearError();
            }}
            required
          />
          <Input
            label="Password"
            type="password"
            placeholder="••••••••"
            value={password}
            onChange={(e) => {
              setPassword(e.target.value);
              if (error) clearError();
            }}
            required
          />

          <Button type="submit" variant="primary" fullWidth size="lg" disabled={isLoading} className="mt-2 font-extrabold text-base">
            {isLoading ? (
              <>
                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                Signing In...
              </>
            ) : (
              'Sign In'
            )}
          </Button>
        </form>
      </Card>
    </AuthShowcaseLayout>
  );
};
