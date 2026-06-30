import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

old_hook = """            if (activeCount > 0 || pendingCount > 0) {
                overallStatus.innerText = `${activeCount + pendingCount} remaining`;"""

new_hook = """            // Real-time update for full transfers tab
            const tab = tabs[activeTabIndex];
            if (tab && tab.path === 'transfers://') {
                renderTransfersTabFull();
            }

            if (activeCount > 0 || pendingCount > 0) {
                overallStatus.innerText = `${activeCount + pendingCount} remaining`;"""

content = content.replace(old_hook, new_hook)

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(content)
