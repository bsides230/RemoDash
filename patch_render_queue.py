import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

# Fix 1: Remove old upload-status html that was missed earlier
old_modal_html = """    <div id="upload-status">
        <div style="font-size:11px; color:var(--text-head); display:flex; justify-content:space-between;">
            <span>Uploading...</span>
            <span id="upload-percent">0%</span>
        </div>
        <div id="upload-bar-bg"><div id="upload-bar-fill"></div></div>
    </div>"""

content = content.replace(old_modal_html, "")

# Fix 2: Update render logic to be more performant and secure
old_render_logic = """        function renderTransferQueue() {
            const list = document.getElementById('transfer-queue-list');
            const overallStatus = document.getElementById('transfer-overall-status');
            const miniProgress = document.getElementById('transfer-mini-progress');

            if (transferQueue.length === 0) {
                list.innerHTML = '<div style="padding: 10px; text-align: center; color: var(--text-dim); font-size: 11px;">No active transfers</div>';
                overallStatus.innerText = 'Idle';
                miniProgress.innerText = '';
                return;
            }

            let pendingCount = 0;
            let activeCount = 0;
            let completedCount = 0;
            let errorCount = 0;

            list.innerHTML = '';

            transferQueue.forEach((item, index) => {
                if (item.status === 'pending') pendingCount++;
                if (item.status === 'uploading') activeCount++;
                if (item.status === 'completed') completedCount++;
                if (item.status === 'error') errorCount++;

                const el = document.createElement('div');
                el.className = 'transfer-item';

                let statusHtml = '';
                let retryBtn = '';

                if (item.status === 'pending') {
                    statusHtml = '<span class="transfer-item-status">Pending...</span>';
                } else if (item.status === 'uploading') {
                    let percent = item.totalBytes > 0 ? Math.round((item.loadedBytes / item.totalBytes) * 100) : 0;
                    statusHtml = `
                        <div style="display:flex; justify-content:space-between; font-size:10px; color:var(--brand-purple);">
                            <span>Uploading...</span><span>${percent}%</span>
                        </div>
                        <div class="transfer-item-bar-bg"><div class="transfer-item-bar-fill" style="width: ${percent}%;"></div></div>
                    `;
                } else if (item.status === 'completed') {
                    statusHtml = '<span class="transfer-item-status" style="color: #4CAF50;">Completed</span>';
                } else if (item.status === 'error') {
                    statusHtml = `<span class="transfer-item-status" style="color: #ff5555;">Failed: ${item.errorMsg || 'Error'}</span>`;
                    retryBtn = `<button class="transfer-retry-btn" onclick="retryTransfer(${index}, event)">Retry</button>`;
                }

                el.innerHTML = `
                    <div class="transfer-item-title">
                        <span title="${item.file.name}">${item.file.name}</span>
                        ${retryBtn}
                    </div>
                    ${statusHtml}
                `;
                list.appendChild(el);
            });

            if (activeCount > 0 || pendingCount > 0) {
                overallStatus.innerText = `${activeCount + pendingCount} remaining`;

                // Calculate overall progress for active items (simplified to show active item progress in mini format)
                let activeItem = transferQueue.find(i => i.status === 'uploading');
                if (activeItem) {
                    let percent = activeItem.totalBytes > 0 ? Math.round((activeItem.loadedBytes / activeItem.totalBytes) * 100) : 0;
                    miniProgress.innerText = `${percent}%`;
                } else {
                    miniProgress.innerText = '...';
                }

            } else {
                overallStatus.innerText = 'Finished';
                miniProgress.innerText = '';
                // Optional: clean up completed items after some time, or keep them until queue is empty
            }
        }"""

new_render_logic = """        let renderTimeout = null;

        function renderTransferQueue() {
            // Throttle rendering
            if(renderTimeout) return;
            renderTimeout = setTimeout(() => {
                _doRenderTransferQueue();
                renderTimeout = null;
            }, 100);
        }

        function escapeHTML(str) {
            let p = document.createElement("p");
            p.appendChild(document.createTextNode(str));
            return p.innerHTML;
        }

        function _doRenderTransferQueue() {
            const list = document.getElementById('transfer-queue-list');
            const overallStatus = document.getElementById('transfer-overall-status');
            const miniProgress = document.getElementById('transfer-mini-progress');

            if (transferQueue.length === 0) {
                list.innerHTML = '<div style="padding: 10px; text-align: center; color: var(--text-dim); font-size: 11px;">No active transfers</div>';
                overallStatus.innerText = 'Idle';
                miniProgress.innerText = '';
                return;
            }

            let pendingCount = 0;
            let activeCount = 0;
            let completedCount = 0;
            let errorCount = 0;

            let htmlStr = '';

            transferQueue.forEach((item, index) => {
                if (item.status === 'pending') pendingCount++;
                if (item.status === 'uploading') activeCount++;
                if (item.status === 'completed') completedCount++;
                if (item.status === 'error') errorCount++;

                let statusHtml = '';
                let retryBtn = '';

                if (item.status === 'pending') {
                    statusHtml = '<span class="transfer-item-status">Pending...</span>';
                } else if (item.status === 'uploading') {
                    let percent = item.totalBytes > 0 ? Math.round((item.loadedBytes / item.totalBytes) * 100) : 0;
                    statusHtml = `
                        <div style="display:flex; justify-content:space-between; font-size:10px; color:var(--brand-purple);">
                            <span>Uploading...</span><span>${percent}%</span>
                        </div>
                        <div class="transfer-item-bar-bg"><div class="transfer-item-bar-fill" style="width: ${percent}%;"></div></div>
                    `;
                } else if (item.status === 'completed') {
                    statusHtml = '<span class="transfer-item-status" style="color: #4CAF50;">Completed</span>';
                } else if (item.status === 'error') {
                    let errMsg = escapeHTML(item.errorMsg || 'Error');
                    statusHtml = `<span class="transfer-item-status" style="color: #ff5555;">Failed: ${errMsg}</span>`;
                    retryBtn = `<button class="transfer-retry-btn" onclick="retryTransfer(${index}, event)">Retry</button>`;
                }

                let safeName = escapeHTML(item.file.name);
                htmlStr += `
                    <div class="transfer-item">
                        <div class="transfer-item-title">
                            <span title="${safeName}">${safeName}</span>
                            ${retryBtn}
                        </div>
                        ${statusHtml}
                    </div>
                `;
            });

            list.innerHTML = htmlStr;

            if (activeCount > 0 || pendingCount > 0) {
                overallStatus.innerText = `${activeCount + pendingCount} remaining`;

                let activeItem = transferQueue.find(i => i.status === 'uploading');
                if (activeItem) {
                    let percent = activeItem.totalBytes > 0 ? Math.round((activeItem.loadedBytes / activeItem.totalBytes) * 100) : 0;
                    miniProgress.innerText = `${percent}%`;
                } else {
                    miniProgress.innerText = '...';
                }

            } else {
                overallStatus.innerText = 'Finished';
                miniProgress.innerText = '';
            }
        }"""

content = content.replace(old_render_logic, new_render_logic)

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(content)
