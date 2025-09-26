<script setup lang="ts">
import { ref, onMounted } from "vue";
import { invoke } from "@tauri-apps/api/core";

const currentSection = ref('home');
const isMenuOpen = ref(false);
const greetMsg = ref("");
const name = ref("");
const versionInfo = ref<any>(null);
const isCheckingVersion = ref(false);
const versionError = ref("");

const scrollToSection = (sectionId: string) => {
  currentSection.value = sectionId;
  isMenuOpen.value = false;
  const element = document.getElementById(sectionId);
  if (element) {
    element.scrollIntoView({ behavior: 'smooth' });
  }
};

const toggleMenu = () => {
  isMenuOpen.value = !isMenuOpen.value;
};

async function greet() {
  greetMsg.value = await invoke("greet", { name: name.value });
}

async function checkLatestVersion() {
  isCheckingVersion.value = true;
  versionError.value = "";
  
  try {
    const result = await invoke("get_latest_version");
    versionInfo.value = result;
  } catch (error) {
    versionError.value = error as string;
  } finally {
    isCheckingVersion.value = false;
  }
}

async function checkAppUpdate() {
  isCheckingVersion.value = true;
  versionError.value = "";
  
  try {
    const result = await invoke("check_app_update");
    versionInfo.value = result;
  } catch (error) {
    versionError.value = error as string;
  } finally {
    isCheckingVersion.value = false;
  }
}

async function fullScreen() {
  try {
    await invoke("toggle_fullscreen");
  } catch (error) {
  }
}

onMounted(async () => {
  // Add scroll listener for navigation highlighting
  await checkLatestVersion()
  const version = "V1.0.0";
  window.location.href = "https://karasu.sonamoo.cn/index.html?version=" + version;
  await fullScreen()
});
</script>

<template>
  <div class="app">
    <!-- Navigation -->
    <nav class="navbar">
      <div class="nav-container">
        <div class="nav-brand">
          <h2>TauriApp</h2>
        </div>
        <div class="nav-menu" :class="{ 'active': isMenuOpen }">
          <a href="#home" @click="scrollToSection('home')" :class="{ 'active': currentSection === 'home' }">首页</a>
          <a href="#about" @click="scrollToSection('about')" :class="{ 'active': currentSection === 'about' }">关于</a>
          <a href="#features" @click="scrollToSection('features')" :class="{ 'active': currentSection === 'features' }">功能</a>
          <a href="#contact" @click="scrollToSection('contact')" :class="{ 'active': currentSection === 'contact' }">联系</a>
        </div>
        <div class="nav-toggle" @click="toggleMenu">
          <span></span>
          <span></span>
          <span></span>
        </div>
      </div>
    </nav>

    <!-- Hero Section -->
    <section id="home" class="hero">
      <div class="hero-content">
        <h1 class="hero-title">现代化桌面应用</h1>
        <p class="hero-subtitle">基于 Tauri + Vue 构建的高性能跨平台应用</p>
        <div class="hero-buttons">
          <button class="btn btn-primary" @click="scrollToSection('features')">了解更多</button>
          <button class="btn btn-secondary" @click="checkLatestVersion" :disabled="isCheckingVersion">
            {{ isCheckingVersion ? '检查中...' : '检查版本' }}
          </button>
        </div>
      </div>
      <div class="hero-image">
        <div class="tech-stack">
          <div class="tech-item">
            <img src="/tauri.svg" alt="Tauri" />
            <span>Tauri</span>
          </div>
          <div class="tech-item">
            <img src="./assets/vue.svg" alt="Vue" />
            <span>Vue 3</span>
          </div>
          <div class="tech-item">
            <img src="/vite.svg" alt="Vite" />
            <span>Vite</span>
          </div>
        </div>
      </div>
    </section>

    <!-- Version Info Section -->
    <section v-if="versionInfo || versionError" class="version-info">
      <div class="container">
        <div v-if="versionError" class="error-message">
          <h3>❌ 版本检查失败</h3>
          <p>{{ versionError }}</p>
        </div>
        <div v-else-if="versionInfo" class="version-card">
          <h3>📦 最新版本信息</h3>
          <div class="version-details">
            <p><strong>版本:</strong> {{ versionInfo.version }}</p>
            <p><strong>发布日期:</strong> {{ new Date(versionInfo.release_date).toLocaleDateString('zh-CN') }}</p>
            <p v-if="versionInfo.download_url"><strong>下载地址:</strong> 
              <a :href="versionInfo.download_url" target="_blank">{{ versionInfo.download_url }}</a>
            </p>
            <div v-if="versionInfo.changelog" class="changelog">
              <strong>更新日志:</strong>
              <div class="changelog-content">{{ versionInfo.changelog.substring(0, 200) }}...</div>
            </div>
          </div>
          <button class="btn btn-primary" @click="checkAppUpdate" :disabled="isCheckingVersion">
            {{ isCheckingVersion ? '检查中...' : '检查应用更新' }}
          </button>
        </div>
      </div>
    </section>

    <!-- About Section -->
    <section id="about" class="about">
      <div class="container">
        <h2 class="section-title">关于我们</h2>
        <div class="about-content">
          <div class="about-text">
            <h3>创新技术，卓越体验</h3>
            <p>我们致力于使用最新的技术栈开发高质量的桌面应用程序。通过 Tauri 框架，我们能够创建轻量级、安全且高性能的跨平台应用。</p>
            <ul class="feature-list">
              <li>✨ 现代化的用户界面设计</li>
              <li>🚀 极致的性能优化</li>
              <li>🔒 企业级安全保障</li>
              <li>📱 完美的跨平台兼容</li>
            </ul>
          </div>
          <div class="about-stats">
            <div class="stat-item">
              <h4>99%</h4>
              <p>用户满意度</p>
            </div>
            <div class="stat-item">
              <h4>50+</h4>
              <p>成功项目</p>
            </div>
            <div class="stat-item">
              <h4>24/7</h4>
              <p>技术支持</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Features Section -->
    <section id="features" class="features">
      <div class="container">
        <h2 class="section-title">核心功能</h2>
        <div class="features-grid">
          <div class="feature-card">
            <div class="feature-icon">🎨</div>
            <h3>精美界面</h3>
            <p>采用现代化设计语言，提供直观友好的用户体验</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">⚡</div>
            <h3>高性能</h3>
            <p>基于 Rust 后端，确保应用运行流畅，响应迅速</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">🔧</div>
            <h3>可定制</h3>
            <p>灵活的配置选项，满足不同用户的个性化需求</p>
          </div>
          <div class="feature-card">
            <div class="feature-icon">🌐</div>
            <h3>跨平台</h3>
            <p>支持 Windows、macOS 和 Linux 多个操作系统</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Interactive Demo Section -->
    <section class="demo">
      <div class="container">
        <h2 class="section-title">互动演示</h2>
        <div class="demo-content">
          <p>体验我们的 Tauri 应用功能：</p>
          <form class="demo-form" @submit.prevent="greet">
            <input 
              v-model="name" 
              placeholder="请输入您的姓名..." 
              class="demo-input"
            />
            <button type="submit" class="btn btn-primary">问候</button>
          </form>
          <p v-if="greetMsg" class="demo-result">{{ greetMsg }}</p>
        </div>
      </div>
    </section>

    <!-- Contact Section -->
    <section id="contact" class="contact">
      <div class="container">
        <h2 class="section-title">联系我们</h2>
        <div class="contact-content">
          <div class="contact-info">
            <h3>获取支持</h3>
            <p>如果您有任何问题或建议，请随时联系我们的团队。</p>
            <div class="contact-item">
              <span class="contact-icon">📧</span>
              <span>support@tauriapp.com</span>
            </div>
            <div class="contact-item">
              <span class="contact-icon">🌐</span>
              <span>www.tauriapp.com</span>
            </div>
            <div class="contact-item">
              <span class="contact-icon">📱</span>
              <span>+86 400-123-4567</span>
            </div>
          </div>
          <div class="contact-form">
            <h3>发送消息</h3>
            <form>
              <input type="text" placeholder="您的姓名" class="form-input" />
              <input type="email" placeholder="您的邮箱" class="form-input" />
              <textarea placeholder="您的消息" class="form-textarea"></textarea>
              <button type="submit" class="btn btn-primary">发送消息</button>
            </form>
          </div>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer class="footer">
      <div class="container">
        <div class="footer-content">
          <div class="footer-brand">
            <h3>TauriApp</h3>
            <p>现代化桌面应用解决方案</p>
          </div>
          <div class="footer-links">
            <div class="footer-section">
              <h4>产品</h4>
              <a href="#features">功能特性</a>
              <a href="#about">关于我们</a>
            </div>
            <div class="footer-section">
              <h4>支持</h4>
              <a href="#contact">联系我们</a>
              <a href="#">帮助文档</a>
            </div>
            <div class="footer-section">
              <h4>社区</h4>
              <a href="https://github.com" target="_blank">GitHub</a>
              <a href="https://tauri.app" target="_blank">Tauri</a>
            </div>
          </div>
        </div>
        <div class="footer-bottom">
          <p>&copy; 2024 TauriApp. 保留所有权利。</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.logo.vite:hover {
  filter: drop-shadow(0 0 2em #747bff);
}

.logo.vue:hover {
  filter: drop-shadow(0 0 2em #249b73);
}

</style>
<style>
:root {
  font-family: Inter, Avenir, Helvetica, Arial, sans-serif;
  font-size: 16px;
  line-height: 24px;
  font-weight: 400;

  color: #0f0f0f;
  background-color: #f6f6f6;

  font-synthesis: none;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  -webkit-text-size-adjust: 100%;
}

.container {
  margin: 0;
  padding-top: 10vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  text-align: center;
}

.version-info {
  background: var(--bg-accent);
  padding: 3rem 0;
}

.version-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: var(--shadow-lg);
  max-width: 600px;
  margin: 0 auto;
  text-align: center;
}

.version-card h3 {
  color: var(--primary-color);
  margin-bottom: 1.5rem;
  font-size: 1.5rem;
}

.version-details {
  text-align: left;
  margin-bottom: 2rem;
}

.version-details p {
  margin-bottom: 0.5rem;
  color: var(--text-primary);
}

.version-details strong {
  color: var(--text-primary);
  font-weight: 600;
}

.version-details a {
  color: var(--primary-color);
  text-decoration: none;
  word-break: break-all;
}

.version-details a:hover {
  text-decoration: underline;
}

.changelog {
  margin-top: 1rem;
  padding: 1rem;
  background: var(--bg-secondary);
  border-radius: 8px;
}

.changelog-content {
  margin-top: 0.5rem;
  color: var(--text-secondary);
  line-height: 1.6;
  white-space: pre-wrap;
}

.error-message {
  background: #fee2e2;
  border: 1px solid #fecaca;
  padding: 2rem;
  border-radius: 12px;
  text-align: center;
  max-width: 600px;
  margin: 0 auto;
}

.error-message h3 {
  color: #dc2626;
  margin-bottom: 1rem;
}

.error-message p {
  color: #991b1b;
}

.demo {
  background: var(--bg-secondary);
  text-align: center;
}

.logo {
  height: 6em;
  padding: 1.5em;
  will-change: filter;
  transition: 0.75s;
}

.logo.tauri:hover {
  filter: drop-shadow(0 0 2em #24c8db);
}

.row {
  display: flex;
  justify-content: center;
}

a {
  font-weight: 500;
  color: #646cff;
  text-decoration: inherit;
}

a:hover {
  color: #535bf2;
}

h1 {
  text-align: center;
}

input,
button {
  border-radius: 8px;
  border: 1px solid transparent;
  padding: 0.6em 1.2em;
  font-size: 1em;
  font-weight: 500;
  font-family: inherit;
  color: #0f0f0f;
  background-color: #ffffff;
  transition: border-color 0.25s;
  box-shadow: 0 2px 2px rgba(0, 0, 0, 0.2);
}

button {
  cursor: pointer;
}

button:hover {
  border-color: #396cd8;
}
button:active {
  border-color: #396cd8;
  background-color: #e8e8e8;
}

input,
button {
  outline: none;
}

#greet-input {
  margin-right: 5px;
}

@media (prefers-color-scheme: dark) {
  :root {
    color: #f6f6f6;
    background-color: #2f2f2f;
  }

  a:hover {
    color: #24c8db;
  }

  input,
  button {
    color: #ffffff;
    background-color: #0f0f0f98;
  }
  button:active {
    background-color: #0f0f0f69;
  }
}

</style>