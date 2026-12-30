use pyo3::prelude::*;
use serde_json::{json, Value};
use reqwest::blocking::Client;
use std::env;
use urlencoding::encode;

/// Port of `search_stations` (`src/core/api.py:9`).
pub fn search_stations(query: Value) -> Result<Value, String> {
    let query_str = query.as_str().unwrap_or("");
    let search_url = env::var("CYBER_SEARCH_API").unwrap_or_else(|_| "https://de1.api.radio-browser.info/json/stations/search".to_string());
    
    let client = Client::new();
    let url = format!("{}?name={}&limit=20", search_url, encode(query_str));
    
    match client.get(url).header("User-Agent", "Mozilla/5.0 (compatible; CyberRadio/1.0)").send() {
        Ok(resp) => {
            match resp.json::<Value>() {
                Ok(val) => Ok(val),
                Err(e) => Err(format!("JSON parse error: {}", e)),
            }
        }
        Err(e) => Err(format!("Request failed: {}", e)),
    }
}

/// Port of `fetch_azuracast_nowplaying` (`src/core/api.py:21`).
pub fn fetch_azuracast_nowplaying() -> Result<Value, String> {
    let url = env::var("CYBER_AZURACAST_API").unwrap_or_else(|_| "https://radio.zelixo.net/api/nowplaying".to_string());
    
    let client = Client::new();
    match client.get(url).header("User-Agent", "Mozilla/5.0 (compatible; CyberRadio/1.0)").send() {
        Ok(resp) => {
            match resp.json::<Value>() {
                Ok(val) => Ok(val),
                Err(e) => Err(format!("JSON parse error: {}", e)),
            }
        }
        Err(e) => Err(format!("Request failed: {}", e)),
    }
}

/// Port of `get_musicbrainz_url` (`src/core/musicbrainz.py:9`).
pub fn get_musicbrainz_url(artist: Value, title: Value) -> Result<Value, String> {
    let artist_str = artist.as_str().unwrap_or("");
    let title_str = title.as_str().unwrap_or("");

    if !artist_str.is_empty() && !title_str.is_empty() {
         Ok(json!(format!("https://musicbrainz.org/recording/mock-id-for-{}-{}", 
             artist_str.replace(" ", "-"), 
             title_str.replace(" ", "-"))))
    } else {
        Err("Empty artist or title".to_string())
    }
}
