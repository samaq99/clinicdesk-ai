"use client";

import { FormEvent, useState } from "react";

import { api, ApiError } from "./api";
import styles from "./page.module.css";

export default function Home() {
  const [token, setToken] = useState("");
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [slots, setSlots] = useState<string[]>([]);
  const [message, setMessage] = useState("");
  const [reply, setReply] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  // one place for "busy" and errors, so every button behaves the same
  async function run(action: () => Promise<void>) {
    setBusy(true);
    setNotice("");
    try {
      await action();
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) setToken("");
      setNotice(error instanceof Error ? error.message : "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }

  async function loadSlots() {
    const data = await api<{ slots: string[] }>("/slots");
    setSlots([...data.slots].sort());
  }

  function logIn(event: FormEvent) {
    event.preventDefault();
    run(async () => {
      const data = await api<{ access_token: string }>("/login", {
        body: { phone, password },
      });
      setToken(data.access_token);
      setPassword("");
      await loadSlots();
    });
  }

  function register() {
    run(async () => {
      await api("/register", { body: { full_name: fullName, phone, password } });
      setNotice("Registered. Now press Log in.");
    });
  }

  function book(slotId: string) {
    run(async () => {
      try {
        const data = await api<{ message: string }>("/book", {
          body: { slot_id: slotId },
          token,
        });
        setNotice(data.message);
      } finally {
        await loadSlots(); // also after a refusal: someone else may have taken it
      }
    });
  }

  function send(event: FormEvent) {
    event.preventDefault();
    run(async () => {
      setReply("");
      const data = await api<{ reply: string }>("/chat", {
        body: { message },
        token,
      });
      setReply(data.reply);
      setMessage("");
      await loadSlots();
    });
  }

  function logOut() {
    setToken("");
    setSlots([]);
    setReply("");
    setNotice("");
  }

  return (
    <main className={styles.main}>
      <h1>ClinicDesk</h1>
      <p className={styles.warning}>
        Demo with fake data only. In an emergency call 1122.
      </p>
      {notice && <p role="status">{notice}</p>}

      {!token ? (
        <form onSubmit={logIn} className={styles.card}>
          <label>
            Full name (only to register)
            <input value={fullName} onChange={(e) => setFullName(e.target.value)} />
          </label>
          <label>
            Phone
            <input required value={phone} onChange={(e) => setPhone(e.target.value)} />
          </label>
          <label>
            Password (8 or more characters)
            <input
              required
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          <button disabled={busy}>Log in</button>
          <button type="button" disabled={busy || !fullName} onClick={register}>
            Register
          </button>
        </form>
      ) : (
        <>
          <button onClick={logOut}>Log out</button>

          <section className={styles.card}>
            <h2>Free slots</h2>
            {slots.length === 0 && <p>No free slots.</p>}
            {slots.map((slot) => (
              <div key={slot} className={styles.row}>
                <span>{slot}</span>
                <button disabled={busy} onClick={() => book(slot)}>
                  Book
                </button>
              </div>
            ))}
          </section>

          <form onSubmit={send} className={styles.card}>
            <h2>Chat</h2>
            <input
              required
              maxLength={500}
              placeholder="What slots are free?"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
            />
            <button disabled={busy}>{busy ? "Please wait..." : "Send"}</button>
            {reply && <p className={styles.reply}>{reply}</p>}
          </form>
        </>
      )}
    </main>
  );
}
