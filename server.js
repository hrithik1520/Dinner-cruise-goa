// Zero-dependency static server for Hostinger Node.js hosting.
// Mirrors .htaccess: 404 page, gzip, long cache for assets, security headers.
const http = require("http");
const fs = require("fs");
const path = require("path");
const zlib = require("zlib");

const ROOT = __dirname;
const PORT = process.env.PORT || 3000;

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".xml": "application/xml; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".svg": "image/svg+xml",
  ".webp": "image/webp",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".ico": "image/x-icon",
  ".woff2": "font/woff2",
};
const COMPRESS = new Set([".html", ".css", ".js", ".json", ".xml", ".txt", ".svg"]);
const LONG_CACHE = new Set([".webp", ".jpg", ".jpeg", ".png", ".woff2", ".css", ".js"]);
// Never serve source/config files or dotfiles (.git, .htaccess, ...).
const BLOCKED = /(^|\/)\.|\.(py|md|pyc)$|^\/(package(-lock)?\.json|server\.js)$|__pycache__|node_modules/;

function send(req, res, status, file) {
  const ext = path.extname(file).toLowerCase();
  const headers = {
    "Content-Type": TYPES[ext] || "application/octet-stream",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Cache-Control": LONG_CACHE.has(ext) ? "public, max-age=31536000, immutable" : "no-cache",
  };
  let body = fs.readFileSync(file);
  if (COMPRESS.has(ext) && /\bgzip\b/.test(req.headers["accept-encoding"] || "")) {
    body = zlib.gzipSync(body);
    headers["Content-Encoding"] = "gzip";
    headers["Vary"] = "Accept-Encoding";
  }
  headers["Content-Length"] = body.length;
  res.writeHead(status, headers);
  res.end(req.method === "HEAD" ? undefined : body);
}

function notFound(req, res) {
  send(req, res, 404, path.join(ROOT, "404.html"));
}

http
  .createServer((req, res) => {
    if (req.method !== "GET" && req.method !== "HEAD") {
      res.writeHead(405, { Allow: "GET, HEAD" });
      return res.end();
    }
    let url;
    try {
      url = decodeURIComponent(new URL(req.url, "http://x").pathname);
    } catch {
      return notFound(req, res);
    }
    if (url.includes("\0") || BLOCKED.test(url)) return notFound(req, res);

    const file = path.join(ROOT, path.normalize(url));
    if (!file.startsWith(ROOT)) return notFound(req, res);

    let stat;
    try {
      stat = fs.statSync(file);
    } catch {
      return notFound(req, res);
    }
    if (stat.isDirectory()) {
      // /faq -> /faq/ (same as Apache's DirectorySlash)
      if (!url.endsWith("/")) {
        const q = req.url.indexOf("?");
        res.writeHead(301, { Location: url + "/" + (q >= 0 ? req.url.slice(q) : "") });
        return res.end();
      }
      const index = path.join(file, "index.html");
      return fs.existsSync(index) ? send(req, res, 200, index) : notFound(req, res);
    }
    send(req, res, 200, file);
  })
  .listen(PORT, () => console.log(`Cruise Goa running on port ${PORT}`));
