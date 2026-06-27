with open("web/modules/FileExplorer.html", "r") as f:
    content = f.read()

dnd_code = '''
        // --- Drag and Drop ---
        const dndZone = document.getElementById('file-scroll-container');
        dndZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dndZone.style.background = 'var(--bg-hover)';
        });
        dndZone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            dndZone.style.background = 'var(--bg-core)';
        });
        dndZone.addEventListener('drop', async (e) => {
            e.preventDefault();
            dndZone.style.background = 'var(--bg-core)';

            if (!e.dataTransfer || !e.dataTransfer.items) return;

            const entries = [];
            for (let i = 0; i < e.dataTransfer.items.length; i++) {
                const item = e.dataTransfer.items[i];
                if (item.kind === 'file') {
                    const entry = item.webkitGetAsEntry ? item.webkitGetAsEntry() : item.getAsEntry();
                    if (entry) {
                        entries.push(entry);
                    } else {
                        // Fallback for browsers that don't support webkitGetAsEntry
                        entries.push(item.getAsFile());
                    }
                }
            }

            const allFiles = [];

            const readEntry = async (entry, path = '') => {
                if (!entry) return;
                if (entry.isFile) {
                    const file = await new Promise((resolve) => entry.file(resolve));
                    if (path) {
                        // Attach custom relative path for upload logic
                        Object.defineProperty(file, 'webkitRelativePath', {
                            value: path + file.name,
                            writable: false
                        });
                    }
                    allFiles.push(file);
                } else if (entry.isDirectory) {
                    const dirReader = entry.createReader();
                    const readEntries = () => {
                        return new Promise((resolve, reject) => {
                            dirReader.readEntries(async (entries) => {
                                if (entries.length === 0) {
                                    resolve();
                                } else {
                                    for (let i = 0; i < entries.length; i++) {
                                        await readEntry(entries[i], path + entry.name + '/');
                                    }
                                    await readEntries();
                                    resolve();
                                }
                            }, reject);
                        });
                    };
                    await readEntries();
                } else if (entry instanceof File) {
                    allFiles.push(entry);
                }
            };

            for (const entry of entries) {
                await readEntry(entry);
            }

            if (allFiles.length > 0) {
                handleUpload(allFiles);
            }
        });
'''

# Find the end of the script tag and insert dnd_code right before it
insert_pos = content.rfind('</script>')
if insert_pos != -1:
    content = content[:insert_pos] + dnd_code + content[insert_pos:]

with open("web/modules/FileExplorer.html", "w") as f:
    f.write(content)

print("Patched FileExplorer.html for drag and drop")
