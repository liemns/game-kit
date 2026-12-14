# Build, bàn giao và checkpoint

- **Original** là revision/bản gốc trước reskin. **Working** là source chính đang sửa. **Review** là build mới nhất cho Artist. **Approved** là revision có Gallery approval và checkpoint khi nhóm hoàn tất. **Export** là HTML standalone chỉ khi được yêu cầu. Dùng Git hoặc cơ chế phiên bản sẵn có để ánh xạ các mốc này; có thể dùng cùng một source.
- Tạo checkpoint khôi phục được trước thay đổi lớn và khi một nhóm được duyệt hoàn chỉnh. Ghi commit hoặc snapshot, nhóm, component, asset/token liên quan và revision Gallery. Checkpoint mốc duyệt phải trỏ đúng source được xem, kể cả khi working đã đi tiếp. Giữ thao tác trên phạm vi dự án và tránh đưa thay đổi không liên quan vào snapshot. Duyệt từng chỉnh sửa nhỏ dùng record/revision hiện có.
- Build review để Artist mở Gallery. Build release qua entry point/target riêng loại bỏ Gallery tab/route/scene, approval handler/storage, dev overlays và fixtures. Kiểm tra manifest hoặc nội dung artifact và smoke-test entry point phù hợp để xác minh phần review vắng mặt. Tài nguyên dùng chung mà game cần vẫn nằm trong build.
- Chỉ export HTML standalone khi được yêu cầu. Dùng source/release revision đã xác nhận, nhúng tài nguyên, kiểm tra đường dẫn còn phụ thuộc mạng và so khớp với bản game mới nhất trong phạm vi yêu cầu. Báo trạng thái build, vị trí review hoặc file export, phạm vi kiểm tra đã chạy, phần chưa xác minh, trạng thái approval và checkpoint liên quan.

## Lessons Learned

Ghi vào [UI_LESSONS_LEARNED.md](../assets/templates/UI_LESSONS_LEARNED.md) các lỗi dự án có giá trị tái sử dụng. Chuyển bài học tổng quát đã kiểm chứng vào quy tắc tương ứng khi bảo trì skill. Giữ ngắn, tránh sao chép lịch sử feedback.

Bài học từ quy trình Slingshot: shape và radius cần kiểm riêng; matte/glossy là thuộc tính material; shadow khác extrusion; kiểm viền thừa ở góc bằng 9-slice và giới hạn kích thước; popup cùng nhóm dùng chung width; số tiền dài cần kiểm cặp HUD; icon cần container chung và bù kích thước thị giác; token dùng chung có thể làm đổi thành phần đã duyệt; Gallery giảm thao tác để mở popup; Design System lưu kết quả phân tích reference để tái sử dụng.
