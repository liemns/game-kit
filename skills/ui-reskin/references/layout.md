# Layout, Alignment, Safe Area

Bắt đầu từ các quy tắc spacing dùng chung, điều chỉnh giá trị theo reference, engine và độ phân giải thiết kế, rồi ghi token vào Design System. Ví dụ tham khảo theo đơn vị cơ sở 4: icon–label 8, gap nút/card 12, padding button 12–16, popup 16–24, section 24, screen margin 16–24, gap nhóm lớn 24–32. Các số này là gợi ý theo đơn vị thiết kế. Xác định riêng insets của safe area (notch, camera, thanh hệ thống), screen margin tính từ safe area, padding nội bộ, gap, anchor, alignment và pivot. Dùng constraint/scale phù hợp, giữ tỷ lệ và tránh kéo giãn làm sai stroke hoặc góc.

## Anchor và vùng gameplay

Ghi khả năng sử dụng các vùng top/middle/bottom × left/center/right và quan hệ giữa chúng. Chừa vùng gameplay thực tế. Với Slingshot, score/distance ở giữa, HUD/chức năng sang hai bên, chừa nhân vật, ná, đường bay. Game có joystick dành vùng điều khiển dưới cho joystick/action, tránh che bằng HUD, banner hay popup phụ. Fashion có thể chừa nhân vật ở giữa và đặt công cụ dưới hoặc hai bên. Idle/tycoon ưu tiên tài nguyên, nâng cấp và progression. Áp dụng theo game, kể cả khi không có nút điều khiển. Kiểm tra HUD hai bên luôn cách score ở giữa khi cùng tăng kích thước.

## Padding và kích thước

Mọi vùng chứa nội dung cần padding đo được. Tính theo biên hiển thị có cả stroke, bevel, shadow và text outline. Đo riêng biên nền, biên hiển thị, biên nội dung và hit area. Với 9-slice, khai báo riêng slice border bảo toàn góc, content padding, minimum size, text safe area có outline và hit area. Kiểm tra minimum size và kích thước sau resize để góc/stroke không lệch, thừa hoặc biến dạng.

| Thành phần | Vùng cần bảo vệ |
|---|---|
| Button và icon button | Label, icon, stroke; icon tới mép trong, icon–label gap, vùng chạm đều trong nhóm |
| Popup, panel, frame | Header, body, footer, close, item gap và nội dung tới viền; giữ khoảng cách với nút/khung khác |
| Item card và list/grid | Hình, tên, rarity, giá, locked; card đồng cỡ, lề ngoài, row/column gap |
| HUD | Icon tiền, số tiền, gap giữa cụm HUD và với score/settings |
| Input | Text, placeholder, icon |
| Slider / progress | Handle, track, fill, label, frame |
| Tooltip và badge | Text, số, icon và viền |
| Scroll view và tab bar | Nội dung tới mép cuộn, icon–label và gap tab |
| Notification và nameplate | Icon, title, description; tên, cấp độ và trạng thái |

## Nội dung động và collision

Thử giá trị tăng dồn cho coin/gold/diamond, giá, power/strength/speed, score/distance; phần trăm hợp lệ, countdown qua chuyển mốc, tên pet/item dài, label dài và nội dung nhiều dòng. Giữ score theo anchor; tránh countdown làm bố cục giật. Giữ tên pet cách rarity/icon/viền, giá cách icon tiền, tên item không đẩy lệch card và label không chạm stroke/icon.

Khi tràn, thử theo thứ tự: nới vùng chứa nếu còn chỗ → điều chỉnh layout/kích thước trong giới hạn Design System → rút gọn số hiển thị K/M/B/T nếu game cho phép → xuống dòng nếu phù hợp → giảm font trong giới hạn dễ đọc → ellipsis chỉ cho nội dung phụ. Giữ chính xác dữ liệu và thông tin quan trọng. Nếu không đạt giới hạn, điều chỉnh thiết kế trong phạm vi hoặc báo điểm cần Artist quyết định.

Kiểm tra bounds, nội dung tràn/cắt, popup vượt safe area, icon che chữ, stroke/shadow chạm hàng xóm, hai vùng chạm chồng nhau, control bị che, card lệch, UI bị khuất khi resize và reflow khi UI bị ẩn/bỏ. Thử loading/locked/unlocked/selected và mọi state bị ảnh hưởng. Cho phép overlap chủ đích (badge tại góc hoặc lớp modal) theo cặp và state được ghi rõ. Vẫn kiểm tra vùng chạm và tương tác khi có ngoại lệ thị giác. Thử tỷ lệ và safe area game hỗ trợ, độ phân giải nhỏ nhất, các mốc responsive và insets thật. Với game dọc có thể dùng 9:16, 9:19.5, 9:21 và 3:4 khi phù hợp.
