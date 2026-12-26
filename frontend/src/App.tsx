import { useCallback, useEffect, useState, type FormEvent } from "react";

import {
  createThought,
  deleteThought,
  listThoughts,
  updateThought,
  type Thought,
  type ThoughtInput,
} from "./api";
import { AuthProvider, useAuth } from "./auth";

type AuthMode = "sign-in" | "sign-up" | "reset";

function AuthScreen() {
  const { signIn, signUp, resetPassword } = useAuth();
  const [mode, setMode] = useState<AuthMode>("sign-in");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setMessage("");
    setSubmitting(true);

    try {
      if (mode === "sign-in") {
        await signIn(email, password);
      } else if (mode === "sign-up") {
        await signUp(email, password);
        setMessage("Check your email to confirm your account.");
      } else {
        await resetPassword(email);
        setMessage("Check your email for a password reset link.");
      }
    } catch (authError) {
      setError(
        authError instanceof Error
          ? authError.message
          : "Authentication failed.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="auth-shell">
      <section className="auth-card">
        <p className="eyebrow">Thought Museum</p>
        <h1>
          {mode === "sign-in"
            ? "Welcome back"
            : mode === "sign-up"
              ? "Create your account"
              : "Reset your password"}
        </h1>
        <form onSubmit={handleSubmit}>
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </label>
          {mode !== "reset" && (
            <label>
              Password
              <input
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                minLength={6}
                required
              />
            </label>
          )}
          {error && <p className="alert error">{error}</p>}
          {message && <p className="alert success">{message}</p>}
          <button type="submit" disabled={submitting}>
            {submitting
              ? "Please wait..."
              : mode === "sign-in"
                ? "Sign in"
                : mode === "sign-up"
                  ? "Sign up"
                  : "Send reset link"}
          </button>
        </form>
        <div className="auth-actions">
          {mode !== "sign-in" && (
            <button type="button" onClick={() => setMode("sign-in")}>
              Back to sign in
            </button>
          )}
          {mode !== "sign-up" && (
            <button type="button" onClick={() => setMode("sign-up")}>
              Create account
            </button>
          )}
          {mode !== "reset" && (
            <button type="button" onClick={() => setMode("reset")}>
              Forgot password
            </button>
          )}
        </div>
      </section>
    </main>
  );
}

function ThoughtForm({
  initial,
  submitLabel,
  onSubmit,
  onCancel,
}: {
  initial?: ThoughtInput;
  submitLabel: string;
  onSubmit: (thought: ThoughtInput) => Promise<void>;
  onCancel?: () => void;
}) {
  const [title, setTitle] = useState(initial?.title ?? "");
  const [content, setContent] = useState(initial?.content ?? "");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      await onSubmit({ title, content });
    } catch (submitError) {
      setError(
        submitError instanceof Error
          ? submitError.message
          : "Could not save the thought.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className="thought-form" onSubmit={handleSubmit}>
      <label>
        Title
        <input
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          maxLength={200}
          required
        />
      </label>
      <label>
        Thought
        <textarea
          value={content}
          onChange={(event) => setContent(event.target.value)}
          maxLength={10_000}
          rows={5}
          required
        />
      </label>
      {error && <p className="alert error">{error}</p>}
      <div className="form-actions">
        <button type="submit" disabled={submitting}>
          {submitting ? "Saving..." : submitLabel}
        </button>
        {onCancel && (
          <button type="button" className="secondary" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}

function Dashboard() {
  const { session, signOut } = useAuth();
  const accessToken = session?.access_token;
  const [thoughts, setThoughts] = useState<Thought[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [authError, setAuthError] = useState("");
  const [editingId, setEditingId] = useState<number | null>(null);

  const loadThoughts = useCallback(async () => {
    if (!accessToken) {
      return;
    }
    setLoading(true);
    setError("");
    try {
      setThoughts(await listThoughts(accessToken));
    } catch (loadError) {
      setError(
        loadError instanceof Error
          ? loadError.message
          : "Could not load thoughts.",
      );
    } finally {
      setLoading(false);
    }
  }, [accessToken]);

  useEffect(() => {
    void loadThoughts();
  }, [loadThoughts]);

  async function handleCreate(input: ThoughtInput) {
    if (!accessToken) {
      throw new Error("Your session has expired.");
    }
    const created = await createThought(accessToken, input);
    setThoughts((current) => [...current, created]);
  }

  async function handleUpdate(thoughtId: number, input: ThoughtInput) {
    if (!accessToken) {
      throw new Error("Your session has expired.");
    }
    const updated = await updateThought(accessToken, thoughtId, input);
    setThoughts((current) =>
      current.map((thought) =>
        thought.id === thoughtId ? updated : thought,
      ),
    );
    setEditingId(null);
  }

  async function handleDelete(thoughtId: number) {
    if (!window.confirm("Delete this thought?")) {
      return;
    }

    async function handleSignOut() {
      setAuthError("");
      try {
        await signOut();
      } catch (signOutError) {
        setAuthError(
          signOutError instanceof Error
            ? signOutError.message
            : "Could not sign out.",
        );
      }
    }
    setActionError("");
    try {
      if (!accessToken) {
        throw new Error("Your session has expired.");
      }
      await deleteThought(accessToken, thoughtId);
      setThoughts((current) =>
        current.filter((thought) => thought.id !== thoughtId),
      );
    } catch (deleteError) {
      setActionError(
        deleteError instanceof Error
          ? deleteError.message
          : "Could not delete the thought.",
      );
    }
  }

  return (
    <main className="dashboard">
      <header>
        <div>
          <p className="eyebrow">Thought Museum</p>
          <h1>Your thoughts</h1>
          <p>{session?.user.email}</p>
        </div>
        <button
          type="button"
          className="secondary"
          onClick={() => void handleSignOut()}
        >
          Sign out
        </button>
      </header>
      {authError && <p className="alert error">{authError}</p>}

      <section className="panel">
        <h2>Add a thought</h2>
        <ThoughtForm submitLabel="Create thought" onSubmit={handleCreate} />
      </section>

      <section className="panel">
        <h2>Saved thoughts</h2>
        {actionError && <p className="alert error">{actionError}</p>}
        {loading && <p className="state">Loading your thoughts...</p>}
        {!loading && error && (
          <div className="state error">
            <p>{error}</p>
            <button type="button" onClick={() => void loadThoughts()}>
              Try again
            </button>
          </div>
        )}
        {!loading && !error && thoughts.length === 0 && (
          <p className="state">No thoughts yet. Create your first one above.</p>
        )}
        {!loading &&
          !error &&
          thoughts.map((thought) =>
            editingId === thought.id ? (
              <ThoughtForm
                key={thought.id}
                initial={thought}
                submitLabel="Save changes"
                onSubmit={(input) => handleUpdate(thought.id, input)}
                onCancel={() => setEditingId(null)}
              />
            ) : (
              <article className="thought-card" key={thought.id}>
                <h3>{thought.title}</h3>
                <p>{thought.content}</p>
                <small>
                  Edited {new Date(thought.edited_at).toLocaleString()}
                </small>
                <div className="card-actions">
                  <button
                    type="button"
                    onClick={() => setEditingId(thought.id)}
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    className="danger"
                    onClick={() => void handleDelete(thought.id)}
                  >
                    Delete
                  </button>
                </div>
              </article>
            ),
          )}
      </section>
    </main>
  );
}

function AppShell() {
  const { session, loading } = useAuth();

  if (loading) {
    return <p className="state">Loading session...</p>;
  }
  return session ? <Dashboard /> : <AuthScreen />;
}

export default function App() {
  return (
    <AuthProvider>
      <AppShell />
    </AuthProvider>
  );
}
