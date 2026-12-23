"use client";
import { useTranslations } from "next-intl";
import type { Program } from "./types";

/** The published fee in its own currency, with an approximate EUR value when that differs. */
export function useTuition() {
  const common = useTranslations("common");
  return (program: Program): string => {
    const amount = program.tuition_amount ?? program.tuition_eur;
    if (amount === null || amount === undefined) return common("unknown");
    if (amount === 0) return common("tuitionFree");
    const currency = program.tuition_currency || "EUR";
    const period = program.tuition_period === "year" ? ` / ${common("perYear")}`
      : program.tuition_period === "program" ? ` / ${common("perProgram")}` : "";
    const euro = currency !== "EUR" && program.tuition_eur !== null
      ? ` (≈ €${program.tuition_eur.toLocaleString()})` : "";
    return currency === "EUR" ? `€${amount.toLocaleString()}${period}`
      : `${amount.toLocaleString()} ${currency}${period}${euro}`;
  };
}
