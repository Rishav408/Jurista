import { useRef, useState } from 'react';
import { LogIn, LogOut } from 'lucide-react';
import { allowSignup, supabase } from '../../lib/supabase';
import { useChatContext } from '../../contexts/ChatContext';

export default function AccountControl() {
  const { session, isLoading } = useChatContext();
  const dialog = useRef(null);
  const [addingAccount, setAddingAccount] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  if (!supabase) return null;

  const signOut = async () => {
    setBusy(true);
    setError('');
    try {
      const { error: authError } = await supabase.auth.signOut({ scope: 'local' });
      if (authError) setError(authError.message);
    } catch {
      setError('Could not sign out. Please try again.');
    } finally {
      setBusy(false);
    }
  };

  const submit = async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    const credentials = { email: fields.get('email').trim(), password: fields.get('password') };
    setBusy(true);
    setError('');
    setNotice('');
    try {
      const { data, error: authError } = addingAccount
        ? await supabase.auth.signUp({
          ...credentials, options: { emailRedirectTo: `${window.location.origin}/chat` },
        })
        : await supabase.auth.signInWithPassword(credentials);
      if (authError) setError(authError.message);
      else if (!data.session) setNotice('Check your email to confirm your account, then sign in.');
      else dialog.current?.close();
    } catch {
      setError('Could not reach the sign-in service. Please try again.');
    } finally {
      form.elements.password.value = '';
      setBusy(false);
    }
  };

  const button = 'flex shrink-0 items-center gap-1.5 rounded-lg px-2 py-1.5 text-xs text-[var(--text-muted)] hover:text-accent disabled:opacity-50';
  if (session) {
    return (
      <div className="relative">
        <button type="button" className={button} onClick={signOut} disabled={busy || isLoading}>
          <LogOut className="h-4 w-4" /> Sign out
        </button>
        {error && <p role="alert" className="absolute right-0 z-20 w-48 rounded-lg bg-[var(--surface-ai)] p-2 text-xs">{error}</p>}
      </div>
    );
  }

  return (
    <>
      <button type="button" className={button} disabled={isLoading} onClick={() => dialog.current.showModal()}>
        <LogIn className="h-4 w-4" /> Sign in
      </button>
      <dialog ref={dialog} aria-labelledby="account-dialog-title"
        className="w-[min(90vw,24rem)] rounded-2xl border border-[var(--border)] bg-[var(--surface-ai)] p-6 text-[var(--text-primary)] backdrop:bg-black/50"
        onCancel={(event) => { if (busy) event.preventDefault(); }}>
        <h2 id="account-dialog-title" className="font-serif text-xl font-semibold">
          {addingAccount ? 'Create an account' : 'Sign in to Jurista'}
        </h2>
        <p className="mb-4 mt-1 text-sm text-[var(--text-muted)]">Access saved chats from your other devices.</p>
        <form onSubmit={submit} className="space-y-3">
          <label className="block text-sm">
            Email
            <input required name="email" type="email" autoComplete="email" maxLength={254}
              className="mt-1 block w-full rounded-lg border border-[var(--border)] bg-[var(--bg-primary)] p-2" />
          </label>
          <label className="block text-sm">
            Password
            <input required name="password" type="password" minLength={addingAccount ? 8 : undefined}
              autoComplete={addingAccount ? 'new-password' : 'current-password'}
              className="mt-1 block w-full rounded-lg border border-[var(--border)] bg-[var(--bg-primary)] p-2" />
          </label>
          {error && <p role="alert" className="text-sm text-[var(--error)]">{error}</p>}
          {notice && <p role="status" className="text-sm">{notice}</p>}
          <div className="flex items-center justify-between gap-2">
            <button type="button" disabled={busy} className="text-sm" onClick={() => dialog.current.close()}>Cancel</button>
            <button type="submit" disabled={busy} className="rounded-lg bg-accent px-4 py-2 text-sm text-white disabled:opacity-60">
              {busy ? 'Please wait…' : addingAccount ? 'Create account' : 'Sign in'}
            </button>
          </div>
        </form>
        {allowSignup && (
          <button type="button" disabled={busy} className="mt-4 text-sm text-accent" onClick={() => {
            setAddingAccount((value) => !value);
            setError('');
            setNotice('');
          }}>
            {addingAccount ? 'I already have an account' : 'Create an account'}
          </button>
        )}
      </dialog>
    </>
  );
}
