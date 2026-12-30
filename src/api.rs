use std::env;
use anyhow::Result;
use reqwest::blocking::Client;
use serde::Deserialize;

#[derive(Debug, Clone, Deserialize)]
pub struct Station {
    #[serde(default)]
    pub name: String,
    #[serde(rename = "url_resolved")]
    pub url_resolved: Option<String>,
    #[serde(default)]
    pub countrycode: Option<String>,
    #[serde(default)]
    pub favicon: Option<String>,
    #[serde(default)]
    pub id: Option<i32>,
    #[serde(default)]
    pub shortcode: String,
}

#[derive(Debug, Clone, Deserialize)]
pub struct NowPlaying {
    pub station: Station,
    pub now_playing: NowPlayingInfo,
}

#[derive(Debug, Clone, Deserialize)]
pub struct NowPlayingInfo {
    pub song: Song,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Song {
    pub title: String,
}

pub fn search_stations(query: &str) -> Result<Vec<Station>> {
    let client = Client::builder()
        .timeout(std::time::Duration::from_secs(10))
        .build()?;
    let base = env::var("CYBER_SEARCH_API")
        .unwrap_or_else(|_| "https://de1.api.radio-browser.info/json/stations/search".to_string());
    let params = [("name", query), ("limit", "20")];
    let url = reqwest::Url::parse_with_params(&base, &params)?;
    let resp = client
        .get(url)
        .header("User-Agent", "Mozilla/5.0 (compatible; CyberRadio/1.0)")
        .send()?
        .error_for_status()?;
    let stations: Vec<Station> = resp.json()?;
    Ok(stations)
}

pub fn fetch_azuracast_nowplaying() -> Result<Vec<NowPlaying>> {
    let client = Client::builder()
        .timeout(std::time::Duration::from_secs(10))
        .build()?;
    let url = env::var("CYBER_AZURACAST_API")
        .unwrap_or_else(|_| "https://radio.zelixo.net/api/nowplaying".to_string());
    let resp = client
        .get(url)
        .header("User-Agent", "Mozilla/5.0 (compatible; CyberRadio/1.0)")
        .send()?
        .error_for_status()?;
    let data: Vec<NowPlaying> = resp.json()?;
    Ok(data)
}
