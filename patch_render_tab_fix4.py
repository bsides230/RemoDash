import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

# Ah, the renderFileList might be getting called AFTER renderTransfersTabFull due to some async flow in loadFilesForTab
old_load = """            try {
                if (tab.path === 'transfers://') {
                    document.getElementById('check-all').checked = false;

                    // We must clear the header for this tab
                    const header = document.querySelector('.file-header');
                    if (header) header.style.display = 'none';

                    // Clear the loading message before rendering
                    view.innerHTML = '';

                    // Force the UI update to clear the "Loading..." immediately
                    renderTransfersTabFull();
                    renderTabs();
                    return;
                }"""

new_load = """            try {
                if (tab.path === 'transfers://') {
                    // Slight timeout to ensure it runs AFTER the synchronous innerHTML update
                    setTimeout(() => {
                        document.getElementById('check-all').checked = false;
                        const header = document.querySelector('.file-header');
                        if (header) header.style.display = 'none';
                        renderTransfersTabFull();
                        renderTabs();
                    }, 0);
                    return;
                }"""

content = content.replace(old_load, new_load)

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(content)
