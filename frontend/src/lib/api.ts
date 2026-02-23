export type ApiState<T> = { data?: T; error?: string };

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function fetchJson<T>(path: string): Promise<ApiState<T>> {
  try {
    const response = await fetch(`${API_URL}${path}`, { cache: 'no-store' });
    if (!response.ok) {
      return { error: `HTTP ${response.status}` };
    }
    return { data: (await response.json()) as T };
  } catch {
    return { error: 'Network unavailable. Showing simulated intelligence stream.' };
  }
}
