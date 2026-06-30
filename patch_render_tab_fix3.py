import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

# Modify loadFilesForTab again to set innerHTML = '' before rendering
old_load = """                if (tab.path === 'transfers://') {
                    document.getElementById('check-all').checked = false;

                    // We must clear the header for this tab
                    const header = document.querySelector('.file-header');
                    if (header) header.style.display = 'none';

                    // Force the UI update to clear the "Loading..." immediately
                    renderTransfersTabFull();
                    renderTabs();
                    return;
                }"""

new_load = """                if (tab.path === 'transfers://') {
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

content = content.replace(old_load, new_load)

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(content)
