# Report template (`reskin/vN/report.md`, written in Vietnamese)

```markdown
# Reskin vN: <Tên game>

- File chơi: `reskin_vN_<file gốc>.html` (mở trực tiếp bằng trình duyệt có WebGL2)
- File gốc: `<file gốc>.html` (không bị sửa)
- Dựng lại: `node reskin/vN/build.cjs`

## Yêu cầu ban đầu (intake)
| Câu hỏi | Trả lời | Nguồn |
|---|---|---|
| Theme | <ý của người dùng hoặc "skill tự đề xuất"> | người dùng / mặc định |
| Người chơi mục tiêu | <nhóm> | |
| Phạm vi | <nhân vật / môi trường / cả hai; các vai được đổi> | |
| Ảnh ref | `refs/<file>` hoặc "không" | |
Phần trong ảnh ref không chuyển được (khác hình khối): <...> hoặc "không".

## Theme
<Hướng đã chọn, 2-3 câu.> Ảnh: `concepts/key-art-*.png`, `concepts/char-*.png`, `characters/review-*.png`, `concepts/env-*.png`.
Bảng màu: <palette family>. Người chơi mục tiêu: <nhóm>.
Công cụ sinh ảnh: <Codex / OpenAI API / Gemini / prompt thủ công>.

## Nhân vật
| Vai | Skin gốc trong game | Skin mới | Thư viện / tự làm | Clip (vai -> clip) | Checklist |
|---|---|---|---|---|---|
| Người chơi | sport_and_casual.sport | sport_and_casual.sport (Neon Night) | thư viện + đổi màu | idle -> Idle, run -> Running | 6/6 |

Khác biệt còn lại so với ảnh ref (nếu có), kèm lý do.
Skin tự làm: `characters/*.glb`. Clip tự làm: <tên, mô tả>. Chưa đưa vào thư viện chung.

## Môi trường
- Bảng màu: <các màu theo vai trò>.
- Texture vẽ bằng code: <tên và bề mặt dùng>.
- Quy tắc đổi material: <số quy tắc, bề mặt chính>.
- Màu trời, sương mù, ánh sáng: <màu>.
- Trang trí thêm (chỉ khi người dùng yêu cầu): <vật, vị trí, đã gộp mesh> hoặc "không".

## An toàn quảng cáo US
| Mục | Kết quả |
|---|---|
| Không súng trông như thật | đạt / đã sửa: <...> |
| Không biểu tượng tôn giáo, chính trị, quân đội, cờ quốc gia | |
| Không giống nhân vật/game nổi tiếng, không logo thương hiệu hay đội thể thao | |
| Không máu me, trang phục hở hang, rượu/thuốc lá/cờ bạc | |
| NPC đa dạng màu da và giới tính | |
| Không chữ trong ảnh concept | |
- GLB môi trường đã sửa (nếu là game dạng pack): <key>.

## Build và QA
| Kiểm tra | Gốc | Reskin | Kết quả |
|---|---|---|---|
| Dung lượng | | | ≤ +10% |
| Draw call (dọc/ngang) | | | ≤ +20% |
| Tam giác (dọc/ngang) | | | ≤ +20% |
| Lỗi console mới | | | 0 |
| Phần khung 3D đổi màu | | | ≥ 15% (dưới thì ghi lý do) |
| Nhân vật chuyển động | | | |
| Code gameplay không đổi | | | `build-report.json: codeUnchanged` |

Ảnh so sánh: `qa/compare-portrait.png`, `qa/compare-landscape.png`.

## Việc còn lại cho người dùng
- <Ví dụ: logo/tên game nằm trong ảnh PNG chưa đổi; icon 2D có hình nhân vật cũ.>
```
