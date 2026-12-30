use std::collections::HashMap;
use std::sync::Mutex;
use std::time::Duration;

use anyhow::Result;
use once_cell::sync::Lazy;
use reqwest::blocking::Client;
use serde_json::Value;
use urlencoding::encode;

static ART_CACHE: Lazy<Mutex<HashMap<String, Option<String>>>> =
    Lazy::new(|| Mutex::new(HashMap::new()));

pub fn fetch_album_art(query_term: &str) -> Result<Option<String>> {
    if query_term.trim().is_empty() {
        return Ok(None);
    }
    if let Ok(cache) = ART_CACHE.lock() {
        if let Some(cached) = cache.get(query_term) {
            return Ok(cached.clone());
        }
    }

    let client = Client::builder()
        .user_agent("Mozilla/5.0 (compatible; CyberRadio/1.0)")
        .timeout(Duration::from_secs(10))
        .build()?;
    let url = format!(
        "https://itunes.apple.com/search?term={}&entity=song&limit=1",
        encode(query_term)
    );
    let resp = client.get(&url).send()?.error_for_status()?;
    let json_resp: Value = resp.json()?;

    let art = json_resp
        .get("results")
        .and_then(|r| r.as_array())
        .and_then(|arr| arr.first())
        .and_then(|item| item.get("artworkUrl100"))
        .and_then(|u| u.as_str())
        .map(|s| s.replace("100x100", "600x600"));

    if let Ok(mut cache) = ART_CACHE.lock() {
        cache.insert(query_term.to_string(), art.clone());
    }
    Ok(art)
}
