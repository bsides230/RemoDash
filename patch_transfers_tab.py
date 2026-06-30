import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()


# 1. Update loadFilesForTab to handle transfers://
old_load = """            try {
                if (tab.path === 'computer://') {"""

new_load = """            try {
                if (tab.path === 'transfers://') {
                    document.getElementById('check-all').checked = false;
                    renderTransfersTabFull();
                    renderTabs();
                    return;
                }

                if (tab.path === 'computer://') {"""

content = content.replace(old_load, new_load)


# 2. Add renderTransfersTabFull function
render_func = """
        function clearCompletedTransfers() {
            transferQueue = transferQueue.filter(i => i.status !== 'completed');
            renderTransferQueue();
            const tab = tabs[activeTabIndex];
            if (tab && tab.path === 'transfers://') {
                renderTransfersTabFull();
            }
        }

        function renderTransfersTabFull() {
            const view = document.getElementById('file-view');
            const tab = tabs[activeTabIndex];

            // Re-use current scroll position
            const scrollContainer = document.getElementById('file-scroll-container');
            const currentScroll = scrollContainer.scrollTop;

            if (transferQueue.length === 0) {
                 view.innerHTML = '<div style="padding:20px; text-align:center; color:var(--text-dim)">No transfer history.</div>';
                 return;
            }

            let htmlStr = `<div style="padding: 10px; display: flex; justify-content: flex-end;">
                <button class="tool-btn" onclick="clearCompletedTransfers()">Clear Completed</button>
            </div>`;

            transferQueue.forEach((item, index) => {
                let statusColor = "var(--text-dim)";
                let statusText = item.status;
                let percent = item.totalBytes > 0 ? Math.round((item.loadedBytes / item.totalBytes) * 100) : 0;

                if (item.status === 'uploading') { statusColor = "var(--brand-purple)"; statusText = `Uploading ${percent}%`; }
                else if (item.status === 'completed') { statusColor = "#4CAF50"; statusText = "Completed"; percent = 100;}
                else if (item.status === 'error') { statusColor = "#ff5555"; statusText = "Failed: " + escapeHTML(item.errorMsg || 'Error'); }
                else if (item.status === 'pending') { statusColor = "var(--text-dim)"; statusText = "Pending"; }

                let speedStr = "--";
                if (item.status === 'uploading' && item.speedBps > 0) {
                    speedStr = formatSize(item.speedBps) + '/s';
                }

                let loadedStr = formatSize(item.loadedBytes);
                let totalStr = formatSize(item.totalBytes);
                let safeName = escapeHTML(item.file.name);
                let safeDest = escapeHTML(item.path);

                htmlStr += `
                    <div style="padding: 15px; border-bottom: 1px solid var(--border-color); display: flex; flex-direction: column; gap: 8px;">
                        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                            <div>
                                <div style="font-weight: 600; font-size: 13px; color: var(--text-head);">${safeName}</div>
                                <div style="font-size: 11px; color: var(--text-dim); font-family: 'JetBrains Mono'; margin-top: 4px;">Destination: ${safeDest}</div>
                            </div>
                            <div style="text-align: right;">
                                <div style="font-weight: bold; color: ${statusColor}; font-size: 12px;">${statusText}</div>
                                <div style="font-size: 11px; color: var(--text-dim); font-family: 'JetBrains Mono'; margin-top: 4px;">${loadedStr} / ${totalStr}</div>
                                <div style="font-size: 11px; color: var(--text-dim); font-family: 'JetBrains Mono'; margin-top: 2px;">${speedStr}</div>
                            </div>
                        </div>
                        <div style="width: 100%; height: 6px; background: var(--bg-hover); border-radius: 3px; overflow: hidden;">
                            <div style="width: ${percent}%; height: 100%; background: ${statusColor}; transition: width 0.2s;"></div>
                        </div>
                        ${item.status === 'error' ? `<div style="margin-top: 5px;"><button class="tool-btn" onclick="retryTransfer(${index}, event)">Retry</button></div>` : ''}
                    </div>
                `;
            });

            view.innerHTML = htmlStr;
            scrollContainer.scrollTop = currentScroll;
        }
"""

init_idx = content.find("function _doRenderTransferQueue() {")
content = content[:init_idx] + render_func + content[init_idx:]

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(content)
