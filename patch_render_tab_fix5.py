import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

# Try changing how we do this. We'll simply early return before the innerHTML="Loading..." if it's the transfers tab
old_load = """        async function loadFilesForTab(index) {
            const tab = tabs[index];
            if(!tab) return;
            document.getElementById('current-path').value = tab.path;
            const view = document.getElementById('file-view');
            view.innerHTML = '<div style="padding:20px; text-align:center; color:var(--text-dim)">Loading...</div>';

            if(!coreUrl || !authToken) return;

            try {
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

new_load = """        async function loadFilesForTab(index) {
            const tab = tabs[index];
            if(!tab) return;
            document.getElementById('current-path').value = tab.path;
            const view = document.getElementById('file-view');

            if (tab.path === 'transfers://') {
                document.getElementById('check-all').checked = false;
                const header = document.querySelector('.file-header');
                if (header) header.style.display = 'none';
                renderTransfersTabFull();
                renderTabs();
                return;
            }

            view.innerHTML = '<div style="padding:20px; text-align:center; color:var(--text-dim)">Loading...</div>';

            if(!coreUrl || !authToken) return;

            try {"""

content = content.replace(old_load, new_load)

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(content)
