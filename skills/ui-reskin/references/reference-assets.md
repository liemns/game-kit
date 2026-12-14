# Reference và Hybrid UI

Ưu tiên chỉ dẫn trực tiếp của Artist, vai trò của ảnh được Artist gán, quy chuẩn đã duyệt còn hiệu lực, moodboard chung và quy ước UI hiện hành. Nếu mẫu mới mâu thuẫn với phần đã duyệt, xác định phạm vi được yêu cầu. Hỏi khi thiếu thông tin khiến không thể triển khai hoặc mâu thuẫn chưa có cách giải quyết. Ghi lựa chọn nhỏ có thể suy ra vào Design System.

Khi bắt đầu task, gợi ý Artist gửi ảnh hoặc link nếu chưa có ref phù hợp từ Artist hoặc dự án. Nếu chưa có ref, tự tìm qua web và lưu link nguồn cùng phần dùng để tham chiếu. Chọn ref theo hệ UI và art direction đã duyệt.

Trích theo nhóm và theo state, ghi nguồn, giả định và đơn vị. Ghi shape, silhouette, tỷ lệ, kích thước, radius, palette, độ bão hòa/sáng/tương phản, gradient (màu đầu/cuối, hướng), chất liệu (flat/matte/glossy/metallic), stroke (vị trí, màu, độ dày, opacity), shadow (màu, opacity, offset, blur), extrusion, bevel, font, weight, size, outline, căn chỉnh, phân cấp, padding/margin/gap, safe area và 9-slice. Map normal, pressed, selected, disabled, locked và các trạng thái thực tế. Ghi số đo là ước lượng khi ảnh không cho giá trị chính xác. Artist dùng các tiêu chí này để đối chiếu kết quả.

- Button, thanh trượt, progress, typography, shape, gradient và hiệu ứng đơn giản dùng UI native/code. Panel hoặc popup dùng layout native, thêm asset hoặc 9-slice khi cần. Icon đơn giản dùng vector/native hoặc asset có sẵn. Icon phức tạp, frame có họa tiết, splash và minh họa dùng image asset. Animation dùng native hoặc sprite theo pipeline.
- Với asset Artist cấp, giữ tỷ lệ; xử lý nền và alpha đúng pipeline. Giữ chỗ cho stroke và shadow, cân bằng kích thước thị giác icon trong container dùng chung. Nén phù hợp, đặt file nguồn/export đúng cấu trúc dự án và kiểm tra atlas/import/material của game.
- Nếu có splash, xác định nhân vật, outfit, vật phẩm, pet, bố cục và nội dung cần tránh. Sau khi bố cục được duyệt, chỉ thay chi tiết được yêu cầu. Mở rộng nền để thích ứng dọc/ngang khi game hỗ trợ. Giữ luồng loading → PLAY → gameplay và quy tắc crop.
