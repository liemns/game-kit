# UI Design System và đồng bộ nhóm

Dùng [template UI_DESIGN_SYSTEM.md](../assets/templates/UI_DESIGN_SYSTEM.md). Ghi source liên quan, reference đã phân tích, ID ổn định, thành viên nhóm, token và đơn vị, biến thể, ngoại lệ, trạng thái, phụ thuộc và phiên bản. Lưu ảnh tham khảo và nguồn dữ liệu theo quy ước dự án; đọc lại đúng mục liên quan. Sau khi Gallery ghi nhận Artist duyệt chuẩn mới, cập nhật chuẩn được duyệt và đối chiếu lại nhóm đã đồng bộ.

| Nhóm | Thuộc tính dùng chung cần xem xét |
|---|---|
| Button chính/phụ theo từng nhóm | Shape, kích thước, fill, stroke, radius, shadow, extrusion/depth, material, padding và trạng thái nhấn |
| Icon | Chất liệu, bevel, stroke, shadow, tỷ lệ, kích thước thị giác, container và khoảng trống |
| Icon button | Kích thước khung, tỷ lệ icon, trục căn, khoảng cách, hit area |
| Popup | Chiều rộng cùng nhóm, header, vị trí nút đóng, stroke/radius, padding các vùng, khoảng cách item; chiều cao linh hoạt theo nội dung |
| Frame/panel | Stroke, radius, padding, 9-slice; kiểm tra phần viền góc thừa và clipping |
| Typography | Font, weight, size, màu, outline theo nhóm; cho phép kiểu chữ đen không stroke nếu được yêu cầu |
| HUD | Kích thước, anchor, alignment, spacing và quy tắc nội dung động |
| Slider/progress | Track, fill, handle, label, stroke và hit area |
| Rarity frame | Cấu trúc chung; giữ màu token riêng theo rarity; palette theo khu dùng biến tương ứng |

Trước khi sửa token/component dùng chung, dò toàn bộ nơi sử dụng trực tiếp và gián tiếp. Khi yêu cầu thiết lập thuộc tính chung (ví dụ radius cho nhóm của MAX), tự đồng bộ đúng thuộc tính đó cho các thành viên của nhóm, ưu tiên qua source dùng chung. Giữ biến thể hợp lệ, callback, nội dung và phần đã duyệt ngoài ảnh hưởng. Yêu cầu chỉ áp dụng cho một instance thì dùng biến thể/override phù hợp. Khi token có người dùng khác nhóm, giới hạn phạm vi để tránh thay đổi lan. Đọc trạng thái và phiên bản trong Gallery trước khi sửa. Kiểm tra diff và runtime, cập nhật ID/thuộc tính thực sự bị ảnh hưởng để Artist duyệt lại.
