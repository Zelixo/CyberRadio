// Cyber Radio - GTK4 Application

use std::sync::{mpsc, Arc, Mutex};
use std::thread;
use std::time::{Duration, Instant};

use cyber_radio_rs::{api, player, recognition};
use gtk4::glib;
use gtk4::prelude::*;
use gtk4::{Application, ApplicationWindow, Box, Button, Label, Orientation};

fn main() -> glib::ExitCode {
    let app_id =
        std::env::var("CYBER_APP_ID").unwrap_or_else(|_| "com.cyber.radio".to_string());

    let app = Application::builder().application_id(&app_id).build();

    let app_id_label = app_id.clone();
    app.connect_activate(move |app| {
        let player_inst = match player::Player::new() {
            Ok(p) => Some(p),
            Err(e) => {
                eprintln!("Warning: failed to initialize libmpv player: {}", e);
                None
            }
        };

        let selected_station: Arc<Mutex<Option<api::Station>>> = Arc::new(Mutex::new(None));
        let stations = match api::search_stations("jazz") {
            Ok(list) => list.into_iter().take(10).collect::<Vec<_>>(),
            Err(e) => {
                eprintln!("Warning: could not fetch stations: {}", e);
                Vec::new()
            }
        };

        if let Some(first) = stations.first() {
            *selected_station.lock().unwrap() = Some(first.clone());
        }

        let window = ApplicationWindow::builder()
            .application(app)
            .title("Cyber Radio")
            .default_width(800)
            .default_height(600)
            .build();

        let main_box = Box::new(Orientation::Vertical, 10);
        main_box.set_margin_top(12);
        main_box.set_margin_bottom(12);
        main_box.set_margin_start(12);
        main_box.set_margin_end(12);

        let header_label = Label::new(Some(&format!("Cyber Radio ({})", app_id_label)));
        main_box.append(&header_label);

        let status_label = Label::new(Some(
            selected_station
                .lock()
                .unwrap()
                .as_ref()
                .map(|s| format!("Selected: {}", s.name))
                .as_deref()
                .unwrap_or("No station selected"),
        ));
        main_box.append(&status_label);

        let stations_header = Label::new(None);
        stations_header.set_markup("<b>Available Stations:</b>");
        main_box.append(&stations_header);

        for station in stations {
            let label = format!("▶ {}", station.name);
            let btn = Button::with_label(&label);
            let selected_ref = Arc::clone(&selected_station);
            let status_ref = status_label.clone();
            let station_clone = station.clone();

            btn.connect_clicked(move |_| {
                *selected_ref.lock().unwrap() = Some(station_clone.clone());
                status_ref.set_text(&format!("Selected: {}", station_clone.name));
            });

            main_box.append(&btn);
        }

        let player_section = Box::new(Orientation::Horizontal, 10);

        let play_btn = Button::with_label("▶ Play");
        {
            let selected_ref = Arc::clone(&selected_station);
            let player_ref = player_inst.clone();
            let status_ref = status_label.clone();
            play_btn.connect_clicked(move |_| {
                let maybe_station = selected_ref.lock().unwrap().clone();
                if let Some(st) = maybe_station {
                    if let Some(url) = st.url_resolved.as_deref() {
                        if let Some(ref p) = player_ref {
                            match p.play(url) {
                                Ok(()) => status_ref.set_text(&format!("Playing: {}", st.name)),
                                Err(e) => status_ref.set_text(&format!("Play error: {}", e)),
                            }
                        } else {
                            status_ref.set_text(&format!("Player unavailable (URL: {})", url));
                        }
                    } else {
                        status_ref.set_text("Selected station has no stream URL");
                    }
                } else {
                    status_ref.set_text("No station selected");
                }
            });
        }
        player_section.append(&play_btn);

        let pause_btn = Button::with_label("⏸ Pause");
        {
            let player_ref = player_inst.clone();
            let status_ref = status_label.clone();
            pause_btn.connect_clicked(move |_| {
                if let Some(ref p) = player_ref {
                    let _ = p.pause();
                    status_ref.set_text("Paused");
                }
            });
        }
        player_section.append(&pause_btn);

        let stop_btn = Button::with_label("⏹ Stop");
        {
            let player_ref = player_inst.clone();
            let status_ref = status_label.clone();
            stop_btn.connect_clicked(move |_| {
                if let Some(ref p) = player_ref {
                    let _ = p.stop();
                    status_ref.set_text("Stopped");
                }
            });
        }
        player_section.append(&stop_btn);

        let now_playing_label = Label::new(Some("No track recognized"));

        let recognize_btn = Button::with_label("🎵 Recognize");
        {
            let selected_ref = Arc::clone(&selected_station);
            let label_ref = now_playing_label.clone();

            recognize_btn.connect_clicked(move |_| {
                let maybe_url = selected_ref
                    .lock()
                    .unwrap()
                    .as_ref()
                    .and_then(|s| s.url_resolved.clone());

                let Some(stream_url) = maybe_url else {
                    label_ref.set_text("Select a station with a stream URL first");
                    return;
                };

                label_ref.set_text("Recognizing track...");
                let (tx, rx) = mpsc::channel::<Result<String, String>>();

                thread::spawn(move || {
                    let outcome = match recognition::identify(&stream_url, 15) {
                        Ok(rec) => {
                            let artist = rec.artist.unwrap_or_else(|| "Unknown".to_string());
                            let title = rec.title.unwrap_or_else(|| "Unknown".to_string());
                            Ok(format!("{} — {}", artist, title))
                        }
                        Err(e) => Err(format!("Recognition error: {}", e)),
                    };
                    let _ = tx.send(outcome);
                });

                let label_poll = label_ref.clone();
                let started = Instant::now();
                glib::timeout_add_local(Duration::from_millis(100), move || {
                    match rx.try_recv() {
                        Ok(Ok(text)) => {
                            label_poll.set_text(&format!("Recognized: {}", text));
                            glib::ControlFlow::Break
                        }
                        Ok(Err(err)) => {
                            label_poll.set_text(&err);
                            glib::ControlFlow::Break
                        }
                        Err(mpsc::TryRecvError::Disconnected) => {
                            label_poll.set_text("Recognition worker exited unexpectedly");
                            glib::ControlFlow::Break
                        }
                        Err(mpsc::TryRecvError::Empty) => {
                            if started.elapsed() > Duration::from_secs(45) {
                                label_poll.set_text("Recognition timed out");
                                glib::ControlFlow::Break
                            } else {
                                glib::ControlFlow::Continue
                            }
                        }
                    }
                });
            });
        }
        player_section.append(&recognize_btn);

        main_box.append(&player_section);
        main_box.append(&now_playing_label);

        window.set_child(Some(&main_box));
        window.present();
    });

    app.run()
}
