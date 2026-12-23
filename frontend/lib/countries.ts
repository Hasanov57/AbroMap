// Browsers do not ship Azerbaijani region names: Intl.DisplayNames(["az"]) answers in English.
// Keep these in step with name_az in backend/data/countries.json.
const AZ_NAMES: Record<string, string> = {
  DE: "Almaniya",
  IT: "İtaliya",
  HU: "Macarıstan",
  FR: "Fransa",
  ES: "İspaniya",
  PT: "Portuqaliya",
  NL: "Niderland",
  BE: "Belçika",
  AT: "Avstriya",
  CH: "İsveçrə",
  PL: "Polşa",
  CZ: "Çexiya",
  SK: "Slovakiya",
  SI: "Sloveniya",
  HR: "Xorvatiya",
  RO: "Rumıniya",
  BG: "Bolqarıstan",
  GR: "Yunanıstan",
  CY: "Kipr",
  MT: "Malta",
  SE: "İsveç",
  NO: "Norveç",
  DK: "Danimarka",
  FI: "Finlandiya",
  IS: "İslandiya",
  IE: "İrlandiya",
  GB: "Birləşmiş Krallıq",
  EE: "Estoniya",
  LV: "Latviya",
  LT: "Litva",
  LU: "Lüksemburq",
  AL: "Albaniya",
  RS: "Serbiya",
  ME: "Monteneqro",
  MK: "Şimali Makedoniya",
  BA: "Bosniya və Herseqovina",
  XK: "Kosovo",
  MD: "Moldova",
  UA: "Ukrayna",
  BY: "Belarus",
  TR: "Türkiyə",
  AD: "Andorra",
  MC: "Monako",
  SM: "San-Marino",
  VA: "Vatikan",
  LI: "Lixtenşteyn",
  RU: "Rusiya",
  GE: "Gürcüstan",
  AM: "Ermənistan",
  AZ: "Azərbaycan",
  CN: "Çin",
  US: "Amerika Birləşmiş Ştatları",
};

export function countryName(code: string, locale: string): string {
  if (locale === "az" && AZ_NAMES[code]) return AZ_NAMES[code];
  try {
    return new Intl.DisplayNames([locale], { type: "region" }).of(code) || code;
  } catch {
    return code;
  }
}
