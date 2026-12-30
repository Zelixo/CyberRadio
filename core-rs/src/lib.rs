use pyo3::prelude::*;
use serde_json::{json, Value};

mod port;

#[pyfunction]
pub fn search_stations(query_json: String) -> PyResult<String> {
    let query: Value = serde_json::from_str(&query_json)
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(e.to_string()))?;
    
    port::search_stations(query)
        .map(|val| serde_json::to_string(&val).unwrap_or_default())
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(e))
}

#[pyfunction]
pub fn fetch_azuracast_nowplaying() -> PyResult<String> {
    port::fetch_azuracast_nowplaying()
        .map(|val| serde_json::to_string(&val).unwrap_or_default())
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(e))
}

#[pyfunction]
pub fn get_musicbrainz_url(artist_json: String, title_json: String) -> PyResult<String> {
    let artist: Value = serde_json::from_str(&artist_json)
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(e.to_string()))?;
    let title: Value = serde_json::from_str(&title_json)
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(e.to_string()))?;
    
    port::get_musicbrainz_url(artist, title)
        .map(|val| serde_json::to_string(&val).unwrap_or_default())
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(e))
}

#[pymodule]
fn core_rs(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(search_stations, m)?)?;
    m.add_function(wrap_pyfunction!(fetch_azuracast_nowplaying, m)?)?;
    m.add_function(wrap_pyfunction!(get_musicbrainz_url, m)?)?;
    Ok(())
}
