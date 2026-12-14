# Technical QA

Artist thực hiện Visual Verification và đánh giá thẩm mỹ, chất liệu, màu, biến dạng, responsive trực quan và thao tác. AI kiểm tra kỹ thuật bằng source, số đo, công cụ và runtime. Gom lỗi component/same group, style và layout có liên quan. Xử lý lỗi nhỏ và lỗi tương tác trực tiếp, rồi chạy lại kiểm tra phù hợp và cập nhật Gallery. Với asset change, thay đúng tài nguyên. Với responsive issue, kiểm tra lại các tỷ lệ và trạng thái liên quan.

1. Kiểm tra diff và design token thực tế, state coverage và propagation của shared components. Kiểm tra layout theo [layout](layout.md) và đối chiếu geometry với ngưỡng của game. Kiểm tra tham số 9-slice (góc, slice border, size min, padding), anchoring/pivot, font size tối thiểu, spacing và responsive.
2. Dùng test runner, browser hoặc API đo của engine để lấy hình học sau layout và font/asset load. Đo biên hiển thị đã cộng hiệu ứng, clipping, nội dung, safe area, hit area và vùng gameplay trong cùng hệ toạ độ. Test các fixture và viewport phù hợp. Script [check_layout.py](../scripts/check_layout.py) kiểm tra số đo chuẩn hóa theo contract bên dưới. Dùng phép đo/API bản địa để xác minh các tiêu chí nằm ngoài hình chữ nhật.
3. Build và mở phiên bản runtime đúng revision nếu có. Kiểm tra console, asset/font, click/touch, điều kiện mở/đóng popup, điều hướng/focus, states, loading → PLAY → gameplay khi liên quan, save/reward/unlock và gameplay bị ảnh hưởng. Dùng save/fixture cách ly cho kịch bản thử. Gallery kiểm tra UI và state; chạy game thật để có bằng chứng tích hợp.
4. Ghi revision, môi trường, lệnh, viewport/inset, state/fixture, kết quả và giới hạn. Phân biệt kiểm tra source, đo fixture, Gallery runtime và game runtime. Ghi phần chưa chạy và lý do. Khi chưa có Artist Approve, ghi trạng thái đọc được từ dự án.

## Contract JSON cho script

Chạy `python scripts/check_layout.py path/to/layout-measurements.json` (Python 3.9+, thư viện chuẩn). Đầu vào đo từ adapter của game, theo từng screen/viewport/state. Script chỉ đọc. Check nào không được adapter xuất ra cần kiểm tra bằng công cụ khác hoặc ghi chưa xác minh.

```json
{
  "cases": [
    {
      "id": "hud-9x19.5-large-currency",
      "rects": {
        "safe": [0, 30, 360, 740],
        "wallet.visual": [16, 48, 112, 42],
        "wallet.inner": [20, 52, 104, 34],
        "wallet.content": [27, 58, 88, 22],
        "score.visual": [146, 48, 68, 42]
      },
      "contains": [
        {"outer": "safe", "inner": "wallet.visual", "padding": [16, 16, 16, 16]},
        {"outer": "wallet.inner", "inner": "wallet.content", "padding": [6, 6, 6, 6]}
      ],
      "separate": [
        {"a": "wallet.visual", "b": "score.visual", "axis": "x", "gap": 12}
      ],
      "min_size": [
        {"rect": "wallet.visual", "width": 104, "height": 40}
      ]
    }
  ]
}
```

Bounds dùng `[x, y, width, height]` với x sang phải, y xuống dưới. Padding dùng `[left, top, right, bottom]`. Với `axis` là `x` hoặc `y`, hai rect phải cách nhau ít nhất gap trên trục đó. Với `either`, tách trên ít nhất một trục. Với gap 0, cạnh trùng nhau được coi là không overlap; dùng gap dương ở nơi không được chạm. Xuất check riêng cho biên hiển thị, hit area và vùng gameplay. Với overlap chủ đích, chỉ bỏ phép đo va chạm tương ứng và ghi cặp/ràng buộc trong Design System. Có thể dùng `contains` để kiểm tra clip và padding, `min_size` để kiểm tra kích thước nút và 9-slice; dùng phép đo native bổ sung cho anchor, distortion và sự đồng nhất kích thước. Kết quả trả mã 0 khi đạt check đã kê khai, 1 khi vi phạm và 2 khi đầu vào lỗi.
