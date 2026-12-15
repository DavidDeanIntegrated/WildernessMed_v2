// The GitHub Pages build lives under a repository prefix. Vercel owns the origin.
export const onVercel = process.env.WMED_TARGET === "vercel";
export const siteBase = onVercel ? "" : "/WildernessMed_v2";
export const outputDir = onVercel ? "dist" : "../docs";
