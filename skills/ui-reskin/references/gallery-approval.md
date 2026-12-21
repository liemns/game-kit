# UI Preview Gallery và Approval

## Gallery nội bộ

Tạo hoặc duy trì tab/route/scene riêng cho Artist. Các mục là Overview, Buttons, Icons, Frames, Popups, HUD, Typography, Progress, Screens và Assets. Có mục mở trực tiếp mọi popup và màn hình, kể cả loading, home, gameplay, reward, locked/unlocked và state khó đạt. Cho xem các component cùng nhóm cạnh nhau và dùng ID dễ tra. Dùng đúng prefab/component/stylesheet/token/asset từ source game, cả khi preview một màn hình riêng. Lớp Gallery chỉ chọn state, kích thước và fixture rồi gọi UI thật.

Tiêm fixture trong môi trường review (số tiền lớn, tên dài, multiline, pet locked/unlocked, loading, selected). Cô lập save và dịch vụ gameplay bằng adapter, không cấp thưởng/mua thật và không thay đổi quy tắc unlock của game. Cung cấp preset tỷ lệ và công cụ bật/tắt safe area, padding, margin/gap, trục alignment, anchor, bounding box, collision highlight, touch area và 9-slice. Giữ bản review trên revision mới nhất, và hiển thị revision đang xem. Artist dùng Gallery để đối chiếu reference, thẩm mỹ/chất liệu, biến dạng, responsive và tương tác.

## Trạng thái và phạm vi

Dùng [UI_APPROVALS.json](../assets/templates/UI_APPROVALS.json). Lưu dữ liệu trong dự án qua service dev/review hoặc cơ chế ghi của engine. Nếu lưu backing store khác, cung cấp snapshot JSON bền vững theo quy ước dự án để phiên AI sau đọc được. Ưu tiên một nguồn sự thật và kiểm tra cả reload lẫn phiên mới. Local storage, chat, ảnh, copy trạng thái và im lặng không tạo phê duyệt cho UI đã triển khai. Chat chỉ mở gate concept trước khi triển khai (xem [workflow](../workflow.md)); gate đó cho phép bắt đầu làm, không thay cho Approve. Artist chỉ cần bấm **Approve**. Nếu muốn sửa thêm, Artist trao đổi qua chat. Không yêu cầu nhập feedback hoặc gửi xác nhận qua chat.

| Trạng thái | Ý nghĩa |
|---|---|
| Pending | Chưa duyệt |
| Approved | Toàn bộ phạm vi hiện tại khớp với phiên bản Artist đã duyệt |
| Modified | Phiên bản có thay đổi sau duyệt; phạm vi ảnh hưởng phải duyệt lại |

- Dùng component ID, group ID và screen ID ổn định. Mỗi component khai báo nhóm, source và revision hiện tại với danh mục phạm vi/thuộc tính có thể duyệt (ví dụ visual shell, typography, layout; dùng một scope toàn component nếu không có nhu cầu chia nhỏ). Có nút Approve theo component và nhóm. Khi cần duyệt từng phần, hiển thị rõ các scope của component trước khi Artist bấm.
- Ghi revision/fingerprint theo scope, bao gồm token/asset/dependency tác động đến phần Artist xem. Nút gửi revision của bản đang hiển thị và phạm vi. Kiểm tra người dùng có vai trò Artist trong review (hoặc quyền editor của workspace nội bộ) và revision vẫn khớp. Từ chối click cũ và yêu cầu reload. Với Approve nhóm, chốt danh sách thành viên và revisions đã hiển thị rồi ghi toàn bộ trong một giao dịch. Click lại cùng revision và phạm vi phải an toàn.
- Nhật ký phê duyệt lưu ID, revision và review build, scope, Artist, thời điểm và nguồn gallery. Chỉ handler nhận thao tác từ Artist mới tạo approval. AI có thể đồng bộ inventory và revision hiện tại, đọc approval và liên kết checkpoint. Tính trạng thái bằng cách so revision hiện tại với bản ghi. Scope từng duyệt mà bị thay đổi thành Modified, scope chưa từng duyệt là Pending. Nhóm hoặc màn hình là Approved khi toàn bộ scope thuộc phạm vi chọn được duyệt trên bản hiện tại, Modified khi có scope Modified và Pending trong các trường hợp còn lại. Danh sách rỗng luôn Pending.
- Ghi bền vững và nguyên tử bằng transaction hoặc khóa và atomic replace. Bảo toàn revision cũ để tra cứu/khôi phục, chống ghi đè khi source cập nhật cùng lúc. Gallery chỉ hiện thành công sau khi dữ liệu lưu thành công. Khi hoàn tất một nhóm, tạo checkpoint của đúng bản được duyệt. Nếu checkpoint cần retry, giữ revision được duyệt và ghi nhận checkpoint còn thiếu cho đến khi hoàn thành.
- Kiểm chứng đường đi của approval trên dữ liệu dev cô lập, bao gồm quyền, click cũ, persistence sau reload/restart, nhóm chỉ chuyển đúng scope, cập nhật source phát hiện Modified, và bảo toàn scope không sửa. Bản ghi thử không đi vào dữ liệu duyệt thật. Xem [bàn giao](delivery.md) để loại toàn bộ tooling review khỏi release.

## Contract cho adapter

- `review_build` là ID duy nhất của build hiện tại. `components[id]` có `source`, `group_id` và `scope_revisions` (map tên scope → revision). `groups[id]` và `screens[id]` có `component_ids`. Lưu mapping inventory từ source khi cập nhật review build.
- Mỗi mục `approvals[]` có `id`, `review_build`, `artist_id`, `approved_at` (ISO 8601), `source` = `gallery`, và `items` (danh sách `component_id`, `scope`, `revision`). Giao dịch group chứa tất cả scope được hiển thị. Khi khôi phục revision, bản ghi Gallery khớp vẫn truy xuất được.
- Mỗi mục `checkpoints[]` có `id`, `reason` (`group-approved` hoặc `before-major-change`), `review_build`, `source_ref`, `group_ids`, và `approval_ids` liên quan. Đọc trạng thái từ các scope và nhật ký. Nếu lưu cache trạng thái, tái tạo cache từ dữ liệu gốc trong cùng lượt cập nhật.
