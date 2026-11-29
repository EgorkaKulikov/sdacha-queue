import { useCallback, useEffect, useState } from "react";
import { api, setCurrentUser, type Assignment, type User } from "./api/client";
import { fmtTime } from "./format";
import { Student } from "./Student";
import { TeacherDay } from "./TeacherDay";
import { IconSprite } from "./ui";

const ROLE_LABEL: Record<User["role"], string> = { student: "студент", assistant: "ассистент", teacher: "преподаватель" };
const STORAGE_KEY = "sdacha.userId";

/** Учебный вход (D-12): выбор пользователя из GET /api/users, без пароля. */
export function App() {
  const [users, setUsers] = useState<User[]>([]);
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [me, setMe] = useState<User | null>(null);
  const [serverTime, setServerTime] = useState<Date | null>(null);

  useEffect(() => {
    void api.GET("/api/users").then(({ data }) => {
      if (!data) return;
      setUsers(data);
      const saved = localStorage.getItem(STORAGE_KEY);
      const found = data.find((u) => u.id === saved);
      if (found) login(found);
    });
  }, []);

  function login(u: User | null) {
    setCurrentUser(u?.id ?? null);
    if (u) localStorage.setItem(STORAGE_KEY, u.id);
    else localStorage.removeItem(STORAGE_KEY);
    setMe(u);
    if (u) void api.GET("/api/assignments").then(({ data }) => data && setAssignments(data));
  }

  const onServerTime = useCallback((t: Date | null) => setServerTime(t), []);

  return (
    <>
      <IconSprite />
      <a className="skip-link" href="#content">К содержанию</a>
      <header className="topbar">
        <div className="topbar__in">
          <div className="brand">
            <span className="brand__mark" aria-hidden="true" />
            Очередь на сдачу
          </div>
          {me && (
            <div className="whoami">
              {serverTime && (
                <span className="server-time" data-testid="server-time">
                  Время сервера: <span className="num">{fmtTime(serverTime)}</span> МСК
                </span>
              )}
              <span>{me.name}</span>
              <span className="role-tag">{ROLE_LABEL[me.role]}</span>
              <button type="button" className="small link-button" onClick={() => login(null)}>
                Сменить пользователя
              </button>
            </div>
          )}
        </div>
      </header>

      {!me && (
        <main id="content" className="page">
          <div className="page__head">
            <h1>Кто вы?</h1>
            <p className="muted">Учебный вход без пароля: выберите пользователя.</p>
          </div>
          <div className="panel stack" style={{ maxWidth: 480 }}>
            {users.map((u) => (
              <button key={u.id} type="button" className="btn btn--secondary btn--block" onClick={() => login(u)}>
                {u.name} · {ROLE_LABEL[u.role]}
              </button>
            ))}
          </div>
        </main>
      )}

      {me?.role === "student" && assignments.length > 0 && (
        <Student key={me.id} me={me} users={users} assignments={assignments} onServerTime={onServerTime} />
      )}
      {me && me.role !== "student" && <TeacherDay key={me.id} me={me} users={users} onServerTime={onServerTime} />}
    </>
  );
}
