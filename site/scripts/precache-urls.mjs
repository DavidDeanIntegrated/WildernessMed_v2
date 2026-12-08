/** Pretty URLs for the static build, plus the index.html paths the server also
 *  has. Directory pages are cached at their trailing-slash URL because that is
 *  what navigation requests. */
export function precacheUrls(relativePaths) {
  const urls = new Set();
  for (const rel of relativePaths) {
    const url = `/${String(rel).split(/[\\/]/).filter(Boolean).join("/")}`;
    if (url === "/sw.js") continue;
    urls.add(url);
    if (url.endsWith("/index.html")) urls.add(url.slice(0, -"index.html".length));
  }
  return [...urls].sort();
}
