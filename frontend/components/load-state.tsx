"use client";
import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";

const SLOW_AFTER_MS = 5000;

/** Skeletons, plus an explanation once the wait is long enough to look broken. */
export function Loading({ cards = 1 }: { cards?: number }) {
  const common = useTranslations("common");
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    const timer = window.setTimeout(() => setSlow(true), SLOW_AFTER_MS);
    return () => window.clearTimeout(timer);
  }, []);
  return (
    <>
      <div role="status">
        {slow ? (
          <p className="note" style={{ marginBottom: 20 }}>{common("slowLoading")}</p>
        ) : (
          <span className="sr-only">{common("loading")}</span>
        )}
      </div>
      {cards > 1 ? (
        <div className="result-grid" aria-hidden="true">
          {Array.from({ length: cards }, (_, index) => <div className="skeleton" key={index} />)}
        </div>
      ) : (
        <div className="skeleton" aria-hidden="true" />
      )}
    </>
  );
}

export function LoadError({ onRetry }: { onRetry: () => void }) {
  const common = useTranslations("common");
  return (
    <div className="error row space-between" role="alert">
      <span>{common("error")}</span>
      <button type="button" className="button secondary small" onClick={onRetry}>
        {common("retry")}
      </button>
    </div>
  );
}
