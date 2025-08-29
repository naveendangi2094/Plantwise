import base64
def to_png_base64(data: bytes) -> str:
    return base64.b64encode(data).decode('ascii')
def to_data_url(data: bytes, mime: str = "image/png") -> str:
    return f"data:{mime};base64,{to_png_base64(data)}"