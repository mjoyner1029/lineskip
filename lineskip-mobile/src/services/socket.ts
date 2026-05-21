import { io, Socket } from 'socket.io-client';
import * as SecureStore from 'expo-secure-store';
import { Config } from '../constants/config';

let socket: Socket | null = null;

export const connectSocket = async (): Promise<Socket> => {
  if (socket?.connected) return socket;

  const token = await SecureStore.getItemAsync('auth_token');

  socket = io(Config.SOCKET_URL, {
    auth: { token },
    transports: ['websocket'],
    reconnection: true,
    reconnectionAttempts: 10,
    reconnectionDelay: 2000,
  });

  socket.on('connect', () => {
    console.log('Socket connected');
  });

  socket.on('disconnect', (reason) => {
    console.log('Socket disconnected:', reason);
  });

  socket.on('connect_error', (error) => {
    console.error('Socket connection error:', error.message);
  });

  return socket;
};

export const getSocket = (): Socket | null => socket;

export const disconnectSocket = () => {
  if (socket) {
    socket.disconnect();
    socket = null;
  }
};

export const joinJobRoom = (jobId: number) => {
  socket?.emit('join_job', { job_id: jobId });
};

export const leaveJobRoom = (jobId: number) => {
  socket?.emit('leave_job', { job_id: jobId });
};

export const emitWorkerLocation = (jobId: number, lat: number, lng: number) => {
  socket?.emit('worker_location', { job_id: jobId, lat, lng });
};
