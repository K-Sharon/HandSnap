# HandSnap — Gesture-Controlled Screenshot & File Sharing System

HandSnap is an advanced **gesture-controlled screenshot system** that lets you capture screenshots with your hand — no keyboard or mouse required.  
Captured screenshots automatically sync to a **browser interface** accessible from any device after scanning a **QR-based authentication link**.

---

## 🚀 Features

## ✋ Gesture-Based Screenshot Capture
- Detects hand gestures using **MediaPipe + OpenCV**  
- Captures screenshots instantly  
- Saves images automatically with timestamps  
- Fully hands-free and highly responsive  

---

## 📲 Wireless Screenshot & File Access
- Screenshots sync instantly to a **Flask web interface**
- Access from any device:
  - Phone  
  - Laptop  
  - Tablet  
  - Any browser  
- No cables or manual transfers required  

---

## 🔐 QR-Code Authentication (Secure Access)
- System generates a unique QR code when started  
- Scan the QR to open the secure dashboard  
- Only the person with the QR link can view your screenshots  
- Prevents unauthorized access  
- Supports both **local LAN links** and **ngrok public links**  

---

## 🌍 Ngrok Public Access Support
If you want to access screenshots outside your WiFi network:

- Ngrok creates a **public HTTPS URL**  
- QR code updates automatically with this URL  
- Access screenshots anywhere, anytime  

---

## 🧠 Tech Stack

| Area | Technologies |
|------|-------------|
| Gesture Detection | Python, OpenCV, MediaPipe |
| Backend | Flask |
| Authentication | QR Code |
| Remote Access | Ngrok |
| UI | HTML, CSS, JavaScript |

---

## 🚀 Future Improvements
- Real-time preview via WebSockets  
- Custom gesture training  
- Token-based multi-device access  
- Cloud backup (Drive / S3)  
- Enhanced dashboard UI  

