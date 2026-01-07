import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { io, Socket } from 'socket.io-client';
import { useAuth } from './AuthContext';

interface WebSocketContextType {
  socket: Socket | null;
  isConnected: boolean;
  joinConversation: (conversationId: string) => void;
  leaveConversation: (conversationId: string) => void;
  sendMessage: (data: { conversationId: string; message: string; type?: string }) => void;
  sendTypingIndicator: (conversationId: string, isTyping: boolean) => void;
  onMessage: (callback: (data: any) => void) => void;
  onTyping: (callback: (data: any) => void) => void;
  onUserStatus: (callback: (data: any) => void) => void;
  offMessage: (callback: (data: any) => void) => void;
  offTyping: (callback: (data: any) => void) => void;
  offUserStatus: (callback: (data: any) => void) => void;
}

const WebSocketContext = createContext<WebSocketContextType | undefined>(undefined);

export const useWebSocket = () => {
  const context = useContext(WebSocketContext);
  if (context === undefined) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
};

interface WebSocketProviderProps {
  children: ReactNode;
}

export const WebSocketProvider: React.FC<WebSocketProviderProps> = ({ children }) => {
  const [socket, setSocket] = useState<Socket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const { isAuthenticated, token } = useAuth();

  useEffect(() => {
    if (isAuthenticated && token) {
      // Initialize WebSocket connection
      const newSocket = io(process.env.REACT_APP_WS_URL || 'ws://localhost:8000', {
        auth: {
          token: token,
        },
        transports: ['websocket', 'polling'],
      });

      newSocket.on('connect', () => {
        console.log('WebSocket connected');
        setIsConnected(true);
      });

      newSocket.on('disconnect', () => {
        console.log('WebSocket disconnected');
        setIsConnected(false);
      });

      newSocket.on('error', (error) => {
        console.error('WebSocket error:', error);
      });

      setSocket(newSocket);

      return () => {
        newSocket.disconnect();
      };
    } else {
      if (socket) {
        socket.disconnect();
        setSocket(null);
        setIsConnected(false);
      }
    }
  }, [isAuthenticated, token]);

  const joinConversation = (conversationId: string) => {
    if (socket) {
      socket.emit('join_conversation', { conversation_id: conversationId });
    }
  };

  const leaveConversation = (conversationId: string) => {
    if (socket) {
      socket.emit('leave_conversation', { conversation_id: conversationId });
    }
  };

  const sendMessage = (data: { conversationId: string; message: string; type?: string }) => {
    if (socket) {
      socket.emit('send_message', {
        conversation_id: data.conversationId,
        content: data.message,
        type: data.type || 'text',
      });
    }
  };

  const sendTypingIndicator = (conversationId: string, isTyping: boolean) => {
    if (socket) {
      socket.emit('typing_indicator', {
        conversation_id: conversationId,
        is_typing: isTyping,
      });
    }
  };

  const onMessage = (callback: (data: any) => void) => {
    if (socket) {
      socket.on('new_message', callback);
    }
  };

  const onTyping = (callback: (data: any) => void) => {
    if (socket) {
      socket.on('typing_indicator', callback);
    }
  };

  const onUserStatus = (callback: (data: any) => void) => {
    if (socket) {
      socket.on('user_status', callback);
    }
  };

  const offMessage = (callback: (data: any) => void) => {
    if (socket) {
      socket.off('new_message', callback);
    }
  };

  const offTyping = (callback: (data: any) => void) => {
    if (socket) {
      socket.off('typing_indicator', callback);
    }
  };

  const offUserStatus = (callback: (data: any) => void) => {
    if (socket) {
      socket.off('user_status', callback);
    }
  };

  const value: WebSocketContextType = {
    socket,
    isConnected,
    joinConversation,
    leaveConversation,
    sendMessage,
    sendTypingIndicator,
    onMessage,
    onTyping,
    onUserStatus,
    offMessage,
    offTyping,
    offUserStatus,
  };

  return <WebSocketContext.Provider value={value}>{children}</WebSocketContext.Provider>;
};