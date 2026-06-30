import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

# I need to ensure it's not overridden by renderFileList

old_load = """                if (tab.path === 'transfers://') {
                    document.getElementById('check-all').checked = false;
                    renderTransfersTabFull();
                    renderTabs();
                    return;
                }"""

new_load = """                if (tab.path === 'transfers://') {
                    document.getElementById('check-all').checked = false;

                    // We must clear the header for this tab
                    const header = document.querySelector('.file-header');
                    if (header) header.style.display = 'none';

                    renderTransfersTabFull();
                    renderTabs();
                    return;
                }"""

content = content.replace(old_load, new_load)

old_render_file_list = """        function renderFileList(tab) {
            const view = document.getElementById('file-view');
            view.innerHTML = '';
            document.getElementById('check-all').checked = false;"""

new_render_file_list = """        function renderFileList(tab) {
            const header = document.querySelector('.file-header');
            if (header) header.style.display = 'grid';

            const view = document.getElementById('file-view');
            view.innerHTML = '';
            document.getElementById('check-all').checked = false;"""

content = content.replace(old_render_file_list, new_render_file_list)

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(content)
