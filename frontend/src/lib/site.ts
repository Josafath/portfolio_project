import { defaultLocale, locales, type Locale } from "@/i18n/config";

/** The official address, used for canonical URLs, the sitemap and link previews. */
export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL ?? "https://josafath-dev.vercel.app").replace(/\/$/, "");

/** The dance site, linked from the footer so each brand leads to the other. */
export const CRN_SITE_URL = "https://josafath-crn.vercel.app";

/**
 * Where a page lives in a language, e.g. ("en", "/projects/rollcall") -> "/en/projects/rollcall".
 * The Spanish home is "/" itself, not "/es": Google only takes the site's icon and name from "/".
 */
export function localePath(lang: Locale, path = "") {
  return lang === defaultLocale && !path ? "/" : `/${lang}${path}`;
}

/** Canonical and hreflang links for a path that exists in every language, e.g. "" or "/projects/rollcall". */
export function alternatesFor(lang: Locale, path = "") {
  return {
    canonical: localePath(lang, path),
    languages: Object.fromEntries([
      ...locales.map((l) => [l, localePath(l, path)]),
      ["x-default", localePath(defaultLocale, path)],
    ]),
  };
}
