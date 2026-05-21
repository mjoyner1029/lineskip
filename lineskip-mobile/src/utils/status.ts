import { JobStatus } from '../types';
import { Colors } from '../constants/colors';

export const getStatusColor = (status: JobStatus): string => {
  const map: Record<JobStatus, string> = {
    open: Colors.statusOpen,
    accepted: Colors.statusAccepted,
    en_route: Colors.statusEnRoute,
    checked_in: Colors.statusCheckedIn,
    in_line: Colors.statusInLine,
    handoff_ready: Colors.statusHandoffReady,
    completed: Colors.statusCompleted,
    cancelled: Colors.statusCancelled,
    disputed: Colors.error,
  };
  return map[status] || Colors.textSecondary;
};

export const getStatusLabel = (status: JobStatus): string => {
  const map: Record<JobStatus, string> = {
    open: 'Open',
    accepted: 'Accepted',
    en_route: 'En Route',
    checked_in: 'Checked In',
    in_line: 'In Line',
    handoff_ready: 'Handoff Ready',
    completed: 'Completed',
    cancelled: 'Cancelled',
    disputed: 'Disputed',
  };
  return map[status] || status;
};

export const getLineTypeLabel = (lineType: string): string => {
  const map: Record<string, string> = {
    dmv: 'DMV',
    restaurant: 'Restaurant',
    event: 'Event',
    retail: 'Retail',
    other: 'Other',
  };
  return map[lineType] || lineType;
};

export const getLineTypeIcon = (lineType: string): string => {
  const map: Record<string, string> = {
    dmv: 'document-text',
    restaurant: 'restaurant',
    event: 'ticket',
    retail: 'cart',
    other: 'ellipsis-horizontal',
  };
  return map[lineType] || 'ellipsis-horizontal';
};
