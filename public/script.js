/*
 * 树洞前端逻辑（Flask 后端）
 * 功能：留言提交与校验、点赞无刷新 +1、留言列表渲染、删除
 */

// 提取学号前缀，保证接口路径在带/不带结尾斜杠时都正确
const SEG = location.pathname.split('/')[1] || '';
const BASE = '/' + SEG;

let msgData = [];

// DOM 元素
const nameInput = document.getElementById('nameInput');
const msgInput = document.getElementById('msgInput');
const sendBtn = document.getElementById('sendBtn');
const msgList = document.getElementById('msgList');
const charCount = document.getElementById('charCount');

// 渲染留言列表（全部用 textContent，避免 XSS）
function renderMessages() {
    msgList.innerHTML = '';
    // 后端已按 id DESC 返回（新留言在前），此处直接渲染
    msgData.slice().forEach(msg => {
        const li = document.createElement('li');
        li.className = 'message-card';

        // 顶部：头像 + 昵称/时间 + 省份标签
        const top = document.createElement('div');
        top.className = 'msg-top';

        const avatar = document.createElement('div');
        avatar.className = 'avatar';
        avatar.textContent = (msg.nickname || '?').slice(0, 1);

        const meta = document.createElement('div');
        meta.className = 'msg-meta-top';
        const nameEl = document.createElement('div');
        nameEl.className = 'msg-nickname';
        nameEl.textContent = msg.nickname || '匿名';
        const timeEl = document.createElement('div');
        timeEl.className = 'time';
        timeEl.textContent = msg.time || '';
        meta.appendChild(nameEl);
        meta.appendChild(timeEl);

        const province = document.createElement('span');
        province.className = 'province-tag';
        province.textContent = '📍 ' + (msg.province || '未知');

        top.appendChild(avatar);
        top.appendChild(meta);
        top.appendChild(province);

        // 留言正文
        const divContent = document.createElement('div');
        divContent.className = 'msg-content';
        divContent.textContent = msg.content;

        // 底部：点赞 + 删除
        const bottom = document.createElement('div');
        bottom.className = 'msg-bottom';

        const likeBtn = document.createElement('button');
        likeBtn.className = 'like-btn';
        likeBtn.type = 'button';
        const icon = document.createElement('span');
        icon.textContent = '👍';
        const count = document.createElement('span');
        count.className = 'like-count';
        count.id = 'like-' + msg.id;
        count.textContent = msg.likes || 0;
        likeBtn.appendChild(icon);
        likeBtn.appendChild(count);
        likeBtn.addEventListener('click', () => likeMessage(msg.id, likeBtn, count));

        const delBtn = document.createElement('button');
        delBtn.className = 'btn-delete';
        delBtn.textContent = '删除';
        delBtn.addEventListener('click', () => deleteMessage(msg.id));

        bottom.appendChild(likeBtn);
        bottom.appendChild(delBtn);

        li.appendChild(top);
        li.appendChild(divContent);
        li.appendChild(bottom);
        msgList.appendChild(li);
    });
}

// 字数统计
msgInput.addEventListener('input', function () {
    const len = this.value.length;
    charCount.textContent = `${len}/200`;
    charCount.style.color = len >= 200 ? 'red' : '#888';
});

// 点赞：Fetch 无刷新 +1
function likeMessage(id, btn, countEl) {
    if (btn.disabled) return;
    btn.disabled = true;
    fetch(`${BASE}/api/messages/${id}/like`, { method: 'POST' })
        .then(res => {
            if (!res.ok) throw new Error('点赞失败');
            return res.json();
        })
        .then(data => {
            countEl.textContent = data.likes;
            btn.classList.add('liked');
            setTimeout(() => btn.classList.remove('liked'), 600);
        })
        .catch(err => {
            console.error('点赞失败', err);
            alert('点赞失败，请稍后重试');
        })
        .finally(() => { btn.disabled = false; });
}

// 删除留言
function deleteMessage(id) {
    if (!confirm('确定要删除这条树洞吗？')) return;
    fetch(`${BASE}/api/messages/${id}`, { method: 'DELETE' })
        .then(res => {
            if (!res.ok) throw new Error('删除失败');
            return res.json();
        })
        .then(() => loadMessages())
        .catch(err => {
            console.error('删除失败', err);
            alert('删除失败，请稍后重试');
        });
}

// 从后端加载留言
function loadMessages() {
    fetch(`${BASE}/api/messages`)
        .then(res => {
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            return res.json();
        })
        .then(data => {
            msgData = data.map(m => ({
                id: m.id,
                nickname: m.nickname,
                content: m.content,
                likes: m.likes,
                province: m.province,
                time: m.time,
            }));
            renderMessages();
        })
        .catch(err => {
            console.error('加载留言失败', err);
            msgList.innerHTML = '';
            const tip = document.createElement('li');
            tip.className = 'message-card';
            tip.textContent = `加载留言失败：${err.message}`;
            msgList.appendChild(tip);
        });
}

// 提交留言
sendBtn.addEventListener('click', () => {
    const nickname = nameInput.value.trim();
    const content = msgInput.value.trim();

    // 前端输入校验：为空则弹出提示并阻止请求发送
    if (!nickname) {
        alert('请先输入昵称');
        nameInput.focus();
        return;
    }
    if (!content) {
        alert('留言内容不能为空');
        msgInput.focus();
        return;
    }

    sendBtn.disabled = true;
    fetch(`${BASE}/api/messages`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nickname: nickname, content: content }),
    })
        .then(res => {
            if (!res.ok) {
                return res.json().then(data => { throw new Error(data.error || `HTTP ${res.status}`); });
            }
            return res.json();
        })
        .then(() => {
            msgInput.value = '';
            charCount.textContent = '0/200';
            loadMessages();
        })
        .catch(err => {
            console.error('发送失败', err);
            alert(`发送失败：${err.message}`);
        })
        .finally(() => { sendBtn.disabled = false; });
});

// 页面打开即加载
loadMessages();
