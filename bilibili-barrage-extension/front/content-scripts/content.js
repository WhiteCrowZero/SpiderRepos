// 在页面上添加浮动按钮
const button = document.createElement('button');
button.textContent = '抓取数据';
button.style.position = 'fixed';
button.style.top = '20px';
button.style.right = '20px';
button.style.zIndex = 9999;
document.body.appendChild(button);

// 点击按钮触发数据抓取
button.addEventListener('click', async () => {
    // 抓取页面数据（示例：抓取所有段落文本）
    const paragraphs = Array.from(document.querySelectorAll('p'))
        .map(p => p.innerText);

    // 发送数据到扩展后台
    chrome.runtime.sendMessage(
        {type: 'DATA_SCRAPED', data: paragraphs},
        (response) => {
            // 接收后端处理后的结果
            alert(`后端返回结果: ${response.result}`);
        }
    );
});