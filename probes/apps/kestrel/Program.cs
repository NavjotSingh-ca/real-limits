var b = WebApplication.CreateBuilder(args); b.Logging.ClearProviders();
if (Environment.GetEnvironmentVariable("RAISED") != null) {
  b.WebHost.ConfigureKestrel(o => { o.Limits.MaxRequestBodySize = 1L << 30; o.Limits.MaxRequestLineSize = 65536; o.Limits.MaxRequestHeadersTotalSize = 1 << 20; o.Limits.MaxRequestHeaderCount = 1000; });
  b.Services.Configure<Microsoft.AspNetCore.Http.Features.FormOptions>(o => { o.ValueCountLimit = 10000; o.ValueLengthLimit = 100 << 20; o.KeyLengthLimit = 65536; });
  b.Services.ConfigureHttpJsonOptions(o => o.SerializerOptions.MaxDepth = 500);
}
var app = b.Build();
app.MapPost("/form", async (HttpRequest r) => { var f = await r.ReadFormAsync(); return Results.Json(new { size = f["a"].ToString().Length, keys = f.Count, name = f.Keys.Select(k => k.Length).DefaultIfEmpty(0).Max(), file = f.Files.Count > 0 ? f.Files[0].Length : 0 }); });
app.MapPost("/json", (System.Text.Json.JsonElement e) => Results.Json(new { size = 1 }));
app.MapFallback(async c => {
  long body = 0; var buf = new byte[1 << 20]; int k; while ((k = await c.Request.Body.ReadAsync(buf)) > 0) body += k;
  long pad = 0, n = 0, x = 0; foreach (var h in c.Request.Headers) { var key = h.Key.ToLower(); var l = h.Value.ToString().Length; if (key.StartsWith("x-pad")) pad += l; if (key.StartsWith("x-n")) n++; if (key == "x-test") x = l; }
  var o = $"{{\"url\":{(c.Request.Path + c.Request.QueryString.ToString()).Length},\"x\":{x},\"pad\":{pad},\"n\":{n},\"body\":{body}}}";
  c.Response.ContentType = "application/json"; c.Response.ContentLength = o.Length; await c.Response.WriteAsync(o); });
app.Run("http://127.0.0.1:" + Environment.GetEnvironmentVariable("PORT"));
