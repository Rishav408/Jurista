import { useEffect, useState } from 'react';
import { supabase } from '../lib/supabase';

export function useAuth() {
  const [state, setState] = useState({ pending: Boolean(supabase), session: null });
  useEffect(() => {
    if (!supabase) return;
    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      setState({ pending: false, session });
    });
    return () => subscription.unsubscribe();
  }, []);
  return state;
}
