import re

with open("server.py", "r") as f:
    content = f.read()

# Replace upload_files logic
search_block = '''@app.post("/api/files/upload", dependencies=[Depends(verify_token)])
async def upload_files(path: str = Form(...), files: List[UploadFile] = File(...)):
    """Uploads multiple files to the specified path."""
    target_dir = check_path_access(path)
    if not target_dir.is_dir():
         raise HTTPException(status_code=400, detail="Target path is not a directory")

    results = []
    try:
        for file in files:
            # Sanitize filename (prevent path traversal)
            safe_name = os.path.basename(file.filename)
            file_path = target_dir / safe_name

            # Security check: ensure final path is still within jail if applicable
            # (Already covered by check_path_access(path) + normal path join, but good to be safe)

            with open(file_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
            results.append(file.filename)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"success": True, "uploaded": results}'''

replace_block = '''@app.post("/api/files/upload", dependencies=[Depends(verify_token)])
async def upload_files(path: str = Form(...), files: List[UploadFile] = File(...), relative_paths: List[str] = Form(None)):
    """Uploads multiple files to the specified path."""
    target_dir = check_path_access(path)
    if not target_dir.is_dir():
         raise HTTPException(status_code=400, detail="Target path is not a directory")

    results = []
    try:
        for idx, file in enumerate(files):
            # If relative_paths is provided, use it to construct subdirectories
            if relative_paths and idx < len(relative_paths) and relative_paths[idx]:
                rel_path = relative_paths[idx].strip("/")
                # Prevent path traversal in relative path
                if ".." in rel_path or rel_path.startswith("/"):
                    safe_name = os.path.basename(file.filename)
                    file_path = target_dir / safe_name
                else:
                    file_path = target_dir / rel_path
                    # Ensure parent directory exists
                    file_path.parent.mkdir(parents=True, exist_ok=True)
            else:
                # Sanitize filename (prevent path traversal)
                safe_name = os.path.basename(file.filename)
                file_path = target_dir / safe_name

            # Atomic write
            temp_path = file_path.with_suffix('.tmp.upload')
            try:
                with open(temp_path, "wb") as f:
                    shutil.copyfileobj(file.file, f)
                os.replace(temp_path, file_path)
                results.append(file.filename)
            except Exception as e:
                if temp_path.exists():
                    try:
                        os.remove(temp_path)
                    except:
                        pass
                raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"success": True, "uploaded": results}'''

content = content.replace(search_block, replace_block)

with open("server.py", "w") as f:
    f.write(content)

print("Patched server.py")
