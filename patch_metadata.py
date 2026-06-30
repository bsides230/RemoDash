import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

# Update uploadSingleFile logic to add speed tracking
old_upload = """        function uploadSingleFile(item) {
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
        }"""

new_upload = """        function uploadSingleFile(item) {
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

                item.startTime = Date.now();
                item.lastUpdate = item.startTime;
                item.speedBps = 0;
                let lastLoaded = 0;

                xhr.upload.onprogress = (e) => {
                    if (e.lengthComputable) {
                        item.loadedBytes = e.loaded;
                        item.totalBytes = e.total;

                        const now = Date.now();
                        const timeDiff = now - item.lastUpdate;
                        // update speed if more than 500ms passed to smooth it out
                        if (timeDiff > 500) {
                            const bytesDiff = item.loadedBytes - lastLoaded;
                            item.speedBps = (bytesDiff / (timeDiff / 1000));
                            item.lastUpdate = now;
                            lastLoaded = item.loadedBytes;
                        }

                        renderTransferQueue();
                    }
                };

                xhr.onload = () => {
                    item.speedBps = 0;
                    if(xhr.status === 200) {
                        resolve();
                    } else {
                        reject(new Error(xhr.statusText || "Upload failed"));
                    }
                };
                xhr.onerror = () => {
                    item.speedBps = 0;
                    reject(new Error("Network error"));
                };
                xhr.send(formData);
            });
        }"""

content = content.replace(old_upload, new_upload)

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(content)
