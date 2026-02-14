# Setup Git dan Push ke Hugging Face

## 🔧 Step 1: Install Git

### Opsi 1: Winget (Recommended)
```cmd
winget install --id Git.Git -e --source winget
```

### Opsi 2: Manual Download
1. Download: https://git-scm.com/download/win
2. Install dengan default settings
3. Restart terminal/CMD

### Opsi 3: Chocolatey
```cmd
choco install git
```

---

## ✅ Step 2: Verify Git Installation

Setelah install, buka **CMD baru** dan cek:
```cmd
git --version
```

Harusnya muncul: `git version 2.x.x`

---

## 🔑 Step 3: Configure Git

```cmd
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

---

## 🚀 Step 4: Push ke Hugging Face

### A. Initialize Git (jika belum)
```cmd
cd "C:\Users\DAN142\OneDrive - Astra Financial Indonesia\Documents\Data Analyst @ Astra Integrasi Digital\sentra-idp"
git init
```

### B. Add Hugging Face Remote
```cmd
git remote add space https://huggingface.co/spaces/dimasananda0501/sentra-idp
```

### C. Add & Commit Files
```cmd
git add .
git commit -m "Production ready: Flexible Mode AI extraction with Docker"
```

### D. Push to Hugging Face
```cmd
git push space main
```

**Catatan**: Saat push, akan minta:
- **Username**: `dimasananda0501`
- **Password**: Hugging Face **Access Token** (bukan password biasa)

---

## 🔐 Step 5: Get Hugging Face Token

1. Login ke https://huggingface.co
2. Klik profile → Settings
3. Access Tokens → New Token
4. Name: `sentra-idp-deploy`
5. Role: **Write**
6. Copy token (hf_xxxxxxxxxxxxx)

---

## 🎯 Quick Commands (After Git Installed)

```cmd
# Navigate to project
cd "C:\Users\DAN142\OneDrive - Astra Financial Indonesia\Documents\Data Analyst @ Astra Integrasi Digital\sentra-idp"

# Add remote
git remote add space https://huggingface.co/spaces/dimasananda0501/sentra-idp

# Commit and push
git add .
git commit -m "Production ready: Flexible Mode with Docker"
git push space main
```

---

## 📝 Alternative: Use GitHub Desktop

Jika tidak mau pakai command line:

1. Download **GitHub Desktop**: https://desktop.github.com
2. Clone repository
3. Add remote manually di settings
4. Commit & Push via UI

---

## 🐛 Troubleshooting

### Error: "git not found"
- Restart terminal setelah install Git
- Check PATH: `echo %PATH%`
- Reinstall Git dengan "Add to PATH" option

### Error: "Authentication failed"
- Pastikan pakai **HF Token**, bukan password
- Token harus punya **Write** permission
- Save credentials: `git config credential.helper store`

### Error: "Branch mismatch"
```cmd
git push space main --force
```

---

## ✅ Verification

Setelah push berhasil, cek:
- https://huggingface.co/spaces/dimasananda0501/sentra-idp
- Files harus muncul di space
- Space akan auto-rebuild

---

**Setelah Git terinstall, jalankan `push_to_hf.bat` lagi!** 🚀
