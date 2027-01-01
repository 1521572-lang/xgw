// Synthetic resolver for the isolated inet namespace only. XGW uses HTTP/1.1 GET,
// Xray uses HTTP/2 POST. The test deliberately shares one address across the paths.
"use strict";
const fs = require("node:fs");
const http2 = require("node:http2");
const [cert, key, host, wan] = process.argv.slice(2);
const server = http2.createSecureServer({
  cert: fs.readFileSync(cert), key: fs.readFileSync(key), allowHTTP1: true,
});
server.on("request", (req, res) => {
  const url = new URL(req.url, "https://stand.test");
  const path = url.pathname;
  const client = req.socket.remoteAddress;
  const expected = path === "/vpn" ? host : wan;
  const bootstrap = path === "/bootstrap";
  if (!["/vpn", "/direct", "/bootstrap"].includes(path) || client !== expected ||
      (!bootstrap && req.httpVersionMajor !== 2)) {
    console.log("WRONG_PATH", path, client, req.httpVersionMajor);
    res.writeHead(403).end();
    return;
  }
  const chunks = [];
  req.on("data", chunk => chunks.push(chunk));
  req.on("end", () => {
    const query = req.method === "GET"
      ? Buffer.from(url.searchParams.get("dns") || "", "base64url") : Buffer.concat(chunks);
    let end = 12;
    while (end < query.length && query[end]) end += query[end] + 1;
    end += 5;
    if (end > query.length || query.readUInt16BE(4) !== 1) {
      res.writeHead(400).end();
      return;
    }
    const question = Buffer.from(query.subarray(0, end));
    const a = question.readUInt16BE(end - 4) === 1;
    question.writeUInt16BE(0x8180, 2);
    question.writeUInt16BE(a ? 1 : 0, 6);
    question.writeUInt32BE(0, 8);
    const ip = bootstrap ? host : path === "/vpn" ? "192.0.2.41" : "192.0.2.42";
    const answer = a ? Buffer.concat([question, Buffer.from("c00c000100010000001e0004", "hex"),
      Buffer.from(ip.split(".").map(Number))]) : question;
    console.log("DOH", path, req.httpVersionMajor);
    res.writeHead(200, {"content-type": "application/dns-message"}).end(answer);
  });
});
server.listen(8443, host, () => console.log("READY"));
