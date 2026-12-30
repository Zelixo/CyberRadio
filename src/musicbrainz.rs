use anyhow::Result;
use reqwest::blocking::Client;
use serde_json::Value;
use urlencoding::encode;

pub fn get_musicbrainz_url(artist: &str, title: &str) -> Result<Option<String>> {
    let client = Client::builder()
        .timeout(std::time::Duration::from_secs(10))
        .build()?;
    let query = format!("artist:\"{}\" AND recording:\"{}\"", artist, title);
    let url = format!(
        "https://musicbrainz.org/ws/2/recording/?query={}&fmt=json&limit=1",
        encode(&query)
    );
    let resp = client
        .get(&url)
        .header(
            "User-Agent",
            "CyberRadio/1.0 (https://github.com/zelixo/CyberRadio)",
        )
        .send()?
        .error_for_status()?;
    let data: Value = resp.json()?;
    if let Some(id) = data
        .get("recordings")
        .and_then(|r| r.as_array())
        .and_then(|a| a.first())
        .and_then(|rec| rec.get("id"))
        .and_then(|i| i.as_str())
    {
        return Ok(Some(format!("https://musicbrainz.org/recording/{}", id)));
    }
    Ok(None)
}

pub fn lookup(artist: &str, title: &str) -> Result<Option<String>> {
    get_musicbrainz_url(artist, title)
}
