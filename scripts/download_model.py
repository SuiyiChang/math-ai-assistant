from modelscope import snapshot_download

model_path = snapshot_download(
    "AI-ModelScope/bge-small-en-v1.5",
    local_dir="models/bge-small-en-v1.5"
)

print(model_path)