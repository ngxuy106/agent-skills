# 🧮 Danh Mục Công Thức Notion Formula 2.0 Chuẩn (Production-Ready)

Tài liệu này cung cấp các công thức Formula 2.0 nâng cao, đã được kiểm chứng cú pháp và sẵn sàng triển khai vào bất kỳ Notion Database nào.

> [!IMPORTANT]
> **Quy tắc cú pháp cốt lõi:**
> 1. Hàm `let(name, value, expr)` **chỉ nhận đúng 3 đối số** (1 biến duy nhất).
> 2. Khi khai báo từ 2 biến trở lên, **bắt buộc dùng hàm `lets(...)`**.
> 3. Luôn chuyển đổi số sang chuỗi bằng `format()` trước khi nối chuỗi `+`.

---

## 1. Tính Thời Lượng Chính Xác (Exact Duration - Hours & Minutes)
*Áp dụng cho thuộc tính Ngày/Giờ (`Thời gian`) có khoảng bắt đầu và kết thúc:*

```javascript
lets(
  startDate, start(prop("Thời gian")),
  endDate, end(prop("Thời gian")),
  hasEnd, startDate != endDate,
  totalMins, ifs(hasEnd, dateBetween(endDate, startDate, "minutes"), 0),
  hrs, floor(totalMins / 60),
  mins, totalMins % 60,
  ifs(
    empty(prop("Thời gian")), "⏳ Chưa đặt giờ",
    not hasEnd, "⚠️ Chỉ có giờ bắt đầu (chưa có giờ kết thúc)",
    hrs > 0 and mins > 0, style(format(hrs) + "h " + format(mins) + "m", "b", "blue"),
    hrs > 0, style(format(hrs) + "h", "b", "blue"),
    style(format(mins) + "m", "b", "blue")
  )
)
```

---

## 2. Tự Động Gắn Cờ Cảnh Báo Trùng Lịch (Schedule Conflict Detector)
*Cấu hình: Tạo thuộc tính Relation tự trỏ chính nó (Self-Relation) đặt tên là `Sự kiện khác trong ngày`.*  
*Thuật toán: Sự kiện A giao Sự kiện B khi $S_A < E_B$ và $S_B < E_A$.*

```javascript
lets(
  myStart, start(prop("Thời gian")),
  myEnd, end(prop("Thời gian")),
  hasEnd, myStart != myEnd,
  effectiveEnd, ifs(hasEnd, myEnd, dateAdd(myStart, 1, "hours")),
  conflicts, prop("Sự kiện khác trong ngày").filter(
    current.id != id and
    lets(
      otherStart, start(current.prop("Thời gian")),
      otherEnd, end(current.prop("Thời gian")),
      otherHasEnd, otherStart != otherEnd,
      otherEffEnd, ifs(otherHasEnd, otherEnd, dateAdd(otherStart, 1, "hours")),
      myStart < otherEffEnd and otherStart < effectiveEnd
    )
  ),
  conflictCount, conflicts.length(),
  ifs(
    empty(prop("Thời gian")), "⚪ Chưa có thời gian",
    conflictCount > 0, style("🚨 TRÙNG LỊCH (" + format(conflictCount) + " sự kiện)", "b", "red", "red_background"),
    style("✅ Lịch trống hợp lệ", "green")
  )
)
```

---

## 3. Cảnh Báo Trạng Thái Thông Minh & Quá Hạn (Smart Alert Status)
*Tự động phát hiện việc đang diễn ra, sắp tới trong 24h hoặc đã quá hạn:*

```javascript
lets(
  startDate, start(prop("Thời gian")),
  endDate, end(prop("Thời gian")),
  isDone, prop("Trạng thái") == "Done",
  hoursUntil, dateBetween(startDate, now(), "hours"),
  hoursOverdue, dateBetween(now(), endDate, "hours"),
  ifs(
    empty(prop("Thời gian")), "⚪ Chưa lên lịch",
    isDone, style("✅ Đã hoàn thành", "gray"),
    now() > endDate, style("🚨 QUÁ HẠN (" + format(hoursOverdue) + "h)", "b", "red", "red_background"),
    now() >= startDate and now() <= endDate, style("🔥 ĐANG DIỄN RA", "b", "green", "green_background"),
    hoursUntil <= 24 and hoursUntil >= 0, style("⚡ SẮP TỚI (" + format(hoursUntil) + "h nữa)", "b", "orange"),
    style("📅 Lịch: " + formatDate(startDate, "DD/MM HH:mm"), "blue")
  )
)
```

---

## 4. Thanh Tiến Độ Đồ Họa Động (Dynamic Clamped Progress Bar)
*Tự động render thanh tiến độ phần trăm bằng ký tự emoji trực quan:*

```javascript
lets(
  pct, round(prop("Tiến độ Hoàn thành") * 100),
  clampedPct, min(100, max(0, pct)),
  filled, round(clampedPct / 10),
  empty, 10 - filled,
  repeat("🟩", filled) + repeat("⬜", empty) + " " + format(clampedPct) + "%"
)
```

---

## 5. Tự Động Tính % Hoàn Thành Tác Vụ Con Từ Relation
*Không cần dùng Rollup, trực tiếp tính % hoàn thành từ thuộc tính Relation `Tác vụ con`:*

```javascript
lets(
  subtasks, prop("Tác vụ con"),
  total, subtasks.length(),
  doneCount, subtasks.filter(current.prop("Trạng thái") == "Done").length(),
  ifs(
    total == 0, "⚪ Chưa có tác vụ con",
    doneCount == total, style("🎉 100% Hoàn tất (" + format(total) + "/" + format(total) + ")", "b", "green"),
    lets(
      pct, round((doneCount / total) * 100),
      filled, round(pct / 10),
      repeat("🟩", filled) + repeat("⬜", 10 - filled) + " " + format(pct) + "% (" + format(doneCount) + "/" + format(total) + ")"
    )
  )
)
```

---

## 6. Ma Trận Phân Loại Ưu Tiên Eisenhower (Urgent vs Important)

```javascript
lets(
  urgent, prop("Khẩn cấp") == true,
  important, prop("Quan trọng") == true,
  ifs(
    urgent and important, style("🔥 P1: DO FIRST (Làm ngay)", "b", "red", "red_background"),
    not urgent and important, style("🎯 P2: SCHEDULE (Lên lịch)", "b", "blue", "blue_background"),
    urgent and not important, style("⚡ P3: DELEGATE (Ủy quyền)", "b", "orange"),
    style("🌱 P4: ELIMINATE (Loại bỏ)", "gray")
  )
)
```

---

## 7. Động Cơ Lặp Lại Ngắt Quãng Nội Bộ (Spaced Repetition Leitner / SM-2 Engine)
*Đúc kết từ `open-spaced-repetition`, `StudySphere` và `tiagodinis/notion-flashcards`. Tự động tính ngày ôn tập kế tiếp dựa trên `Mức độ nhớ (Box)` và `Ngày ôn cuối`:*

```javascript
lets(
  lastRev, prop("Ngày ôn cuối"),
  box, prop("Mức độ nhớ (Box)"),
  intervalDays, ifs(
    contains(box, "Box 1"), 1,
    contains(box, "Box 2"), 3,
    contains(box, "Box 3"), 7,
    contains(box, "Box 4"), 14,
    contains(box, "Box 5"), 30,
    1
  ),
  nextRev, dateAdd(lastRev, intervalDays, "days"),
  daysLeft, dateBetween(nextRev, today(), "days"),
  ifs(
    empty(lastRev), style("🆕 Chưa học lần nào (Ôn ngay)", "b", "purple", "purple_background"),
    daysLeft < 0, style("🚨 QUÁ HẠN ÔN (" + format(abs(daysLeft)) + " ngày)", "b", "red", "red_background"),
    daysLeft == 0, style("🔥 CẦN ÔN HÔM NAY", "b", "orange", "orange_background"),
    style("✅ Ôn sau " + format(daysLeft) + " ngày (" + formatDate(nextRev, "DD/MM") + ")", "green")
  )
)
```
