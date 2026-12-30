use std::process::Command;

use anyhow::{Context, Result};
use serde::Deserialize;
use tempfile::NamedTempFile;
use which::which;

#[derive(Debug, Clone, Deserialize)]
pub struct RecognitionResult {
    pub title: Option<String>,
    pub artist: Option<String>,
    pub album: Option<String>,
    pub track: Option<String>,
}

pub struct Recognizer {
    yt_dlp_path: String,
    ffmpeg_path: String,
    songrec_path: String,
}

impl Recognizer {
    pub fn new() -> Result<Self> {
        let yt_dlp = which("yt-dlp").context("yt-dlp not found")?;
        let ffmpeg = which("ffmpeg").context("ffmpeg not found")?;
        let songrec = which("songrec").context("songrec not found")?;
        Ok(Self {
            yt_dlp_path: yt_dlp.to_string_lossy().into_owned(),
            ffmpeg_path: ffmpeg.to_string_lossy().into_owned(),
            songrec_path: songrec.to_string_lossy().into_owned(),
        })
    }

    pub fn identify(&self, stream_url: &str, duration_secs: u64) -> Result<RecognitionResult> {
        run_identify(
            &self.yt_dlp_path,
            &self.ffmpeg_path,
            &self.songrec_path,
            stream_url,
            duration_secs,
        )
    }
}

pub fn identify(stream_url: &str, duration_secs: u64) -> Result<RecognitionResult> {
    let rec = Recognizer::new()?;
    rec.identify(stream_url, duration_secs)
}

fn run_identify(
    yt_dlp: &str,
    ffmpeg: &str,
    songrec: &str,
    stream_url: &str,
    duration_secs: u64,
) -> Result<RecognitionResult> {
    let temp_audio = NamedTempFile::new()?;
    let output = Command::new(yt_dlp)
        .args([
            "-f",
            "bestaudio",
            "--quiet",
            "--no-warnings",
            "--extract-audio",
            "--audio-format",
            "wav",
            "--output",
            temp_audio.path().to_str().unwrap(),
            stream_url,
        ])
        .output()
        .context("yt-dlp failed")?;
    if !output.status.success() {
        return Err(anyhow::anyhow!(
            "yt-dlp error: {}",
            String::from_utf8_lossy(&output.stderr)
        ));
    }

    let trimmed_path = temp_audio.path().with_extension("trim.wav");
    let ffmpeg_output = Command::new(ffmpeg)
        .args([
            "-y",
            "-i",
            temp_audio.path().to_str().unwrap(),
            "-t",
            &duration_secs.to_string(),
            trimmed_path.to_str().unwrap(),
        ])
        .output()
        .context("ffmpeg failed")?;
    if !ffmpeg_output.status.success() {
        return Err(anyhow::anyhow!(
            "ffmpeg error: {}",
            String::from_utf8_lossy(&ffmpeg_output.stderr)
        ));
    }

    let songrec_output = Command::new(songrec)
        .args([
            "-m",
            "musicbrainz",
            "-j",
            "--no-artist-album-art",
            trimmed_path.to_str().unwrap(),
        ])
        .output()
        .context("songrec failed")?;
    if !songrec_output.status.success() {
        return Err(anyhow::anyhow!(
            "songrec error: {}",
            String::from_utf8_lossy(&songrec_output.stderr)
        ));
    }

    let json_str = String::from_utf8_lossy(&songrec_output.stdout);
    let rec: RecognitionResult =
        serde_json::from_str(&json_str).context("parse songrec JSON")?;
    Ok(rec)
}
