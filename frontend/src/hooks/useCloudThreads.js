import { useCallback, useEffect, useState } from 'react';
import api from '../lib/api';
import { supabase } from '../lib/supabase';

const THREAD_FIELDS = 'id,title,created_at,updated_at,revision';
const PAGE_SIZE = 100;

function toThread(row) {
  return {
    id: row.id,
    title: row.title,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
    messageCount: row.revision * 2,
  };
}

async function readPages(query, signal) {
  const rows = [];
  for (let offset = 0; ; offset += PAGE_SIZE) {
    const result = await query().range(offset, offset + PAGE_SIZE - 1).abortSignal(signal);
    if (result.error) throw result.error;
    rows.push(...result.data);
    if (result.data.length < PAGE_SIZE) return rows;
  }
}

export function useCloudThreads(ownerId) {
  const [threads, setThreads] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [snapshot, setSnapshot] = useState(null);
  const [loading, setLoading] = useState(Boolean(ownerId));
  const [historyError, setHistoryError] = useState(null);
  const [refresh, setRefresh] = useState(0);
  const retryHistory = useCallback(() => setRefresh((version) => version + 1), []);
  const active = threads.find((thread) => thread.id === selectedId) || threads[0];
  const activeThreadId = active?.id || null;

  useEffect(() => {
    if (!ownerId) return;
    const controller = new AbortController();
    setLoading(true);
    setHistoryError(null);
    readPages(() => supabase.from('jurista_chat_threads').select(THREAD_FIELDS)
      .eq('owner_id', ownerId).order('updated_at', { ascending: false }).order('id'),
    controller.signal)
      .then((rows) => {
        if (!controller.signal.aborted) setThreads(rows.map(toThread));
      })
      .catch(() => {
        if (!controller.signal.aborted) setHistoryError('Could not load your saved chats.');
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, [ownerId, refresh]);

  useEffect(() => {
    if (!ownerId) return;
    window.addEventListener('focus', retryHistory);
    return () => window.removeEventListener('focus', retryHistory);
  }, [ownerId, retryHistory]);

  const activeMessageCount = active?.messageCount;
  useEffect(() => {
    if (!ownerId || !activeThreadId) return;
    const controller = new AbortController();
    readPages(() => supabase.from('jurista_chat_messages').select('id,role,content,metadata,created_at')
      .eq('thread_id', activeThreadId).order('id'), controller.signal)
      .then((rows) => {
        if (controller.signal.aborted) return;
        setSnapshot({
          id: activeThreadId,
          messages: rows.map((row) => ({
            id: row.id, role: row.role, content: row.content,
            metadata: row.metadata, timestamp: row.created_at,
          })),
        });
      })
      .catch(() => {
        if (!controller.signal.aborted) setHistoryError('Could not restore the messages for this chat.');
      });
    return () => controller.abort();
  }, [ownerId, activeThreadId, activeMessageCount, refresh]);

  const createThread = useCallback(async (title = 'New Chat') => {
    setHistoryError(null);
    const { data, error } = await supabase.from('jurista_chat_threads')
      .insert({ owner_id: ownerId, title }).select(THREAD_FIELDS).single();
    if (error) {
      setHistoryError('Could not create a saved chat.');
      return null;
    }
    const thread = toThread(data);
    setThreads((previous) => [thread, ...previous]);
    setSelectedId(thread.id);
    retryHistory();
    return thread;
  }, [ownerId, retryHistory]);

  const renameThread = useCallback(async (id, title) => {
    setHistoryError(null);
    const { error } = await supabase.from('jurista_chat_threads').update({ title })
      .eq('owner_id', ownerId).eq('id', id);
    if (error) {
      setHistoryError('Could not rename this saved chat.');
      return;
    }
    retryHistory();
  }, [ownerId, retryHistory]);

  const deleteThread = useCallback(async (id) => {
    setHistoryError(null);
    const { error } = await supabase.from('jurista_chat_threads').delete()
      .eq('owner_id', ownerId).eq('id', id);
    if (error) {
      setHistoryError('Could not delete this saved chat.');
      return;
    }
    setThreads((previous) => previous.filter((thread) => thread.id !== id));
    setSnapshot((previous) => previous?.id === id ? null : previous);
    retryHistory();
  }, [ownerId, retryHistory]);

  const sendSavedMessage = useCallback(async (id, query, document, searchEnabled) => {
    const { data: { session }, error } = await supabase.auth.getSession();
    if (error || session?.user.id !== ownerId) {
      throw new Error('Sign in again to send a message in your saved chat.');
    }
    const thread = id ? { id } : await createThread();
    if (!thread) throw new Error('Could not create a saved chat. Please try again.');
    try {
      await api.sendSavedMessage({
        thread_id: thread.id,
        turn_id: crypto.randomUUID(),
        query,
        mode: document ? 'document' : searchEnabled ? 'force_search' : 'intelligent',
        ...(document ? { context: document.text } : {}),
      }, session.access_token);
    } finally {
      // A response can be lost after the turn commits. Read the saved state
      // after both outcomes rather than writing an optimistic duplicate.
      retryHistory();
    }
  }, [ownerId, createThread, retryHistory]);

  const activeThread = active
    ? { ...active, messages: snapshot?.id === active.id ? snapshot.messages : [] }
    : null;

  return {
    threads,
    activeThread,
    activeThreadId,
    setActiveThreadId: setSelectedId,
    createThread,
    renameThread,
    deleteThread,
    sendSavedMessage,
    historyLoading: loading || Boolean(active?.messageCount && snapshot?.id !== activeThreadId && !historyError),
    historyError,
    retryHistory,
  };
}
