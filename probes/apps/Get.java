import java.net.*; import java.net.http.*;
public class Get { public static void main(String[] a) throws Exception {
  try { if (a[0].equals("client")) {
      var c = HttpClient.newBuilder().followRedirects(HttpClient.Redirect.NORMAL).build();
      var r = c.send(HttpRequest.newBuilder(URI.create(a[1])).build(), HttpResponse.BodyHandlers.ofString());
      System.out.println("GOT " + r.statusCode() + " " + r.headers().firstValue("x-big").orElse("").length() + " " + r.headers().map().size() + " " + r.body().length());
    } else {
      var c = (HttpURLConnection) new URL(a[1]).openConnection(); int s = c.getResponseCode(); String b = c.getHeaderField("X-Big");
      System.out.println("GOT " + s + " " + (b == null ? 0 : b.length()) + " " + (c.getHeaderFields().size() - 1) + " " + new String(c.getInputStream().readAllBytes()).length()); }
  } catch (Exception e) { System.out.println("FAIL " + e); } } }
