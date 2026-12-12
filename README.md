# Dự án 4: Thống kê file CSV

## Chạy trên máy
Mở terminal trong thư mục này (nên dùng Python 3.12):

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate        # macOS / Linux
pip install -r requirements.txt
python build_notebook.py
voila app.ipynb
```
Mở link hiện trong terminal, rồi upload `sample_data.csv`

## Đưa lên GitHub
Tạo repository trống trên GitHub, rồi:
```
git init
git add .
git commit -m "Nop bai"
git branch -M main
git remote add origin https://github.com/TEN_CUA_BAN/TEN_REPO.git
git push -u origin main
```

## Deploy lên Render
New > Blueprint > chọn repository vừa push > Apply. Render đọc file `render.yaml`
(đã để `plan: free`). Xong sẽ có link dạng https://...onrender.com.
Gói free tự ngủ khi lâu không dùng nên lần mở đầu sẽ chậm.

## Giải thích code (để trả lời khi vấn đáp)
- `dashboard.py`: widget, đọc file, bảng và thống kê, biểu đồ, giao diện.
- `observe` chạy hàm khi giá trị đổi; `on_click` chạy hàm khi bấm nút.
- `widgets.Output()` là vùng in kết quả.
- File đọc thẳng từ RAM bằng `io.BytesIO`, không lưu xuống ổ đĩa.
- `build_notebook.py`: sinh `app.ipynb` để Voilà chạy.

`runtime.txt` có trong đề nên vẫn giữ; phiên bản Python trên Render lấy từ `.python-version`.
