import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

# Replace handleUpload entirely and add new queue variables
new_js_logic = """
        // --- Upload Queue State ---
        let transferQueue = [];
        let isTransferring = false;

        function toggleTransferPanel() {
            const panel = document.getElementById('transfer-panel');
            panel.classList.toggle('open');
        }

        function renderTransferQueue() {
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
        }

        function retryTransfer(index, e) {
            if (e) e.stopPropagation();
            if (transferQueue[index] && transferQueue[index].status === 'error') {
                transferQueue[index].status = 'pending';
                transferQueue[index].errorMsg = '';
                transferQueue[index].loadedBytes = 0;
                renderTransferQueue();
                processTransferQueue();
            }
        }

        async function processTransferQueue() {
            if (isTransferring) return;
            isTransferring = true;

            while (true) {
                // Find next pending item
                const nextIndex = transferQueue.findIndex(i => i.status === 'pending');
                if (nextIndex === -1) {
                    break; // Queue is empty or all completed/errored
                }

                const item = transferQueue[nextIndex];
                item.status = 'uploading';
                item.loadedBytes = 0;
                item.totalBytes = item.file.size;
                renderTransferQueue();

                try {
                    await uploadSingleFile(item);
                    item.status = 'completed';
                } catch (e) {
                    item.status = 'error';
                    item.errorMsg = e.message || 'Network error';
                    console.error("Failed to upload", item.file.name, e);
                }

                renderTransferQueue();

                // Refresh current tab if the upload path matches
                const tab = tabs[activeTabIndex];
                if (tab && item.path === tab.path) {
                    // Small debounce logic can be added here if we have many rapid files, but refreshTab is okay for sequential
                    refreshTab();
                }
            }

            isTransferring = false;
        }

        function uploadSingleFile(item) {
            return new Promise((resolve, reject) => {
                const formData = new FormData();
                formData.append('path', item.path);
                formData.append('files', item.file);
                if (item.file.webkitRelativePath) {
                    formData.append('relative_paths', item.file.webkitRelativePath);
                } else if (item.relative_path) {
                     formData.append('relative_paths', item.relative_path);
                } else {
                    formData.append('relative_paths', '');
                }

                const xhr = new XMLHttpRequest();
                xhr.open('POST', `${coreUrl}/api/files/upload`, true);
                if(authToken) xhr.setRequestHeader('X-Token', authToken);

                let lastLoaded = 0;
                xhr.upload.onprogress = (e) => {
                    if (e.lengthComputable) {
                        item.loadedBytes = e.loaded;
                        item.totalBytes = e.total;
                        renderTransferQueue();
                    }
                };

                xhr.onload = () => {
                    if(xhr.status === 200) {
                        resolve();
                    } else {
                        reject(new Error(xhr.statusText || "Upload failed"));
                    }
                };
                xhr.onerror = () => {
                    reject(new Error("Network error"));
                };
                xhr.send(formData);
            });
        }

        async function handleUpload(files) {
            if(files.length === 0) return;
            const tab = tabs[activeTabIndex];

            for (let i = 0; i < files.length; i++) {
                transferQueue.push({
                    file: files[i],
                    path: tab.path,
                    status: 'pending',
                    loadedBytes: 0,
                    totalBytes: files[i].size,
                    relative_path: files[i].webkitRelativePath || ''
                });
            }

            // Open the panel to show it's happening
            const panel = document.getElementById('transfer-panel');
            if (!panel.classList.contains('open')) {
                panel.classList.add('open');
            }

            document.getElementById('inp-upload').value = '';
            document.getElementById('inp-upload-folder').value = '';

            renderTransferQueue();
            processTransferQueue();
        }
"""

start_str = "async function handleUpload(files) {"
end_str = "async function triggerArchive() {"

start_idx = content.find(start_str)
end_idx = content.find(end_str)

if start_idx == -1 or end_idx == -1:
    print("Could not find blocks")
    sys.exit(1)

new_content = content[:start_idx] + new_js_logic + content[end_idx:]

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(new_content)
