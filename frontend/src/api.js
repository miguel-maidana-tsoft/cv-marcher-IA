// Central place for the backend base URL. Defaults to the local backend;
// override with VITE_API_URL (.env.development) when needed.
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
