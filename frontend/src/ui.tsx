import type { ReactNode } from "react";
import type { BannerView } from "./view";

/** Иконки дизайн-кита (design/screens/*.html), одной SVG-спрайтой. */
export function IconSprite() {
  return (
    <svg width="0" height="0" style={{ position: "absolute" }} aria-hidden="true">
      <symbol id="i-check" viewBox="0 0 16 16">
        <path d="M3 8.5l3 3 7-7" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
      </symbol>
      <symbol id="i-lock" viewBox="0 0 16 16">
        <rect x="3.5" y="7" width="9" height="6.5" rx="1.5" fill="none" stroke="currentColor" strokeWidth="1.6" />
        <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" fill="none" stroke="currentColor" strokeWidth="1.6" />
      </symbol>
      <symbol id="i-alert" viewBox="0 0 24 24">
        <path d="M12 3l9.5 17h-19z" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" />
        <path d="M12 10v4.5M12 17.2v.3" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      </symbol>
      <symbol id="i-info" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeWidth="1.8" />
        <path d="M12 11v6M12 7.5v.3" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      </symbol>
      <symbol id="i-clock" viewBox="0 0 16 16">
        <circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" strokeWidth="1.6" />
        <path d="M8 4.5V8l2.5 1.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
      </symbol>
      <symbol id="i-x" viewBox="0 0 16 16">
        <path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      </symbol>
    </svg>
  );
}

export function Icon({ id }: { id: "check" | "lock" | "alert" | "info" | "clock" | "x" }) {
  return (
    <svg aria-hidden="true">
      <use href={`#i-${id}`} />
    </svg>
  );
}

export function Banner({ view, children, id }: { view: BannerView; children?: ReactNode; id?: string }) {
  return (
    <div className={`banner banner--${view.kind}`} role={view.kind === "success" ? "status" : "alert"} id={id} data-testid="banner">
      <svg className="banner__icon" aria-hidden="true">
        <use href={view.kind === "success" ? "#i-check" : view.kind === "info" ? "#i-info" : "#i-alert"} />
      </svg>
      <p className="banner__title">{view.title}</p>
      {view.body && <p className="banner__body">{view.body}</p>}
      {children && <div className="banner__actions">{children}</div>}
      {view.reference && <p className="banner__code">{view.reference}</p>}
    </div>
  );
}
