use cyber_radio_rs::{api, metadata, musicbrainz};

#[test]
fn test_search_stations_jazz() {
    let stations = api::search_stations("jazz").expect("Radio Browser search should succeed");
    assert!(!stations.is_empty(), "Expected jazz stations");
    assert!(!stations[0].name.is_empty());
}

#[test]
fn test_fetch_azuracast_nowplaying() {
    let list = api::fetch_azuracast_nowplaying().expect("AzuraCast nowplaying should succeed");
    assert!(!list.is_empty(), "Expected AzuraCast stations");
}

#[test]
fn test_fetch_album_art() {
    let art = metadata::fetch_album_art("Daft Punk One More Time")
        .expect("iTunes album art lookup should succeed");
    if let Some(url) = art {
        assert!(url.starts_with("https://") || url.starts_with("http://"));
    }
}

#[test]
fn test_musicbrainz_lookup() {
    match musicbrainz::lookup("Daft Punk", "One More Time") {
        Ok(Some(url)) => assert!(url.starts_with("https://musicbrainz.org/recording/")),
        Ok(None) => {}
        Err(e) => {
            // MusicBrainz public gateway occasionally returns 503 search-shed
            let msg = e.to_string();
            assert!(
                msg.contains("503") || msg.contains("429"),
                "Unexpected MusicBrainz error: {}",
                msg
            );
        }
    }
}

#[test]
fn test_full_workflow() {
    let stations = api::search_stations("jazz").expect("search_stations");
    assert!(!stations.is_empty());
    let np = api::fetch_azuracast_nowplaying().expect("fetch_azuracast_nowplaying");
    assert!(!np.is_empty());
    let _art = metadata::fetch_album_art("Cyber").expect("fetch_album_art");
}
