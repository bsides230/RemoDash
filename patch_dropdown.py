import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

# Modify the toolbar panel HTML
old_panel = """                <div id="transfer-panel">
                    <div class="transfer-panel-header"><span>Transfers</span><span id="transfer-overall-status" style="font-size: 10px; font-weight: normal; color: var(--text-dim);">Idle</span></div>
                    <div class="transfer-panel-body" id="transfer-queue-list">
                        <div style="padding: 10px; text-align: center; color: var(--text-dim); font-size: 11px;">No active transfers</div>
                    </div>
                </div>"""

new_panel = """                <div id="transfer-panel">
                    <div class="transfer-panel-header"><span>Transfers</span><span id="transfer-overall-status" style="font-size: 10px; font-weight: normal; color: var(--text-dim);">Idle</span></div>
                    <div class="transfer-panel-body" id="transfer-queue-list">
                        <div style="padding: 10px; text-align: center; color: var(--text-dim); font-size: 11px;">No active transfers</div>
                    </div>
                    <div style="border-top: 1px solid var(--border-color); padding: 8px; text-align: center;">
                        <span style="font-size: 11px; color: var(--brand-purple); cursor: pointer; text-decoration: underline;" onclick="openTransfersTab()">Show all downloads</span>
                    </div>
                </div>"""

content = content.replace(old_panel, new_panel)

# add the helper function
helper_func = """
        // --- Upload Queue State ---"""

new_helper = """
        function openTransfersTab() {
            document.getElementById('transfer-panel').classList.remove('open');
            let existingIdx = tabs.findIndex(t => t.path === 'transfers://');
            if (existingIdx !== -1) {
                setActiveTab(existingIdx);
            } else {
                addNewTab('transfers://');
            }
        }

        // --- Upload Queue State ---"""

content = content.replace(helper_func, new_helper)

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(content)
