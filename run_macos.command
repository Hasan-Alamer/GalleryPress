#!/bin/bash
set -e

echo "===================================="
echo "    ضغط الصور وتجميعها في CBZ"
echo "===================================="
echo

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# ── تحقق من Python ─────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo "Python غير مثبت، جاري محاولة التثبيت..."

    # جرّب Homebrew أولاً
    if command -v brew &>/dev/null; then
        brew install python3
    else
        # افتح صفحة التحميل
        open "https://www.python.org/downloads/mac-osx/"
        osascript -e 'display alert "Python غير مثبت" message "تم فتح صفحة تحميل Python.\nبعد التثبيت، شغّل التطبيق مرة أخرى." buttons {"حسناً"} default button 1'
        exit 1
    fi
fi

# ── تحقق من tkinter ────────────────────────────────────────
if ! python3 -c "import tkinter" &>/dev/null; then
    echo "جاري تثبيت tkinter..."
    if command -v brew &>/dev/null; then
        brew install python-tk
    fi
fi

echo "Python موجود، جاري تشغيل البرنامج..."
echo
cd "$SCRIPT_DIR"
python3 compress.py
