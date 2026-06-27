with open("web/modules/FileExplorer.html", "r") as f:
    content = f.read()

# Replace button
search_toolbar = '''            <button class="tool-btn" onclick="triggerUpload()">Upload</button>
            <button class="tool-btn" onclick="triggerDownload()">Download</button>'''

replace_toolbar = '''            <button class="tool-btn" onclick="triggerUpload()">Upload Files</button>
            <button class="tool-btn" onclick="triggerUploadFolder()">Upload Folder</button>
            <button class="tool-btn" onclick="triggerDownload()">Download</button>'''

# Replace inputs
search_inputs = '''    <input type="file" id="inp-upload" multiple style="display:none;" onchange="handleUpload(this.files)">'''

replace_inputs = '''    <input type="file" id="inp-upload" multiple style="display:none;" onchange="handleUpload(this.files)">
    <input type="file" id="inp-upload-folder" multiple webkitdirectory directory style="display:none;" onchange="handleUpload(this.files)">'''

# Replace triggerUpload
search_js = '''        function triggerUpload() { document.getElementById('inp-upload').click(); }
        function handleUpload(files) {
            if(files.length === 0) return;
            const tab = tabs[activeTabIndex];
            const formData = new FormData();
            formData.append('path', tab.path);
            for(let i=0; i<files.length; i++) formData.append('files', files[i]);'''

replace_js = '''        function triggerUpload() { document.getElementById('inp-upload').click(); }
        function triggerUploadFolder() { document.getElementById('inp-upload-folder').click(); }
        function handleUpload(files) {
            if(files.length === 0) return;
            const tab = tabs[activeTabIndex];
            const formData = new FormData();
            formData.append('path', tab.path);
            for(let i=0; i<files.length; i++) {
                formData.append('files', files[i]);
                if (files[i].webkitRelativePath) {
                    formData.append('relative_paths', files[i].webkitRelativePath);
                } else {
                    formData.append('relative_paths', '');
                }
            }'''

# Replace cleanup
search_cleanup = '''            xhr.onload = () => {
                if(xhr.status === 200) { bar.style.width = '100%'; txt.innerText = '100%'; setTimeout(() => { ui.style.display = 'none'; reload(); }, 1000); }
                else { alert("Upload failed"); ui.style.display = 'none'; }
                document.getElementById('inp-upload').value = '';
            };
            xhr.onerror = () => { alert("Upload error"); ui.style.display = 'none'; document.getElementById('inp-upload').value = ''; };'''

replace_cleanup = '''            xhr.onload = () => {
                if(xhr.status === 200) { bar.style.width = '100%'; txt.innerText = '100%'; setTimeout(() => { ui.style.display = 'none'; reload(); }, 1000); }
                else { alert("Upload failed"); ui.style.display = 'none'; }
                document.getElementById('inp-upload').value = '';
                document.getElementById('inp-upload-folder').value = '';
            };
            xhr.onerror = () => { alert("Upload error"); ui.style.display = 'none'; document.getElementById('inp-upload').value = ''; document.getElementById('inp-upload-folder').value = ''; };'''


content = content.replace(search_toolbar, replace_toolbar)
content = content.replace(search_inputs, replace_inputs)
content = content.replace(search_js, replace_js)
content = content.replace(search_cleanup, replace_cleanup)

with open("web/modules/FileExplorer.html", "w") as f:
    f.write(content)

print("Patched FileExplorer.html for folder upload buttons")
