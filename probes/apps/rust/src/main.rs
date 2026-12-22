// Small apps for the Rust web frameworks and reqwest, with nothing configured.
// Usage: PORT=... limits axum|actix|rocket    or: limits get <url>
// RAISED=1 runs the same app with its limits raised, to test that the fix works.

use serde_json::{Value, json};

fn port() -> u16 {
    std::env::var("PORT").unwrap().parse().unwrap()
}
fn raised() -> bool {
    std::env::var("RAISED").is_ok()
}

/// What reached the app, in the same shape as every other test app here.
fn seen<'a>(url: &str, headers: impl Iterator<Item = (&'a str, usize)>, body: usize) -> Value {
    let (mut x, mut pad, mut n) = (0, 0, 0);
    for (name, len) in headers {
        if name.eq_ignore_ascii_case("x-test") {
            x = len;
        } else if name.to_ascii_lowercase().starts_with("x-pad") {
            pad += len;
        } else if name.to_ascii_lowercase().starts_with("x-n") {
            n += 1;
        }
    }
    json!({ "url": url.len(), "x": x, "pad": pad, "n": n, "body": body })
}

fn size(v: &Value) -> Value {
    json!({ "size": v["a"].as_str().map_or(1, str::len) })
}

mod with_axum {
    use super::*;
    use axum::{Json, Router, body::Bytes, extract::{DefaultBodyLimit, Form, Multipart, Request}, routing::{get, post}};
    use std::collections::HashMap;

    async fn echo(r: Request) -> Json<Value> {
        let (parts, body) = r.into_parts();
        let _ = body;
        Json(seen(&parts.uri.to_string(), parts.headers.iter().map(|(k, v)| (k.as_str(), v.len())), 0))
    }
    async fn upload(mut m: Multipart) -> Result<Json<Value>, axum::extract::multipart::MultipartError> {
        let mut size = 0;
        while let Some(f) = m.next_field().await? {
            size += f.bytes().await?.len();
        }
        Ok(Json(json!({ "size": size, "file": size })))
    }
    #[tokio::main]
    pub async fn run() {
        let mut app = Router::new()
            .route("/x", get(|| async { Json(json!({})) }))
            .route("/json", post(|Json(v): Json<Value>| async move { Json(size(&v)) }))
            .route("/text", post(|t: String| async move { Json(json!({ "size": t.len() })) }))
            .route("/form", post(|Form(f): Form<HashMap<String, String>>| async move { Json(json!({ "size": f.get("a").map_or(0, String::len), "keys": f.len() })) }))
            .route("/upload", post(upload))
            .route("/", post(|b: Bytes| async move { Json(json!({ "body": b.len() })) }).get(echo))
            .fallback(echo);
        if raised() {
            app = app.layer(DefaultBodyLimit::max(10 * 1024 * 1024));
        }
        axum::serve(tokio::net::TcpListener::bind(("127.0.0.1", port())).await.unwrap(), app).await.unwrap();
    }
}

mod with_actix {
    use super::*;
    use actix_web::{App, HttpRequest, HttpResponse, HttpServer, web};
    use std::collections::HashMap;

    async fn echo(q: HttpRequest) -> HttpResponse {
        HttpResponse::Ok().json(seen(&q.uri().to_string(), q.headers().iter().map(|(k, v)| (k.as_str(), v.len())), 0))
    }
    #[actix_web::main]
    pub async fn run() {
        HttpServer::new(|| {
            let mut app = App::new();
            if raised() {
                const TEN: usize = 10 * 1024 * 1024;
                app = app.app_data(web::JsonConfig::default().limit(TEN)).app_data(web::PayloadConfig::default().limit(TEN)).app_data(web::FormConfig::default().limit(TEN));
            }
            app.route("/x", web::get().to(|| async { HttpResponse::Ok().json(json!({})) }))
                .route("/json", web::post().to(|v: web::Json<Value>| async move { HttpResponse::Ok().json(size(&v)) }))
                .route("/text", web::post().to(|t: String| async move { HttpResponse::Ok().json(json!({ "size": t.len() })) }))
                .route("/form", web::post().to(|f: web::Form<HashMap<String, String>>| async move { HttpResponse::Ok().json(json!({ "size": f.get("a").map_or(0, String::len), "keys": f.len() })) }))
                .route("/", web::post().to(|b: web::Bytes| async move { HttpResponse::Ok().json(json!({ "body": b.len() })) }))
                .default_service(web::to(echo))
        })
        .workers(2)
        .bind(("127.0.0.1", port()))
        .unwrap()
        .run()
        .await
        .unwrap();
    }
}

mod with_rocket {
    use super::*;
    use rocket::{Config, Request, form::Form, http::uri::Origin, request::{FromRequest, Outcome}, serde::json::Json};

    struct All(Vec<(String, usize)>);
    #[rocket::async_trait]
    impl<'r> FromRequest<'r> for All {
        type Error = ();
        async fn from_request(q: &'r Request<'_>) -> Outcome<Self, ()> {
            Outcome::Success(All(q.headers().iter().map(|h| (h.name().to_string(), h.value().len())).collect()))
        }
    }
    #[rocket::get("/x")]
    fn ready() -> Json<Value> { Json(json!({})) }
    #[rocket::get("/<_..>", rank = 9)]
    fn echo(u: &Origin<'_>, h: All) -> Json<Value> { Json(seen(&u.to_string(), h.0.iter().map(|(k, n)| (k.as_str(), *n)), 0)) }
    #[rocket::post("/", data = "<b>")]
    fn raw(b: Vec<u8>) -> Json<Value> { Json(json!({ "body": b.len() })) }
    #[rocket::post("/json", data = "<v>")]
    fn jsonp(v: Json<Value>) -> Json<Value> { Json(size(&v)) }
    #[rocket::post("/text", data = "<t>")]
    fn text(t: String) -> Json<Value> { Json(json!({ "size": t.len() })) }
    #[derive(rocket::FromForm)]
    struct A { a: String }
    #[rocket::post("/form", data = "<f>")]
    fn form(f: Form<A>) -> Json<Value> { Json(json!({ "size": f.a.len() })) }

    #[rocket::main]
    pub async fn run() {
        // Reads Rocket.toml when there is one, like every Rocket app.
        let c = Config::figment().merge(("port", port())).merge(("log_level", "off"));
        let _ = rocket::custom(c).mount("/", rocket::routes![ready, echo, raw, jsonp, text, form]).launch().await;
    }
}

/// Prints what the client got, for http_clients.py.
#[tokio::main]
async fn fetch(url: &str) {
    match reqwest::get(url).await {
        Err(e) => {
            let mut cause: &dyn std::error::Error = &e;
            while let Some(next) = cause.source() {
                cause = next;
            }
            println!("FAIL {cause}");
        }
        Ok(r) => {
            let (status, big, n) = (r.status().as_u16(), r.headers().get("x-big").map_or(0, |v| v.len()), r.headers().len());
            match r.text().await {
                Ok(b) => println!("GOT {status} {big} {n} {}", b.len()),
                Err(e) => println!("FAIL {e}"),
            }
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    match args[1].as_str() {
        "axum" => with_axum::run(),
        "actix" => with_actix::run(),
        "rocket" => with_rocket::run(),
        _ => fetch(&args[2]),
    }
}
