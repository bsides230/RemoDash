import sys

with open('web/modules/FileExplorer.html', 'r') as f:
    content = f.read()

guardrail_code = """
        window.addEventListener('beforeunload', (e) => {
            const hasActiveOrPending = transferQueue.some(i => i.status === 'uploading' || i.status === 'pending');
            if (hasActiveOrPending) {
                const msg = "You have active uploads. Leaving this page will cancel them.";
                e.preventDefault();
                e.returnValue = msg;
                return msg;
            }
        });
"""

init_idx = content.find("document.addEventListener('DOMContentLoaded', () => {")

new_content = content[:init_idx] + guardrail_code + content[init_idx:]

with open('web/modules/FileExplorer.html', 'w') as f:
    f.write(new_content)
