# 📥 Instagram Media Downloader - Flask Full-Stack App

![Python](img.shields.io)
![Flask](img.shields.io)
![Gallery-dl](img.shields.io)

Ye ek advanced media downloading application hai jo Instagram se Photos aur Videos (Reels, Posts, Stories) fetch karne ke liye banayi gayi hai. Ye project **Python**, **Flask**, aur **gallery-dl** engine ka use karta hai. Isme specifically automation aur process management par focus kiya gaya hai.

---

## 🚀 Main Features & Technical Logic

### 1. Smart Process Management (Subprocess & Signals)
Maine isme `subprocess.Popen` ka use kiya hai taaki downloading process background mein chale. 
- **User Control:** Agar user galti se badi download shuru kar deta hai, toh `/cancel-download` route ke zariye process ko beech mein hi terminate kiya ja sakta hai.
- **Cross-Platform:** Windows ke liye `taskkill` aur Linux ke liye `terminate()` ka logic add kiya gaya hai.

### 2. Intelligent Mass-Download Guard
Aksar log profile URL daal kar server par load badha dete hain. Maine **Regex** ka use karke ek pattern matching system banaya hai:
- Agar URL mein `/p/`, `/reels/`, ya `/stories/` nahi milta, toh script usey **"Mass Download"** samajhti hai aur user ko ek confirmation warning (`warning.html`) dikhati hai.

### 3. Automated Storage Cleanup
Server space ko manage karne ke liye, `clear_downloads()` function har naye download se pehle `static/downloads/` folder ko poori tarah clean kar deta hai.

### 4. File Sanitization & Security
- **Safe Naming:** `SAFE_NAME_RE` (Regex) ka use karke folders aur files ke naam se unwanted characters hataye jate hain taaki OS errors na aayein.
- **Authentication:** `cookies.txt` support ke saath ye restricted aur private content ko bhi access kar sakta hai.

---

## 🛠️ Project Structure

```text
├── main.py              # Main Flask application logic
├── cookies.txt          # Instagram session cookies (Required)
├── static/
│   └── downloads/       # Temporary media storage (Auto-cleaned)
├── templates/
│   ├── index.html       # Landing page (URL input)
│   ├── warning.html     # Mass-download safety warning
│   └── results.html     # Fetched media display gallery
└── requirements.txt     # List of dependencies
