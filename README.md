Fintech Part A - Robo-Advisor Signal Bot (Bitget Spot)

Đây là hệ thống Cố vấn Robot (Robo-Advisor) hỗ trợ ra quyết định giao dịch cho bài thi Phần A. Bot thực hiện quét dữ liệu thị trường thời gian thực, phân tích kỹ thuật và gửi tín hiệu cảnh báo để người dùng thực hiện giao dịch thủ công trên sàn Bitget.

## Chức năng kỹ thuật (Dựa trên Code)

Hệ thống được lập trình với các module xử lý dữ liệu chính xác:
Data Fetching: Sử dụng `ccxt` kết nối API Bitget (Spot) để lấy dữ liệu nến OHLCV theo cấu hình `TIMEFRAME` và `CANDLE_LIMIT`.
Technical Analysis (Chỉ số nội tại):
- EMA Fast (9) & EMA Slow (21): Xác định xu hướng và các điểm giao cắt.
- RSI (14): Kiểm tra trạng thái quá mua (Overbought $> 70$).
- Volume Moving Average (20): Tính toán khối lượng trung bình để phát hiện đột biến.
- Signal Logic (Logic ra quyết định):
    + GOLDEN_CROSS: Khi EMA9 cắt lên trên EMA21 (Tín hiệu MUA).
    + DEATH_CROSS: Khi EMA9 cắt xuống dưới EMA21 (Tín hiệu BÁN).
    + UPTREND/DOWNTREND: Duy trì trạng thái xu hướng dựa trên vị thế của hai đường EMA.
    + VOL_ALERT: Kích hoạt khi Volume hiện tại gấp **1.8 lần** trung bình 20 phiên.

## Cấu trúc thư mục yêu cầu

Để Bot chạy chính xác, thư mục dự án cần có:
- `advisor_bot.py`: File mã nguồn chính bạn đã cung cấp.
- `config.py`: Chứa các biến `SYMBOLS`, `TIMEFRAME`, `EMA_FAST`, `EMA_SLOW`, `POLL_SECONDS`.
- `indicators.py`: Chứa hàm tính toán `ema`, `rsi`, `bollinger_bands`.
- `notifier.py`: Chứa hàm `notify` (desktop) và `send_telegram_message`.
- `requirements.txt`: Chứa `ccxt`, `pandas`.

## Hướng dẫn vận hành
1. Cài đặt môi trường
```bash
pip install ccxt pandas
```
2. Cấu hình Telegram
Đảm bảo file `config.py` đã có Token và Chat ID để hàm `send_telegram_message` có thể gửi báo cáo định dạng Markdown như trong code:
> Mẫu tin nhắn: 📊 ROBO-ADVISOR SIGNAL... kèm Emoji tương ứng 🟢, 🔴, 🟡.

3. Khởi chạy
```bash
python advisor_bot.py
```

## Danh mục tín hiệu trả về

| Tín hiệu (`sig`) | Hành động (`action_text`) |                   Ý nghĩa                               |
| :---             | :---                      | :---                                                    |
| GOLDEN_CROSS     | 🌟 GIAO CẮT VÀNG         | Điểm mua lý tưởng khi xu hướng bắt đầu tăng.            |
| DEATH_CROSS      | 💀 GIAO CẮT TỬ THẦN      | Thoát hàng ngay để bảo vệ vốn.                          |
| OVERBOUGHT       | ⚠️ QUÁ MUA               | RSI > 70, cảnh báo giá đang ở vùng rủi ro.              |
| UPTREND          | 🚀 UPTREND               | Xu hướng tăng đang được duy trì bền vững.               |
| DOWNTREND        | 🆘 DOWNTREND              | Xu hướng giảm rủi ro, khuyến nghị đứng ngoài.           |
| _VOL             | ⚡ CẢNH BÁO VOLUME       | Có dòng tiền đột biến (Dấu hiệu cá mập/biến động mạnh). |

## Quy trình triển khai Part A (Manual Trading)

Thực hiện theo các bước:
1.  Quan sát: Theo dõi thông báo từ Telegram hoặc Console khi Bot báo `GOLDEN_CROSS` hoặc `UPTREND`.
2.  Xác nhận: Kiểm tra lại biểu đồ trên sàn Bitget dựa trên các thông số `last_price`, `rsi` và `dp` mà Bot đã gửi.
3.  Đặt lệnh: Thực hiện lệnh Mua/Bán thủ công trên sàn.
4.  Báo cáo: Chụp ảnh màn hình tin nhắn của Bot làm minh chứng cho việc sử dụng công cụ hỗ trợ ra quyết định (Robo-Advisor).

-> Lưu ý: Bot được lập trình để chỉ gửi tin nhắn khi có **sự thay đổi tín hiệu** (chuyển trạng thái) và sẽ bỏ qua trạng thái `HOLD` để tránh làm phiền người dùng.

