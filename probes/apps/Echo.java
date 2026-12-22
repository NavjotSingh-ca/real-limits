import java.io.*; import java.util.*; import com.sun.net.httpserver.*; import java.net.*;
public class Echo { public static void main(String[] a) throws Exception {
  var s = HttpServer.create(new InetSocketAddress("127.0.0.1", Integer.parseInt(System.getenv("PORT"))), 0);
  s.setExecutor(java.util.concurrent.Executors.newCachedThreadPool());
  s.createContext("/", e -> { long body = 0; byte[] b = new byte[1<<20]; int k; var in = e.getRequestBody(); while ((k = in.read(b)) > 0) body += k;
    long pad = 0, n = 0, x = 0; for (var h : e.getRequestHeaders().entrySet()) { String key = h.getKey().toLowerCase(); int l = h.getValue().get(0).length(); if (key.startsWith("x-pad")) pad += l; if (key.startsWith("x-n")) n++; if (key.equals("x-test")) x = l; }
    byte[] o = ("{\"url\":" + e.getRequestURI().toString().length() + ",\"x\":" + x + ",\"pad\":" + pad + ",\"n\":" + n + ",\"body\":" + body + "}").getBytes();
    e.getResponseHeaders().set("Content-Type", "application/json"); e.sendResponseHeaders(200, o.length); e.getResponseBody().write(o); e.close(); });
  s.start(); } }
