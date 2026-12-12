import html
import io

import ipywidgets as widgets
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import HTML, clear_output, display

MAX_FILE_SIZE = 15 * 1024 * 1024
MAX_ROWS = 300_000
MAX_COLUMNS = 200

df = None


upload = widgets.FileUpload(accept=".csv,text/csv", multiple=False,
                            description="Chọn CSV", button_style="primary")
separator = widgets.Dropdown(
    options=[("Tự động", "auto"), ("Dấu phẩy", ","), ("Dấu chấm phẩy", ";"),
             ("Tab", "\t"), ("Gạch đứng", "|")],
    value="auto", description="Phân cách:")
decimal = widgets.Dropdown(options=[("Dấu chấm", "."), ("Dấu phẩy", ",")],
                           value=".", description="Thập phân:")
reload_button = widgets.Button(description="Đọc lại", icon="refresh", button_style="info")
status = widgets.HTML("<b>Chưa có dữ liệu.</b>")

numeric_only = widgets.Checkbox(value=False, description="Chỉ hiện cột số", indent=False)
column_selector = widgets.SelectMultiple(options=[], description="Cột:", rows=8,
                                         layout=widgets.Layout(width="100%"))
table_size = widgets.Dropdown(options=[5, 10, 20, 50, 100], value=10, description="Số dòng:")
show_index = widgets.Checkbox(value=False, description="Hiện chỉ số", indent=False)
table_button = widgets.Button(description="Hiện bảng", icon="table", button_style="primary")

statistic_selector = widgets.SelectMultiple(
    options=[("Số hợp lệ", "count"), ("Số thiếu", "missing"), ("Trung bình", "mean"),
             ("Độ lệch chuẩn", "std"), ("Nhỏ nhất", "min"), ("Q1", "q1"),
             ("Trung vị", "median"), ("Q3", "q3"), ("Lớn nhất", "max"),
             ("Số giá trị khác nhau", "nunique")],
    value=("count", "missing", "mean", "std", "min", "median", "max"),
    description="Thống kê:", rows=10, layout=widgets.Layout(width="100%"))
calculate_button = widgets.Button(description="Tính thống kê", icon="calculator",
                                  button_style="success")

chart_type = widgets.Dropdown(
    options=[("Histogram", "hist"), ("Boxplot", "box"), ("Scatter", "scatter"),
             ("Đường", "line"), ("Cột", "bar")],
    value="hist", description="Biểu đồ:")
x_column = widgets.Dropdown(options=[], description="Trục X:")
y_column = widgets.Dropdown(options=[], description="Trục Y:")
bins = widgets.IntSlider(value=20, min=5, max=100, step=5, description="Số lớp:",
                         continuous_update=False)
figure_width = widgets.FloatSlider(value=9, min=5, max=16, step=0.5, description="Rộng:",
                                   continuous_update=False)
figure_height = widgets.FloatSlider(value=5, min=3, max=10, step=0.5, description="Cao:",
                                    continuous_update=False)
plot_button = widgets.Button(description="Vẽ biểu đồ", icon="bar-chart", button_style="warning")

summary_output = widgets.Output()
table_output = widgets.Output()
statistics_output = widgets.Output()
chart_output = widgets.Output()


def set_enabled(enabled):
    controls = [numeric_only, column_selector, table_size, show_index, table_button,
                statistic_selector, calculate_button, chart_type, x_column, y_column,
                bins, figure_width, figure_height, plot_button]
    for control in controls:
        control.disabled = not enabled


def read_csv_bytes(content, sep, dec):
    for encoding in ["utf-8-sig", "cp1258", "latin1"]:
        try:
            if sep == "auto":
                return pd.read_csv(io.BytesIO(content), encoding=encoding,
                                   decimal=dec, sep=None, engine="python")
            return pd.read_csv(io.BytesIO(content), encoding=encoding, decimal=dec, sep=sep)
        except (UnicodeDecodeError, pd.errors.ParserError):
            continue
    raise ValueError("Không đọc được CSV, hãy kiểm tra bảng mã và dấu phân cách.")


def show_error(message):
    global df
    df = None
    status.value = f"<span style='color:#b00020'><b>Lỗi:</b> {html.escape(message)}</span>"
    set_enabled(False)
    for output in [summary_output, table_output, statistics_output, chart_output]:
        output.clear_output()


def load_file(_=None):
    global df
    if not upload.value:
        return
    file = upload.value[0]
    content = bytes(file["content"])
    reload_button.disabled = False

    if len(content) > MAX_FILE_SIZE:
        show_error("File vượt giới hạn 15 MB.")
        return
    try:
        data = read_csv_bytes(content, separator.value, decimal.value)
    except Exception as error:
        show_error(str(error))
        return
    if data.empty:
        show_error("File không chứa dữ liệu.")
        return
    if len(data) > MAX_ROWS or data.shape[1] > MAX_COLUMNS:
        show_error(f"File vượt giới hạn {MAX_ROWS:,} dòng hoặc {MAX_COLUMNS} cột.")
        return

    df = data
    status.value = (f"<span style='color:#137333'><b>Đã đọc:</b> {html.escape(file['name'])}"
                    f" | {len(df):,} dòng | {df.shape[1]} cột</span>")
    set_enabled(True)
    refresh_columns()
    for output in [table_output, statistics_output, chart_output]:
        output.clear_output()
    show_summary()


def refresh_columns(_=None):
    if df is None:
        return
    all_columns = list(df.columns)
    number_columns = list(df.select_dtypes(include=np.number).columns)
    shown = number_columns if numeric_only.value else all_columns

    column_selector.options = shown
    column_selector.value = tuple(shown[:5])
    x_column.options = all_columns
    y_column.options = number_columns or all_columns
    x_column.value = all_columns[0]
    y_column.value = y_column.options[0]
    update_chart_controls()


def show_summary():
    summary = pd.DataFrame({
        "Kiểu dữ liệu": df.dtypes.astype(str),
        "Hợp lệ": df.notna().sum(),
        "Thiếu": df.isna().sum(),
        "Phân biệt": df.nunique(),
    })
    with summary_output:
        clear_output(wait=True)
        display(HTML("<h4>Tóm tắt cấu trúc dữ liệu</h4>"))
        display(summary)


def selected_columns():
    return list(column_selector.value) or list(df.columns)


def show_table(_):
    table = df[selected_columns()].head(table_size.value)
    with table_output:
        clear_output(wait=True)
        display(HTML(f"<h4>{len(table)} dòng đầu tiên</h4>"))
        display(HTML(table.to_html(index=show_index.value)))


def column_statistic(series, statistic):
    if statistic == "count":
        return series.count()
    if statistic == "missing":
        return series.isna().sum()
    if statistic == "nunique":
        return series.nunique()

    numbers = pd.to_numeric(series, errors="coerce").dropna()
    if numbers.empty:
        return np.nan
    if statistic == "q1":
        return numbers.quantile(0.25)
    if statistic == "q3":
        return numbers.quantile(0.75)
    return numbers.agg(statistic)


def calculate_statistics(_):
    with statistics_output:
        clear_output(wait=True)
        if not statistic_selector.value:
            print("Hãy chọn ít nhất một thống kê.")
            return
        names = {value: label for label, value in statistic_selector.options}
        columns = selected_columns()
        result = pd.DataFrame(index=columns)
        for statistic in statistic_selector.value:
            result[names[statistic]] = [column_statistic(df[c], statistic) for c in columns]
        result.index.name = "Biến"
        display(HTML("<h4>Kết quả thống kê</h4>"))
        display(result.round(4))


def update_chart_controls(_=None):
    bins.layout.display = "" if chart_type.value == "hist" else "none"
    x_column.disabled = df is None or chart_type.value in ["hist", "box"]


def draw_chart(_):
    chart, x, y = chart_type.value, x_column.value, y_column.value
    with chart_output:
        clear_output(wait=True)
        fig, ax = plt.subplots(figsize=(figure_width.value, figure_height.value))
        try:
            values = pd.to_numeric(df[y], errors="coerce")
            data = pd.DataFrame({"x": df[x], "y": values}).dropna()
            if values.dropna().empty:
                raise ValueError(f"cột {y} không có dữ liệu số")

            if chart == "hist":
                ax.hist(values.dropna(), bins=bins.value, edgecolor="black", alpha=0.75)
                ax.set(xlabel=y, ylabel="Tần số", title=f"Histogram của {y}")
            elif chart == "box":
                ax.boxplot(values.dropna())
                ax.set_xticks([1], [y])
                ax.set(ylabel="Giá trị", title=f"Boxplot của {y}")
            elif chart == "scatter":
                ax.scatter(data["x"], data["y"], alpha=0.7)
                ax.set(xlabel=x, ylabel=y, title=f"{y} theo {x}")
            elif chart == "line":
                ax.plot(data["x"], data["y"], marker="o", markersize=3)
                ax.set(xlabel=x, ylabel=y, title=f"{y} theo {x}")
            else:
                data.groupby("x")["y"].mean().head(30).plot(kind="bar", ax=ax, color="#338eda")
                ax.set(xlabel=x, ylabel=f"Trung bình {y}", title=f"Trung bình {y} theo {x}")

            ax.grid(alpha=0.2)
            fig.tight_layout()
            display(fig)
        except Exception as error:
            print(f"Không thể vẽ biểu đồ: {error}")
        finally:
            plt.close(fig)


upload.observe(load_file, names="value")
reload_button.on_click(load_file)
numeric_only.observe(refresh_columns, names="value")
table_button.on_click(show_table)
calculate_button.on_click(calculate_statistics)
chart_type.observe(update_chart_controls, names="value")
plot_button.on_click(draw_chart)


def create_app():
    title = widgets.HTML("""
    <div style="padding:18px 22px;border-radius:14px;color:white;margin-bottom:16px;
                background:linear-gradient(135deg,#0b5cab,#338eda)">
      <h2 style="margin:0 0 6px 0;color:white">Phân tích thống kê dữ liệu CSV</h2>
      <div>Upload dữ liệu, chọn biến, tính thống kê và trực quan hóa.</div>
    </div>""")

    upload_box = widgets.VBox([widgets.HBox([upload, reload_button]),
                               widgets.HBox([separator, decimal]),
                               status, summary_output])
    table_box = widgets.VBox([numeric_only, column_selector,
                              widgets.HBox([table_size, show_index, table_button]),
                              table_output])
    stat_box = widgets.VBox([statistic_selector, calculate_button, statistics_output])
    chart_box = widgets.VBox([chart_type, widgets.HBox([x_column, y_column]), bins,
                              figure_width, figure_height, plot_button, chart_output])

    accordion = widgets.Accordion(
        children=[upload_box, table_box, stat_box, chart_box],
        titles=("1. Upload CSV", "2. Bảng dữ liệu", "3. Thống kê", "4. Biểu đồ"),
        selected_index=0)

    set_enabled(False)
    reload_button.disabled = True
    update_chart_controls()

    display(widgets.VBox(
        [title, accordion,
         widgets.HTML("<small>Dữ liệu chỉ tồn tại trong phiên hiện tại.</small>")],
        layout=widgets.Layout(width="100%", max_width="1200px", margin="0 auto")))
