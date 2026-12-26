export interface Thought {
  id: number;
  title: string;
  content: string;
  created_at: string;
  edited_at: string;
}

export interface ThoughtInput {
  title: string;
  content: string;
}

const apiUrl = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request<T>(
  path: string,
  accessToken: string,
  init: RequestInit = {},
): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("Accept", "application/json");
  headers.set("Authorization", `Bearer ${accessToken}`);

  const response = await fetch(`${apiUrl}${path}`, {
    ...init,
    headers,
  });

  if (!response.ok) {
    let detail = `Request failed (${response.status}).`;
    try {
      const body = (await response.json()) as { detail?: string };
      detail = body.detail ?? detail;
    } catch {
      // Keep the status-based message when the response is not JSON.
    }
    throw new Error(detail);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export function listThoughts(accessToken: string) {
  return request<Thought[]>("/thoughts", accessToken);
}

export function createThought(
  accessToken: string,
  thought: ThoughtInput,
) {
  return request<Thought>("/thoughts", accessToken, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(thought),
  });
}

export function updateThought(
  accessToken: string,
  thoughtId: number,
  thought: ThoughtInput,
) {
  return request<Thought>(`/thoughts/${thoughtId}`, accessToken, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(thought),
  });
}

export function deleteThought(accessToken: string, thoughtId: number) {
  return request<void>(`/thoughts/${thoughtId}`, accessToken, {
    method: "DELETE",
  });
}
