mod commands;

// Learn more about Tauri commands at https://tauri.app/develop/calling-rust/
#[tauri::command]
fn greet(name: &str) -> String {
    format!("Hello, {}! You've been greeted from Rust!", name)
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .invoke_handler(tauri::generate_handler![
            greet, 
            commands::toggle_fullscreen,
            commands::get_latest_version,
            commands::get_version_from_custom_api,
            commands::check_app_update
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
