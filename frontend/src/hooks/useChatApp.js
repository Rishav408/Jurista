import { useMemo } from 'react';
import api from '../lib/api';
import { useThemeContext } from '../contexts/ThemeContext';
import { useThreads } from './useThreads';
import { useCloudThreads } from './useCloudThreads';
import { useChat } from './useChat';
import { useConnection, CONNECTION_STATE } from './useConnection';

/**
 * Aggregates every piece of chat state the app needs. Mounted once by
 * ChatContext so pages and components consume a single, consistent source.
 */
export function useChatApp(session) {
  // Reuse the root theme instance so the chat workspace toggle and the
  // marketing navbar toggle control the same single source of truth.
  const theme = useThemeContext();
  const guestThreads = useThreads(!session);
  const savedThreads = useCloudThreads(session?.user.id);
  const threadsApi = session ? savedThreads : guestThreads;
  const chatApi = useChat({
    activeThreadId: threadsApi.activeThreadId,
    getThread: threadsApi.getThread,
    pushUserMessage: threadsApi.pushUserMessage,
    appendMessages: threadsApi.appendMessages,
    sendSavedMessage: threadsApi.sendSavedMessage,
    historyLoading: threadsApi.historyLoading,
    historyError: threadsApi.historyError,
  });
  const connection = useConnection();

  const startNewThread = useMemo(
    () => (prompt) => {
      const thread = threadsApi.createThread('New Chat');
      chatApi.clearError();
      return thread;
    },
    [threadsApi, chatApi]
  );

  /** Delete a thread — also clears backend memory, mirroring legacy behavior. */
  const deleteThreadWithMemory = useMemo(
    () =>
      async (threadId) => {
        if (session) return threadsApi.deleteThread(threadId);
        try {
          await api.clearMemory(threadId);
        } catch (error) {
          console.warn('Failed to clear backend memory:', error);
        }
        await threadsApi.deleteThread(threadId);
      },
    [threadsApi, session]
  );

  return { theme, ...threadsApi, ...chatApi, session, connection, startNewThread, deleteThreadWithMemory };
}

export { CONNECTION_STATE };
export default useChatApp;
