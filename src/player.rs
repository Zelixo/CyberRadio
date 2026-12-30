use std::sync::{Arc, Mutex};

use anyhow::{Context, Result};
use glib::MainLoop;
use mpv::{MpvHandler, MpvHandlerBuilder};

#[derive(Clone)]
pub struct Player {
    mpv: Arc<Mutex<MpvHandler>>,
    #[allow(dead_code)]
    loop_handle: Arc<MainLoop>,
}

impl Player {
    pub fn new() -> Result<Self> {
        let mpv = MpvHandlerBuilder::new()?.build()?;
        let mpv = Arc::new(Mutex::new(mpv));
        Ok(Self {
            mpv,
            loop_handle: Arc::new(MainLoop::new(None, false)),
        })
    }

    pub fn play(&self, url: &str) -> Result<()> {
        let mut mpv = self.mpv.lock().unwrap();
        mpv.set_option("pause", "no")?;
        mpv.command(&["loadfile", url, "replace"]).context("loadfile")?;
        Ok(())
    }

    pub fn pause(&self) -> Result<()> {
        let mut mpv = self.mpv.lock().unwrap();
        mpv.set_property("pause", "yes")?;
        Ok(())
    }

    pub fn stop(&self) -> Result<()> {
        let mut mpv = self.mpv.lock().unwrap();
        mpv.command(&["stop"]).context("stop")?;
        Ok(())
    }

    pub fn set_volume(&self, vol: u8) -> Result<()> {
        let mut mpv = self.mpv.lock().unwrap();
        mpv.set_property("volume", vol as f64)?;
        Ok(())
    }

    pub fn get_media_title(&self) -> Result<Option<String>> {
        let mpv = self.mpv.lock().unwrap();
        let title: &str = mpv.get_property("media-title")?;
        Ok(Some(title.to_string()))
    }

    pub fn get_icy_title(&self) -> Result<Option<String>> {
        let mpv = self.mpv.lock().unwrap();
        let title: &str = mpv.get_property("icy-title")?;
        Ok(Some(title.to_string()))
    }

    pub fn get_volume(&self) -> Result<f64> {
        let mpv = self.mpv.lock().unwrap();
        let vol: f64 = mpv.get_property("volume")?;
        Ok(vol)
    }

    pub fn is_paused(&self) -> Result<bool> {
        let mpv = self.mpv.lock().unwrap();
        let paused: bool = mpv.get_property("pause")?;
        Ok(paused)
    }
}
