const dataAPI = 'http://127.0.0.1:5000/api/analyze';


/*********************************************************************************************************/

// 页面标题模块
function initTitleModule() {
    const titleElement = document.getElementById('pageTitle');
    if (!titleElement) {
        console.error('页面标题元素未找到');
        return;
    }

    chrome.tabs.query({active: true, currentWindow: true}, (tabs) => {
        if (chrome.runtime.lastError) {
            handleTitleError(chrome.runtime.lastError);
            return;
        }

        if (!tabs || tabs.length === 0) {
            handleTitleError(new Error('未找到活动标签页'));
            return;
        }

        const currentTab = tabs[0];
        updateTitleDisplay(currentTab.title);

        const tabUpdateListener = (tabId, changeInfo) => {
            if (tabId === currentTab.id && changeInfo.title) {
                updateTitleDisplay(changeInfo.title);
            }
        };
        chrome.tabs.onUpdated.addListener(tabUpdateListener);

        window.addEventListener('beforeunload', () => {
            chrome.tabs.onUpdated.removeListener(tabUpdateListener);
        });
    });
}

try {
    initTitleModule();
} catch (error) {
    handleTitleError(error);
}

function updateTitleDisplay(title) {
    const titleElement = document.getElementById('pageTitle');
    if (titleElement) {
        titleElement.textContent = title || '未获取到页面标题';
    }
}

function handleTitleError(error) {
    console.error('标题模块错误:', error);
    const titleElement = document.getElementById('pageTitle');
    if (titleElement) {
        titleElement.innerHTML = `
            <span class="error-icon">⚠️</span>
            <span class="error-text">标题加载失败</span>
        `;
    }
}

// URL验证配置
const SUPPORTED_URL_PATTERNS = [
    /^https:\/\/([\w-]+\.)*bilibili\.com/i,
    /^https:\/\/([\w-]+\.)*douban\.com/i,
    /^https:\/\/b23\.tv\/\w+/,
    /^https:\/\/www\.douban\.com\/group/
];

// URL验证模块
const UrlValidator = {
    isSupported: async () => {
        const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
        return tab?.url && SUPPORTED_URL_PATTERNS.some(pattern => pattern.test(tab.url));
    }
};

// UI状态管理模块
class UIStateManager {
    static async refreshButtonState() {
        const button = document.getElementById('analyzeButton');
        if (!button) return;

        const isValid = await UrlValidator.isSupported();
        button.disabled = !isValid;
        button.title = isValid ? '' : '支持以下页面类型：\n• B站视频页\n• 豆瓣影评页';
        button.classList.toggle('disabled-state', !isValid);
    }

    static showLoading(isLoading) {
        const button = document.getElementById('analyzeButton');
        if (!button) return;
        if (isLoading) {
            button.classList.add('loading');
        } else {
            button.classList.remove('loading');
        }
    }
}

/*********************************************************************************************************/

// 图表管理模块
class ChartManager {
    constructor(containerId) {
        // 添加容器存在性检查
        this.container = document.getElementById(containerId);
        if (!this.container) {
            console.error(`容器元素 ${containerId} 未找到`);
            return;
        }

        // 创建canvas元素备用方案
        if (this.container.tagName !== 'CANVAS') {
            const canvas = document.createElement('canvas');
            this.container.appendChild(canvas);
            this.container = canvas;
        }
    }

    render(categories) {
        if (!categories?.length) {
            console.warn('空数据，跳过渲染');
            return;
        }

        this.destroy();

        // 数据格式化增强
        const chartData = {
            labels: categories.map(c => c.name || '未命名'),
            datasets: [{
                data: categories.map(c => Math.max(0, Math.min(1, c.ratio || 0))),
                backgroundColor: [
                    '#4e73df', '#1cc88a', '#36b9cc', '#f6c23e',
                    '#e74a3b', '#5a5c69', '#3c3d62', '#24cccc'
                ]
            }]
        };

        // 配置增强
        const options = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right'
                }
            }
        };

        try {
            this.instance = new Chart(this.container, {
                type: 'pie',
                data: chartData,
                options: Object.assign(this.getChartOptions(), options)
            });
        } catch (e) {
            console.error('图表初始化失败:', e);
        }
    }

    destroy() {
        this.instance?.destroy();
    }

    getChartOptions() {
        return {
            responsive: true,
            plugins: {
                tooltip: {
                    callbacks: {
                        label: ctx => `${ctx.label}: ${(ctx.raw * 100).toFixed(1)}%`
                    }
                }
            }
        };
    }
}

// 核心功能模块
document.addEventListener('DOMContentLoaded', () => {
    // 初始化标题模块
    initTitleModule();
    // 根据当前标签页 URL 刷新按钮状态
    UIStateManager.refreshButtonState();

    const chartManager = new ChartManager('chartContainer');
    let isProcessing = false;
    let abortController = null;
    let cachedData = null; // 新增缓存变量
    let cookieData = null;  // 新增 cookie

    // 读取数据
    chrome.storage.local.get(['key'], (result) => {
        console.log('读取数据:', result.key);
        cachedData = result.key;
    });

    // 新增清除按钮功能
    document.getElementById('clearButton')?.addEventListener('click', () => {
        cachedData = null;
        chrome.storage.local.set({key: cachedData}, () => {
            console.log('数据已清空');
        });
        chartManager.destroy();
        document.getElementById('categoryList').innerHTML = '';
        document.getElementById('representativeOpinions').innerHTML = '';
        toggleDynamicModules(false); // 清除后隐藏模块
    });

    // 修改后的分析按钮事件
    document.getElementById('analyzeButton')?.addEventListener(
        'click', async () => {
            if (isProcessing) return;

            try {
                isProcessing = true;
                UIStateManager.showLoading(true);

                // 如果已有缓存数据直接使用
                if (!cachedData) {
                    toggleDynamicModules(false); // 新请求时暂时隐藏

                    const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
                    if (!tab?.url) throw new Error('无法获取页面地址');

                    // 获取Cookie
                    const origin = 'https://www.bilibili.com';
                    chrome.cookies.getAll({url: origin}, (cookies) => {
                        if (cookies && cookies.length > 0) {
                            cookieData = cookies;
                            console.log('当前页面的 Cookie: ', cookies);
                        } else {
                            alert('Cookie 为 NULL，无法解析数据');
                            console.log('未找到当前页面的Cookie');
                        }
                    });

                    const timeoutDuration = 60000;
                    abortController = new AbortController();
                    const timeoutId = setTimeout(() => abortController.abort(), timeoutDuration);

                    const response = await fetch(dataAPI, {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({url: tab.url, cookie: cookieData}),
                        signal: abortController.signal,
                        credentials: "include"
                    });
                    clearTimeout(timeoutId);

                    if (!response.ok) throw new Error(`请求失败: ${response.status}`);
                    cachedData = await response.json();
                    validateResponse(cachedData);
                }

                // 渲染逻辑（无论是否缓存都执行）
                chartManager.render(cachedData.data.categories);
                renderCategoryList(cachedData.data.categories);
                renderQuotes(cachedData.data.categories);
                toggleDynamicModules(true);
                // 存储数据（支持同步和本地两种模式）
                chrome.storage.local.set({key: cachedData}, () => {
                    console.log('数据已保存');
                });


            } catch (error) {
                handleDataError(error);
            } finally {
                isProcessing = false;
                abortController = null;
                UIStateManager.showLoading(false);
            }
        });

    // 初始化时检查缓存
    if (cachedData) {
        toggleDynamicModules(true);
        chartManager.render(cachedData.data.categories);
        renderCategoryList(cachedData.data.categories);
        renderQuotes(cachedData.data.categories);
    }
});

/*********************************************************************************************************/

// 工具函数
function toggleDynamicModules(visible) {
    const modules = document.getElementById('dynamicModules');
    if (modules) {
        modules.style.display = visible ? 'block' : 'none';
    }
}

function validateResponse(data) {
    const isValid = data?.data?.categories?.every(cat =>
        typeof cat.name === 'string' &&
        typeof cat.ratio === 'number' &&
        Array.isArray(cat.opinions) &&
        typeof cat.summary === 'string'
    );

    if (!isValid) {
        throw new Error('无效的响应结构');
    }
    return true;
}

function renderCategoryList(categories) {
    const container = document.getElementById('categoryList');
    if (!container) return;

    container.innerHTML = categories.map(category => `
        <li class="category-item">
            <h3>${category.name}</h3>
            <p>${category.summary}</p>
            <ul>${category.opinions.map(o => `<li>${o}</li>`).join('')}</ul>
        </li>
    `).join('');
}

function renderQuotes(categories) {
    const container = document.getElementById('representativeOpinions');
    if (!container) return;

    container.innerHTML = categories.map(category => `
        <div class="quote-card">
                 <h4>${category.name}典型观点</h4>
                ${category.opinions.map(o => `<p>"${o}"</p>`).join('')}
        </div>
    `).join('');
}

function handleDataError(error) {
    const message = error.response?.data?.message || error.message;
    showToast(`分析失败: ${message}`, 'error');
    console.error('请求错误:', error);
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}