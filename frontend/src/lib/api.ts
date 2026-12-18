export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

export function getAuthHeaders(): HeadersInit {
  const token = localStorage.getItem('bitewise_token');
  return {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
}
