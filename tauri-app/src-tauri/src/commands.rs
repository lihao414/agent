use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct VersionInfo {
    pub version: String,
}

#[tauri::command]
pub fn toggle_fullscreen(window: tauri::Window) {
    let is_maximized = window.is_maximized().unwrap_or(false);
    if is_maximized {
        window.unmaximize().unwrap();
    } else {
        window.maximize().unwrap();
    }
}

#[tauri::command]
pub async fn get_latest_version() -> Result<VersionInfo, String> {
    // 示例：从GitHub API获取最新版本
    let client = reqwest::Client::new();
    
    // 这里使用一个示例仓库，你可以替换为你的实际仓库
    let url = "http://localhost:3000/api/v1/android/version";
    
    match client
        .get(url)
        .header("User-Agent", "TauriApp/1.0")
        .send()
        .await
    {
        Ok(response) => {
            if response.status().is_success() {
                match response.json::<VersionInfo>().await {
                    Ok(version_info) => Ok(version_info),
                    Err(e) => Err(format!("解析响应失败: {}", e)),
                }
            } else {
                Err(format!("HTTP请求失败: {}", response.status()))
            }
        }
        Err(e) => Err(format!("网络请求失败: {}", e)),
    }
}

#[tauri::command]
pub async fn get_version_from_custom_api(api_url: String) -> Result<VersionInfo, String> {
    let client = reqwest::Client::new();
    
    match client
        .get(&api_url)
        .header("User-Agent", "TauriApp/1.0")
        .send()
        .await
    {
        Ok(response) => {
            if response.status().is_success() {
                match response.json::<VersionInfo>().await {
                    Ok(version_info) => Ok(version_info),
                    Err(e) => Err(format!("解析响应失败: {}", e)),
                }
            } else {
                Err(format!("HTTP请求失败: {}", response.status()))
            }
        }
        Err(e) => Err(format!("网络请求失败: {}", e)),
    }
}

#[tauri::command]
pub async fn check_app_update() -> Result<VersionInfo, String> {
    // 检查应用更新的示例实现
    let current_version = env!("CARGO_PKG_VERSION");
    
    match get_latest_version().await {
        Ok(latest) => {
            // 这里可以添加版本比较逻辑
            println!("当前版本: {}", current_version);
            println!("最新版本: {}", latest.version);
            Ok(latest)
        }
        Err(e) => Err(e),
    }
}
